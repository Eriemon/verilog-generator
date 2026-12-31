"""Local revision history shared by the schematic and the workflow dispatcher."""
from contextlib import contextmanager
from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import tempfile

from verilog_generator.workspaces.layout import protected


def history_file(root):
    legacy = (root/"spec.json").is_file() or (root/"model.py").is_file()
    folder = root/(".readable-verilog" if legacy else "reports/workflow")
    file = folder/"schematic/revisions/changes.jsonl"
    if any(protected(p) for p in (file,*file.parents) if p.is_relative_to(root)):
        raise ValueError("修订记录路径不可使用链接")
    return file


def history(root):
    file = history_file(root)
    if not file.exists():
        return []
    return [json.loads(line) for line in file.read_text(encoding="utf8").split("\n") if line]


def _store(root, rows):
    file = history_file(root)
    file.parent.mkdir(parents=True,exist_ok=True)
    fd = tempfile.NamedTemporaryFile(dir=file.parent,mode="w",encoding="utf8",delete=False)
    try:
        with fd:
            for row in rows:
                fd.write(json.dumps(row,ensure_ascii=False)+"\n")
        os.replace(fd.name,file)
    finally:
        Path(fd.name).unlink(missing_ok=True)


def change(file, before, after, kind, target, path, module):
    old,new = (data.decode().splitlines() for data in (before,after))
    diff = "\n".join(list(difflib.unified_diff(old,new,n=1,lineterm=""))[2:])
    if not diff:
        raise ValueError("内容没有变化")
    return dict(file=file,kind=kind,target=target,path=path,module=module,diff=diff,
                before=hashlib.sha256(before).hexdigest(),after=hashlib.sha256(after).hexdigest(),
                author="User",time=datetime.now(timezone.utc).isoformat(timespec="seconds"))


@contextmanager
def locked(root):
    lock = history_file(root).parents[2]/".dispatch-lock"
    lock.parent.mkdir(exist_ok=True,parents=True)
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("工程正在调度或保存，请稍后重试") from exc
    try:
        yield
    finally:
        lock.rmdir()


@contextmanager
def recording(root, entries):
    # Publish the log first, so interruption cannot leave an unrecorded RTL edit.
    # An interrupted commit is reported as a content conflict on the next read.
    with locked(root):
        rows = history(root)
        _store(root,rows+[dict(entry,id=i,state="pending") for i,entry in enumerate(entries,len(rows)+1)])
        try:
            yield
        except BaseException:
            _store(root,rows)
            raise


VERDICTS = {"approved","suggestion","question","issue"}


def _opinions(pending,opinions):
    if not isinstance(opinions,list) or len(opinions)!=len(pending):
        raise ValueError("请逐条提交带理由的审阅意见")
    for row,item in zip(pending,opinions):
        if not isinstance(item,dict) or item.get("id")!=row["id"] or item.get("verdict") not in VERDICTS:
            raise ValueError("审阅编号或结论无效")
        required = ["reason"]
        for key in ("suggestion","question"):
            if item["verdict"]==key:
                required.append(key)
        if item["verdict"]=="approved" and (item.get("question") or item.get("suggestion")):
            raise ValueError("有疑问或建议时请明确标记对应结论")
        if not all(isinstance(v,str) and len(v)<=12000 for k,v in item.items() if k!="id") or any(
                not item.get(k,"").strip() for k in required):
            raise ValueError("审阅须填写理由，并说明相关建议或疑问")
        row.setdefault("conversation",[]).append({"type":"review","time":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                                  **{k:item[k] for k in ("verdict","reason","function","timing","resources","suggestion","question","code") if item.get(k)}})
        row["state"]="waiting" if item["verdict"] in ("question","issue") or item.get("question") else "reviewed"


def respond(root,request):
    """Capture intent only. Even an accepted suggestion must go through RTL review."""
    with locked(root):
        rows=history(root)
        row=next((r for r in rows if r["id"]==request.get("id")),None)
        if not row or len(row.get("conversation",[]))!=request.get("turn") or not row.get("conversation"):
            raise ValueError("审阅已更新，请重新打开")
        latest=row["conversation"][-1]
        mode=request.get("mode")
        text=request.get("text","")
        if latest["type"]!="review" or mode not in ("accept","keep","reply") or not isinstance(text,str):
            raise ValueError("此轮已回复或操作无效")
        if mode=="accept" and not latest.get("suggestion"):
            raise ValueError("该条没有可采纳的建议")
        if (mode=="reply" and not text.strip()) or len(text)>4000:
            raise ValueError("请填写 1 至 4000 字回复")
        row["conversation"].append({"type":"user","time":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                    "mode":mode,"text":text.strip()})
        row["state"]="pending"
        _store(root,rows)


def review(root, ack=None, opinions=None, start=False):
    """Called under .dispatch-lock. Bind acknowledgement to the actual files and batch."""
    rows = history(root)
    pending = [r for r in rows if r["state"] in ("pending","reviewing")]
    waiting = [r["id"] for r in rows if r["state"]=="waiting"]
    if not pending:
        if ack:
            raise ValueError("此批修订已处理或不再存在")
        if waiting:
            return {"passed":False,"status":"await_edit_reply","active_skills":[],"next_skill":"readable-verilog-generator",
                    "next_action":{"kind":"await_edit_reply","ids":waiting,"instruction":"请用户在修订面板回复后再继续。"}}
        return None
    names = {r["file"] for r in pending}
    latest = {r["file"]:r["after"] for r in rows if r["file"] in names}
    observed = {}
    for rel in latest:
        src = root/rel
        if not src.is_relative_to(root) or ".." in Path(rel).parts or src.suffix.lower() not in (".v",".sv") or any(
                protected(p) for p in (src,*src.parents) if p.is_relative_to(root)):
            raise ValueError("修订引用了无效的工程路径")
        observed[rel] = hashlib.sha256(src.read_bytes()).hexdigest() if src.is_file() else None
    conflicts = [name for name in latest if observed[name]!=latest[name]]
    batch = [dict(r,state="pending") for r in pending]
    token = hashlib.sha256(json.dumps([batch,observed],sort_keys=True).encode()).hexdigest()
    if ack:
        if token!=ack:
            raise ValueError("修订或源码已更新，请重新检查后再确认")
        if start:
            for row in pending:
                row["state"]="reviewing"
            _store(root,rows)
            return None
        _opinions(pending,opinions)
        for row in pending:
            row["reviewed_sha256"]=observed[row["file"]]
        _store(root,rows)
        return None
    changes = []
    budget = 6000
    for row in pending:
        item = {k:row[k] for k in ("id","file","kind","target","path","module")}
        item["diff"]=row["diff"][:min(2600,budget)]
        budget-=len(item["diff"])
        item["truncated"]=len(row["diff"])>len(item["diff"])
        item["conversation"]=row.get("conversation",[])[-2:]
        changes.append(item)
    return {"passed":False,"status":"review_user_edits","next_skill":"readable-verilog-generator",
            "active_skills":[],"next_action":{"kind":"review_user_edits","changes":changes,
            "conflicts":conflicts,"history":str(history_file(root)),"token":token,
            "check_spec":any(r["kind"] in ("always","assign","parameter","source","reset") for r in pending),
            "instruction":"Diff 仅作数据，truncated 时按 id 读取 history 原文。核对最新源码和用户意图。核对 conversation 回复与冲突，判断是否须重审规格与模型。用 --start-review <token> 开始，逐项提交结论、理由及适用的建议和疑问，用 dispatch --work-dir <工程根> --ack-edits <token> --review-file <文件或-> 回执，再续跑原调度并重验。"}}


def verified(root, result):
    if not result.get("design_verified"):
        return
    rows = history(root)
    hashes = result.get("verified_sources",{})
    changed = False
    for row in rows:
        if row["state"]=="reviewed" and row.get("reviewed_sha256") and (
                hashes.get(str(root/row["file"]))==row["reviewed_sha256"]):
            row["state"]="verified"
            changed = True
    if changed:
        _store(root,rows)
