"""Source edits selected by elaborated object identity, never by client offsets."""
import re
from pathlib import Path

import pyslang
from pyslang import ast, syntax

from .parameters import fresh, publish, validate
from .revisions import change


def _check_member(code, original):
    if not code.strip() or "\x60" in code or "\0" in code:
        raise ValueError("请输入完整的单个逻辑块，不能包含预处理指令")
    # The editor is for RTL logic. It must not introduce host or file I/O tasks.
    safe = {"signed","unsigned","clog2","bits","size","high","low","left","right","countones"}
    if any(name not in safe for name in re.findall(r"\$(\w+)",code)):
        raise ValueError("代码块含不支持的系统任务")
    wrapper = "module edit_scope;\n"+code+"\nendmodule"
    tree = syntax.SyntaxTree.fromText(wrapper)
    module = tree.root
    if (not isinstance(module,syntax.ModuleDeclarationSyntax) or len(module.members)!=1
            or module.members[0].kind!=original.kind or any(d.isError() for d in tree.diagnostics)):
        raise ValueError("只允许替换同类型的一个完整 always 或 assign 块")
    if isinstance(original,syntax.ContinuousAssignSyntax) and len(module.members[0].assignments)!=1:
        raise ValueError("每次仅允许修改一条连续赋值")


def _rename(sites,obj,new,raw,owner):
    if not isinstance(new,str) or not re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9$]*",new):
        raise ValueError("请输入合法的 Verilog 标识符")
    if obj.parentScope.find(new):
        raise ValueError("新名称与已有声明冲突")
    old = obj.name.encode()
    positions = {obj.location.offset}
    def visit(ref):
        if isinstance(ref,ast.ValueExpressionBase) and ref.symbol.location==obj.location:
            loc = ref.sourceRange.start
            if not isinstance(ref,ast.NamedValueExpression) or loc.buffer!=obj.location.buffer:
                raise ValueError("存在层次、跨文件或宏引用，无法安全改名")
            positions.add(loc.offset)
        elif isinstance(ref,ast.Symbol) and ref.name==new and ref.location.buffer==obj.location.buffer:
            if ref.hierarchicalPath.startswith(obj.hierarchicalPath.rsplit(".",1)[0]+"."):
                raise ValueError("嵌套作用域存在同名对象")
    sites["compilation"].getRoot().visit(visit)
    # Inactive generate branches have syntax but no bound value expression.
    # Reject ambiguous references rather than leaving a stale name in those branches.
    def check_use(node):
        if isinstance(node,syntax.IdentifierNameSyntax) and node.identifier.valueText==obj.name:
            if node.sourceRange.start.offset not in positions:
                raise ValueError("存在无法确认作用域的引用，未改名")
    owner.visit(check_use)
    edits = []
    for start in positions:
        if raw[start:start+len(old)]!=old or raw[start-1:start] in (b".",b"\\"):
            raise ValueError("不能安全重命名隐式端口、转义名或宏引用")
        edits.append((start,start+len(old),new.encode()))
    return edits


def edit(snapshot, root, sources, includes, top, request, action):
    path,key,kind = (request.get(k) for k in ("path","object","kind"))
    if not all(isinstance(x,str) for x in (path,key,kind)) or path not in snapshot["graphs"]:
        raise ValueError("未找到当前实例")
    current,sites = fresh(snapshot,root,sources,includes,top)
    item = sites.get("signals" if kind=="signal" else "nodes",{}).get((path,key))
    if kind=="signal" and item and item.syntax.parent.kind.name in ("NetDeclaration","DataDeclaration"):
        region = item.syntax.parent
    elif kind=="always" and isinstance(item,ast.ProceduralBlockSymbol):
        region = item.syntax
    elif kind=="assign" and isinstance(item,ast.ContinuousAssignSymbol):
        region = item.syntax.parent
        if len(region.assignments)!=1:
            raise ValueError("多目标连续赋值语句需在源码中分别处理")
    else:
        raise ValueError("仅支持内部信号、always 和独立 assign 语句")
    mgr = sites["manager"]
    first,last = region.sourceRange.start,region.sourceRange.end
    if not mgr.isFileLoc(first) or first.buffer!=last.buffer:
        raise ValueError("宏或跨文件对象不可直接编辑")
    file = Path(mgr.getFullPath(first.buffer))
    if file not in sites["files"]:
        raise ValueError("只能编辑源清单内的 RTL 文件")
    name = file.relative_to(root).as_posix()
    raw = current["files"][name].encode()
    start,end = first.offset,last.offset
    # Include the first line's indentation so it matches the closing end in the editor.
    if kind!="signal":
        bol=raw.rfind(b"\n",0,start)+1
        if not raw[bol:start].strip():
            start=bol
    block = raw[start:end]
    if b"\x60" in block:
        raise ValueError("该对象包含宏，无法安全编辑")
    code = block.decode().replace("\r\n","\n")
    line = mgr.getLineNumber(first)
    # Prefer a preceding purpose comment on processes, and an end-of-line note on signals.
    tail = re.match(rb"[ \t]*(?://([^\r\n]*))?(?=\r?\n|\Z)",raw[end:])
    comment = None
    if tail:
        a,b = end,end+tail.end()
        comment = (tail[1] or b"").decode().strip()
    if kind!="signal" and not comment:
        if start==raw.rfind(b"\n",0,start)+1:
            prev = raw[:start].removesuffix(b"\n").removesuffix(b"\r").split(b"\n")[-1]
            if prev.lstrip().startswith(b"//") and not prev.lstrip().startswith(b"//---"):
                b = len(raw[:start].rstrip(b"\r\n"))
                a = b-len(prev.lstrip())
                comment = raw[a+2:b].decode().strip()
    graph = current["graphs"][path]
    fields = dict(file=name,line=line,name=item.name,code=code,comment=comment,
                  module=graph["module"],instances=sum(g["module"]==graph["module"] for g in current["graphs"].values()))
    if action=="selection":
        return fields
    edits = []
    note = request.get("comment",comment)
    if note!=comment:
        if comment is None or not isinstance(note,str) or re.search(r"[\r\n\0]",note) or note.endswith("\\"):
            raise ValueError("注释必须为单行文本")
        spacing = re.match(rb"[ \t]*",raw[a:b])[0]
        if a==end and not spacing:
            spacing = b"  "
        edits.append((a,b,spacing+b"// "+note.strip().encode() if note.strip() else b""))
    impact = "comment"
    if kind=="signal":
        new = request.get("name",item.name)
        if new!=item.name:
            owner = sites["instances"][path].body.syntax.sourceRange
            if b"\x60" in raw[owner.start.offset:owner.end.offset]:
                raise ValueError("模块中含宏或条件编译，无法完整追踪名称")
            edits.extend(_rename(sites,item,new,raw,sites["instances"][path].body.syntax))
            impact = "rename"
    elif request.get("code",code)!=code:
        replacement = request["code"]
        if not isinstance(replacement,str):
            raise ValueError('代码必须为文本')
        _check_member(replacement,region)
        newline = "\r\n" if b"\r\n" in raw else "\n"
        edits.append((start,end,replacement.replace("\r\n","\n").replace("\n",newline).encode()))
        impact = kind
    if not edits:
        raise ValueError("没有修改")
    if impact=="rename":
        # Keep an aligned end-of-line comment in its column. Leave single spaces alone.
        shifts = {}
        for left,right,data in edits:
            if raw[left:right]==item.name.encode():
                stop=raw.find(b"\n",right)
                stop=stop if stop>=0 else len(raw)
                shifts[stop]=shifts.get(stop,0)+len(data)-(right-left)
        for stop,delta in shifts.items():
            line_start=raw.rfind(b"\n",0,stop)+1
            head,sep,_=raw[line_start:stop].partition(b"//")
            pad=len(head)-len(head.rstrip(b" "))
            if not sep or not delta or pad<3 or b'"' in head:
                continue
            left=line_start+len(head)-pad
            spaces=b" "*max(1,pad-delta)
            if note!=comment and left==a:
                if note.strip():
                    edits[0]=(a,b,spaces+b"// "+note.strip().encode())
            else:
                edits.append((left,left+pad,spaces))
        key = key+" → "+new
    for left,right,data in sorted(edits,reverse=True):
        raw = raw[:left]+data+raw[right:]
    checked = validate(root,current,sites,file,raw,path)
    if any(g["ports"]!=checked["graphs"].get(k,{}).get("ports") for k,g in current["graphs"].items()):
        raise ValueError("本次修改改变了模块接口或层次")
    if action=="diff":
        return change(name,current["files"][name].encode(),raw,impact,key,path,graph["module"])
    return {"saved":publish(root,sources,includes,top,current,file,raw,path,impact,key)}
