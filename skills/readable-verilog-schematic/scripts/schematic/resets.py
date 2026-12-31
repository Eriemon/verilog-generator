"""Conservative reset discovery and module-wide, byte-range transformations."""
from collections import defaultdict
from pathlib import Path
import re

from pyslang import ast
from .extract import contents
from .parameters import align_tail

_RESET = re.compile(r"(?:^|_)(?:a?s?reset|[as]?rst)(?:_?[nlb])?$",re.I)
_MODES = {"sync-high","sync-low","async-high","async-low"}


def _scope(obj):
    return {p.name:p for p in obj.body.portList if p.direction.name=="In" and p.type.bitWidth==1}


def _condition(test,pin):
    if test==pin or test in (pin+"==1'b1",pin+"==1"): return "high"
    if test in ("!"+pin,"~"+pin,pin+"==1'b0",pin+"==0"): return "low"
    return None


def _events(text,pin,level):
    found = re.fullmatch(r"@\s*\(([^()]*)\)",text)
    if not found:
        return None
    parts = re.split(r"\s*(?:\bor\b|,)\s*",found[1].strip())
    if not all(re.fullmatch(r"(posedge|negedge)\s+\w+",p) for p in parts):
        return None
    clocks = [p for p in parts if p.split()[1]!=pin]
    if len(clocks)!=1 or len(parts)>2:
        return None
    if len(parts)==2:
        edge = "posedge" if level=="high" else "negedge"
        if not any(p.split()==[edge,pin] for p in parts):
            return None
    return clocks[0],("sync" if len(parts)==1 else "async")+"-"+level


def plan(root,current,sites,settings=None):
    """Find direct reset guards and all direct parent-to-child connections."""
    manager=sites["manager"]
    raw={k:v.encode() for k,v in current["files"].items()}
    def span(region):
        a,b=region.start,region.end
        if a.buffer!=b.buffer or not manager.isFileLoc(a):
            raise ValueError("复位位于宏中，不能安全转换")
        file=Path(manager.getFullPath(a.buffer))
        if file not in sites["files"]:
            raise ValueError("复位位置不属于可写源文件")
        return file.relative_to(root).as_posix(),a.offset,b.offset

    def text(site):
        f,a,b=site
        return raw[f][a:b].decode()

    modules={}
    blocks=defaultdict(dict)
    connections=[]
    used=defaultdict(set)
    blocked={}
    pins={}
    for path,obj in sites["instances"].items():
        name=obj.definition.name
        ports=_scope(obj)
        possible=[p for p in ports if _RESET.search(p)]
        if len(possible)!=1:
            if possible:
                blocked[name]="存在多个候选复位端口"
            continue
        pin=possible[0]
        pins[name]=pin
        for proc in contents(obj.body):
            if not isinstance(proc,ast.ProceduralBlockSymbol) or not proc.procedureKind.name.startswith("Always"):
                continue
            body=proc.body
            if not isinstance(body,ast.TimedStatement):
                continue
            stmt=body.stmt
            if isinstance(stmt,ast.BlockStatement):
                stmt=stmt.body
            if not isinstance(stmt,ast.ConditionalStatement) or len(stmt.conditions)!=1:
                continue
            try:
                condition=span(stmt.syntax.predicate.sourceRange)
                level=_condition(re.sub(r"\s+","",text(condition)),pin)
                if not level:
                    continue
                event=span(body.timing.syntax.sourceRange)
                timing=_events(text(event),pin,level)
                if not timing or not stmt.ifFalse:
                    blocked[name]="事件列表或复位分支不明确"
                    continue
                clk,mode=timing
                if name in modules and modules[name]["mode"]!=mode:
                    blocked[name]="同一复位信号存在混合时序或极性"
                modules[name]=dict(module=name,pin=pin,mode=mode)
                blocks[name][event]=(condition,clk)
                used[name].update((event,condition))
            except (ValueError,AttributeError):
                blocked[name]="无法定位复位语句"

    # Traverse child-first so a module that only distributes a reset can inherit
    # the driving polarity when its direct loads agree.
    for path,obj in reversed(list(sites["instances"].items())):
        name=obj.definition.name
        for child in contents(obj.body):
            if not isinstance(child,ast.InstanceSymbol):
                continue
            target=child.definition.name
            if target not in modules:
                continue
            pin=modules[target]["pin"]
            conn=next((c for c in child.portConnections if c.port.name==pin),None)
            try:
                site=span(conn.expression.sourceRange)
                wire=re.sub(r"\s+","",text(site))
                base=wire.lstrip("!~")
                if base not in _scope(obj) or wire not in (base,"!"+base,"~"+base):
                    raise ValueError()
                # An implicit .reset connection cannot be changed by replacing an identifier.
                if raw[site[0]][site[1]-1:site[1]]==b".":
                    raise ValueError()
                linked=base==pins.get(name)
                invert=wire!=base
                if linked:
                    used[name].add(site)
                    if not blocks[name]:
                        low=modules[target]["mode"].endswith("low")!=invert
                        guessed="sync-low" if low else "sync-high"
                        if name in modules and modules[name]["mode"]!=guessed:
                            blocked[name]="下游复位极性存在歧义"
                        modules[name]=dict(module=name,pin=base,mode=guessed,forward=True)
                connections.append((site,name if linked else None,target,base,invert))
            except (AttributeError,ValueError):
                blocked[target]="父级复位接线不是直接单比特连接"
                if name in pins:
                    blocked[name]="下级复位连接无法安全转换"

    for path,obj in sites["instances"].items():
        name=obj.definition.name
        if name not in modules:
            continue
        pin=modules[name]["pin"]
        row=modules[name]
        row.setdefault("instances",[]).append(path)
        row["blocks"]=len(blocks[name])
        try:
            definition=span(obj.body.syntax.sourceRange)
            if b"\x60" in raw[definition[0]][definition[1]:definition[2]]:
                blocked[name]="模块含预处理指令，需手动核对"
            # Inverting a port also changes any use outside reset guards.
            symbol=_scope(obj)[pin].internalSymbol
            def check(node):
                if isinstance(node,ast.NamedValueExpression) and node.symbol==symbol:
                    ref=span(node.sourceRange)
                    if not any(f==ref[0] and a<=ref[1] and b>=ref[2] for f,a,b in used[name]):
                        blocked[name]="复位还有其他逻辑用途，不能自动修改"
            obj.body.visit(check)
        except (AttributeError,ValueError):
            blocked[name]="无法确认复位的全部用途"
    for name,note in blocked.items():
        if name in modules:
            modules[name]["blocked"]=note
    if settings is None:
        return {"modules":list(modules.values()),"skipped":sorted(set(pins)-set(modules) | (set(blocked)-set(modules)))}

    if not isinstance(settings,dict) or not settings or not settings.keys()<=modules.keys():
        raise ValueError("请选择已识别的模块定义")
    modes={name:row["mode"] for name,row in modules.items()}
    for name,value in settings.items():
        if value not in _MODES or name in blocked:
            raise ValueError(f"{name} 无法修改。"+blocked.get(name,"复位选项无效"))
        modes[name]=value
    edits=defaultdict(dict)
    def replace(site,value):
        f,a,b=site
        data=value.encode()
        if (a,b) in edits[f] and edits[f][a,b]!=data:
            raise ValueError("共用定义的接线要求冲突")
        if data!=raw[f][a:b]:
            edits[f][a,b]=data

    def comment(site,mode):
        f,_,end=site
        stop=raw[f].find(b"\n",end)
        rest=raw[f][end:stop if stop>=0 else None]
        hit=re.match(rb"[ \t),]*//[^\n]*",rest)
        if hit:
            desc=("异步" if mode.startswith("async") else "同步")+("低" if mode.endswith("low") else "高")+"有效复位"
            for part in re.finditer(r"(?:同步|异步)(?:高|低)有效复位".encode(),hit[0]):
                replace((f,end+part.start(),end+part.end()),desc)

    flips={name for name,row in modules.items() if modes[name].split("-")[1]!=row["mode"].split("-")[1]}
    for name,mode in modes.items():
        row=modules[name]
        pin=row["pin"]
        if mode==row["mode"]:
            continue
        low=mode.endswith("low")
        for event,(condition,clk) in blocks[name].items():
            old=text(event)
            trigger=clk+(" or "+("negedge " if low else "posedge ")+pin if mode.startswith("async") else "")
            replace(event,old[:old.index("(")+1]+trigger+")")
            if name in flips:
                replace(condition,("!" if low else "")+pin)
        if blocks[name]:
            port=_scope(sites["instances"][row["instances"][0]])[pin]
            comment(span(port.syntax.sourceRange),mode)
    for site,parent,target,base,invert in connections:
        if (parent in flips)!=(target in flips):
            replace(site,base if invert else "!"+base)
        if target in settings and blocks[target]:
            comment(site,modes[target])
    updates={}
    for file,ranges in edits.items():
        data=raw[file]
        changes=[(a,b,v) for (a,b),v in ranges.items()]
        align_tail(data,changes)
        for a,b,value in sorted(changes,reverse=True):
            data=data[:a]+value+data[b:]
        if data!=raw[file]:
            updates[file]=data
    return updates,modules
