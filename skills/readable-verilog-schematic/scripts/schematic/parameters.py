"""Edit one RTL parameter site, with full-design checks before publication."""
from collections import Counter
from pathlib import Path
import os
import re
import stat
import tempfile

from .extract import bindings, extract, integer_values
from .revisions import change, recording
from verilog_generator.workspaces.layout import protected


# Only a literal may be replaced. Expressions and macros retain their dependencies.
_LITERAL = re.compile(r"([+-]?)(?:(\d*)'([sS]?)([bBoOdDhH]))?([0-9a-fA-F][0-9a-fA-F_]*)")
_CONFLICT = "工程源码已改变，请关闭窗口并重新打开最新版本"


def describe(manager, instances, graphs, files):
    """One syntax site can drive many expanded instances. Never silently edit them all."""
    texts = {}
    counts = Counter(obj.syntax.sourceRange.start for obj in instances.values() if obj.syntax)
    for path,obj in instances.items():
        node = obj.syntax
        args = bindings(obj)
        shared = node and (counts[node.sourceRange.start]>1 or len(node.parent.instances)!=1 or obj.arrayPath)
        for p,record in zip(obj.body.parameters,graphs[path]["params"]):
            reason = ""
            arg = args.get(p.name)
            init = getattr(p.syntax, "initializer", None)
            expr = getattr(arg,"expr",None) if node else getattr(init,"expr",None)
            loc = node.parent.type.location if node else p.location
            if p.isLocalParam:
                reason = "局部参数由模块内部计算"
            elif not record["previewable"]:
                reason = "仅支持确定的整数值"
            elif shared:
                reason = "多个实例共用同一处例化，无法单独写回"
            elif not manager.isFileLoc(loc) or Path(manager.getFullPath(loc.buffer)) not in files:
                reason = "宏或头文件中的定义不直接修改"
            elif node and p.isOverridden and arg is None:
                reason = "参数由其他语句覆盖"
            elif expr is not None:
                first,last = expr.sourceRange.start,expr.sourceRange.end
                if not manager.isFileLoc(first) or first.buffer!=last.buffer or first.buffer!=loc.buffer:
                    reason = "宏展开的参数不可写回"
                else:
                    if first.buffer not in texts:
                        texts[first.buffer] = manager.getSourceText(first.buffer).encode()
                    literal = texts[first.buffer][first.offset:last.offset].decode()
                    if not _LITERAL.fullmatch(literal) or ("'" not in literal and re.search("[a-fA-F]",literal)):
                        reason = "表达式绑定，请修改上游参数" if node else "默认值由表达式计算"
            elif not node:
                reason = "声明缺少默认值"
            record["locked"] = reason
            record["editable"] = not reason


def _literal(original, value):
    """Keep the written radix, sign marker, width and digit grouping where representable."""
    match = _LITERAL.fullmatch(original)
    if not match:
        raise ValueError("无法安全替换参数表达式")
    sign,width,_,base,digits = match.groups()
    number = int(value)
    if base and width:
        bits = int(width)
        if bits<1 or abs(number).bit_length()>bits:
            raise ValueError("输入值超出原常量的位宽")
    kind = {"h":"x","o":"o","b":"b"}.get((base or "").lower(),"d")
    if base=="H" or any(c in "ABCDEF" for c in digits):
        kind = "X"
    out = format(abs(number),kind)
    if base or digits.startswith("0") or "_" in digits:
        out = out.zfill(len(digits.replace("_","")))
        for index,c in enumerate(reversed(digits)):
            if c=="_" and index:
                out = out[:-index]+"_"+out[-index:]
    return ("-" if number<0 else "+" if sign=="+" else "")+original[len(sign):-len(digits)]+out


def _indent(raw, at):
    return re.match(rb"[ \t]*",raw[raw.rfind(b"\n",0,at)+1:at])[0]


def _insert(raw, node, missing, ordered, edits):
    """Append without displacing an existing argument's trailing comment."""
    decl = node.parent
    args = decl.parameters
    items = [a for a in args.parameters if hasattr(a,"expr")] if args else []
    names = [n for n in ordered if n in missing]
    if not all(re.fullmatch(r"[A-Za-z_][\w$]*",n) for n in names):
        raise ValueError("特殊标识符不能自动插入")
    positional = items and not hasattr(items[0],"name")
    if positional and names!=ordered[len(items):len(items)+len(names)]:
        raise ValueError("位置参数必须按声明顺序连续追加，不能跳过中间参数")
    site = args or node
    start,end = site.openParen.range.end.offset,site.closeParen.range.start.offset
    newline = b"\r\n" if b"\r\n" in raw[start:end] else b"\n"
    multiline = b"\n" in raw[start:end]
    first = items[0] if items else next((c for c in node.connections if hasattr(c,"name")),None)
    outer = _indent(raw,decl.type.range.start.offset)
    inner = _indent(raw,first.sourceRange.start.offset) if first else outer
    if len(inner)<=len(outer):
        inner = outer+(b"\t" if b"\t" in outer or b"\n\t" in raw else b"    ")
    gap,pad = b"",b""
    if first and hasattr(first,"name"):
        gap = raw[first.name.range.end.offset:first.openParen.range.start.offset]
        if gap.strip():
            gap = b""
        if raw[first.openParen.range.end.offset:first.openParen.range.end.offset+1]==b" ":
            pad = b" "
    tokens = []
    for name in names:
        val = missing[name].encode()
        if not positional:
            space = b" "*max(1,len(first.name.valueText)+len(gap)-len(name)) if gap else b""
            val = b"."+name.encode()+space+b"("+pad+val+pad+b")"
        tokens.append(val)
    joined = ((b","+newline+inner) if multiline else b", ").join(tokens)
    if not args:
        at = decl.type.range.end.offset
        body = newline+inner+joined+newline+outer if multiline else pad+joined+pad
        end_name = node.decl.sourceRange.end.offset
        pos = node.sourceRange.start.offset
        compact = multiline and end_name==node.openParen.range.start.offset and raw[at:pos]==b" "
        if compact:
            edits.append((pos,pos,b"#("+body+b")"))
        else:
            edits.append((at,at,b" #("+body+b")"))
    elif items:
        tail = items[-1].sourceRange.end.offset
        if raw[tail:end].lstrip().startswith(b","):
            raise ValueError("不支持尾部省略的位置参数")
        close_line = raw.rfind(b"\n",0,end)+1
        if multiline and close_line>tail and not raw[close_line:end].strip():
            edits.append((tail,tail,b","))
            edits.append((close_line,close_line,inner+joined+newline))
        else:
            sep = newline+inner if multiline else (b" " if b", " in raw[start:end] else b"")
            edits.append((tail,tail,b","+sep+joined))
    else:
        edits.append((start,start,(newline+inner if multiline else b"")+joined))


def align_tail(raw, edits):
    """Preserve the display column of an existing, space-aligned trailing comment."""
    shifts={}
    for a,b,value in edits:
        if b"\n" in value or b"\n" in raw[a:b] or not value.isascii() or not raw[a:b].isascii():
            continue
        end=raw.find(b"\n",b)
        if end<0:
            end=len(raw)
        offset=raw.rfind(b"\n",0,a)+1
        head,sep,_=raw[offset:end].partition(b"//")
        pad=len(head)-len(head.rstrip(b" "))
        if sep and pad>=3 and b'"' not in head and b<=offset+len(head)-pad:
            key=(offset+len(head)-pad,offset+len(head))
            shifts[key]=shifts.get(key,0)+len(value)-(b-a)
    for (a,b),delta in shifts.items():
        if delta:
            edits.append((a,b,b" "*max(1,b-a-delta)))


def _patch(snapshot, sites, path, values):
    obj = sites["instances"][path]
    manager = sites["manager"]
    node = obj.syntax
    args = bindings(obj)
    public = {p.name:p for p in obj.body.parameters if not p.isLocalParam}
    records = {p["name"]:p for p in snapshot["graphs"][path]["params"]}
    if not values.keys()<=records.keys():
        raise ValueError("参数未在此模块声明")
    changes = {}
    for name,value in values.items():
        if not records[name]["editable"]:
            raise ValueError(f"{name} 已锁定，{records[name]['locked']}")
        if records[name]["value"]!=value:
            changes[name] = value
    if not changes:
        raise ValueError("参数没有变化")
    loc = node.parent.type.location if node else public[next(iter(changes))].location
    file = Path(manager.getFullPath(loc.buffer))
    if file not in sites["files"] or protected(file):
        raise ValueError("只能修改工程源清单中的普通文件")
    raw = file.read_bytes()
    if raw != manager.getSourceText(loc.buffer).removesuffix("\0").encode():
        raise ValueError(_CONFLICT)

    def span(item):
        region = item.sourceRange
        if any(p.buffer!=loc.buffer or not manager.isFileLoc(p) for p in (region.start,region.end)):
            raise ValueError("参数位置跨越宏或多个文件，无法安全写回")
        return region.start.offset, region.end.offset

    edits,missing = [],{}
    for name,value in changes.items():
        if node and name not in args:
            missing[name] = value
            continue
        if node and args[name].expr is None:
            at = span(args[name])[1]-1
            edits.append((at,at,value.encode()))
            continue
        expr = args[name].expr if node else public[name].syntax.initializer.expr
        start,end = span(expr)
        original = raw[start:end].decode()
        edits.append((start,end,_literal(original,value).encode()))
    if missing:
        start,end = span(node.parent)
        if b"\x60" in raw[start:end]:
            raise ValueError("例化包含宏或条件编译，不能自动新增绑定")
        _insert(raw,node,missing,list(public),edits)
    if not missing:
        align_tail(raw,edits)
    for start,end,replacement in sorted(edits,reverse=True):
        raw = raw[:start]+replacement+raw[end:]
    return file,raw


def save_parameters(snapshot, root, sources, includes, top, path, values):
    """Derive every destination from a fresh AST, never from a client-supplied filename."""
    if not isinstance(path,str) or path not in snapshot["graphs"]:
        raise ValueError("无效的实例路径")
    values = integer_values(values)
    current,sites = fresh(snapshot,root,sources,includes,top)
    file,raw = _patch(current,sites,path,values)
    checked = validate(root,current,sites,file,raw,path)
    actual = {p["name"]:p["value"] for p in checked["graphs"][path]["params"]}
    if any(actual.get(k)!=v for k,v in values.items()):
        raise ValueError("展开后的参数值与请求不一致，可能发生截断或符号变化")
    return publish(root,sources,includes,top,current,file,raw,path,"parameter",", ".join(values))


def fresh(snapshot,root,sources,includes,top):
    sites = {}
    try:
        current = extract(root,sources,includes,top,sites=sites)
    except (OSError,ValueError,RuntimeError) as exc:
        raise ValueError(_CONFLICT) from exc
    if current["revision"]!=snapshot["revision"]:
        raise ValueError(_CONFLICT)
    return current,sites


def validate(root,current,sites,file,raw,path):
    return validate_batch(root,current,sites,{file.relative_to(root).as_posix():raw},path)


def validate_batch(root,current,sites,updates,path):
    files = [f.relative_to(root) for f in sites["files"]]
    inc = [d.relative_to(root) for d in sites["includes"]]
    with tempfile.TemporaryDirectory() as folder:
        scratch = Path(folder).resolve()
        for directory in inc:
            (scratch/directory).mkdir(parents=True,exist_ok=True)
        for rel,text in current["files"].items():
            dst = scratch/rel
            if not dst.resolve().is_relative_to(scratch):
                raise ValueError("引用路径超出工程目录")
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(updates.get(rel,text.encode()))
        try:
            checked = extract(scratch, files, inc, current["top"], strict=True)
        except (ValueError, RuntimeError) as exc:
            message = str(exc).replace(str(scratch),"")
            raise ValueError("未保存，请检查语法、参数及父子端口位宽。\n"+message[:1000]) from exc
        if path not in checked["graphs"]:
            raise ValueError("修改后找不到原实例，未保存")
        # A zero vector size can elaborate to [-1:0] instead of causing a compiler error.
        for key,graph in checked["graphs"].items():
            prior = current["graphs"].get(key, {})
            ranges = {p["label"]:p["range"] for p in prior.get("ports",[])}
            for port in graph["ports"]:
                old = ranges.get(port["label"],"")
                if old and "-" not in old and "-" in port["range"]:
                    raise ValueError(f"{key}.{port['label']} 新范围含负下标，请检查位宽")
    return checked


def publish(root,sources,includes,top,current,file,raw,path,kind,target):
    name = file.relative_to(root).as_posix()
    before = current["files"][name].encode()
    entry = change(name,before,raw,kind,target,path,current["graphs"][path]["module"])

    publish_batch(root,sources,includes,top,current,{name:raw},[entry])
    return name


def publish_batch(root,sources,includes,top,current,updates,entries):
    """Stage sibling files and restore prior bytes on an interrupted batch."""
    staged,backups,done = {},{},[]
    try:
        for name,raw in updates.items():
            file = root/name
            mode = file.stat().st_mode
            if not mode & stat.S_IWUSR or file.stat().st_nlink!=1 or protected(file):
                raise ValueError("目标只读、为链接或不属于工程，未保存")
            for table,data in ((staged,raw),(backups,current["files"][name].encode())):
                with tempfile.NamedTemporaryFile(dir=file.parent,suffix=".tmp",delete=False) as f:
                    table[name]=Path(f.name)
                    f.write(data)
                table[name].chmod(stat.S_IMODE(mode))
        with recording(root,entries):
            latest = extract(root,sources,includes,top)
            if latest["revision"]!=current["revision"]:
                raise ValueError(_CONFLICT)
            try:
                for name,temp in staged.items():
                    file = root/name
                    if file.read_bytes()!=current["files"][name].encode():
                        raise ValueError(_CONFLICT)
                    os.replace(temp,file)
                    done.append(name)
            except BaseException:
                retained=[]
                for name in reversed(done):
                    file = root/name
                    try:
                        if file.read_bytes()==updates[name]:
                            os.replace(backups[name],file)
                            continue
                    except OSError:
                        pass
                    retained.append(backups.pop(name).name)
                if retained:
                    raise ValueError("无法安全回滚全部文件，请核对原始备份 "+", ".join(retained))
                raise
    finally:
        for file in (*staged.values(),*backups.values()):
            file.unlink(missing_ok=True)
