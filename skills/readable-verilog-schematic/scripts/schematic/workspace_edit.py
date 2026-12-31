"""Whole-source edits and coordinated reset previews use the same publication path."""
import hashlib
import json
import re

from .parameters import fresh, publish_batch, validate_batch
from .resets import plan
from .revisions import change


def source_bytes(original, value):
    if not isinstance(value,str) or "\0" in value:
        raise ValueError("请输入有效的 UTF-8 源码")
    # Textareas normalize newlines. Keep the original BOM and file convention.
    newline="\r\n" if "\r\n" in original else "\n"
    value=value.replace("\r\n","\n").replace("\n",newline).lstrip("\ufeff")
    if original.startswith("\ufeff"):
        value="\ufeff"+value
    # Do not turn editing into a way to introduce new external file access or system tasks.
    for pattern in (r"\x60[^\r\n]*",r"\$[a-zA-Z_]\w*[^;]*;"):
        if re.findall(pattern,original)!=re.findall(pattern,value):
            raise ValueError("请保留原有宏、预处理指令及系统任务")
    return value.encode()


def update(snapshot,root,sources,includes,top,data,action):
    current,sites=fresh(snapshot,root,sources,includes,top)
    if action=="reset-options":
        return plan(root,current,sites)
    kind=data.get("kind")
    target=current["top"]
    if kind=="source":
        file=data.get("file")
        if file not in current["rtlFiles"]:
            raise ValueError("只能编辑当前工程源清单中的 RTL")
        updates={file:source_bytes(current["files"][file],data.get("code"))}
    elif kind=="reset":
        updates,_=plan(root,current,sites,data.get("settings",{}))
    else:
        raise ValueError("未知修改类型")
    if not updates:
        raise ValueError("复位设置没有变化")
    result=validate_batch(root,current,sites,updates,target)
    if kind=="reset" and any(g["ports"]!=result["graphs"].get(k,{}).get("ports") for k,g in current["graphs"].items()):
        raise ValueError("复位调整改变了端口或层次，未保存")
    changes=[]
    for file,raw in updates.items():
        paths=[p for p,g in current["graphs"].items() if (g.get("src") or {}).get("file")==file]
        names=sorted({current["graphs"][p]["module"] for p in paths})
        record=change(file,current["files"][file].encode(),raw,kind,
                      ", ".join(names) or file,target,", ".join(names))
        record["instances"]=paths
        changes.append(record)
    stamp=hashlib.sha256(json.dumps([current["revision"],kind,
        sorted((r["file"],r["after"]) for r in changes)]).encode()).hexdigest()
    if action=="workspace-diff":
        return {"changes":changes,"token":stamp}
    if kind=="reset" and data.get("token")!=stamp:
        raise ValueError("请重新预览当前复位配置后再应用")
    publish_batch(root,sources,includes,top,current,updates,changes)
    return {"saved":list(updates)}
