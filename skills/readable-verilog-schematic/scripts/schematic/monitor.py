"""Check RTL every five seconds per server. Dispatch notifications have an independent clock."""
from threading import Condition
from time import monotonic, time
import json
import re

from .extract import extract, project_files
from .revisions import history_file
from verilog_generator.workspaces.layout import protected


def _stamp(path):
    try:
        info = path.stat()
        return (info.st_mtime_ns, info.st_size, info.st_ino)
    except OSError:
        return None


def progress_of(report):
    """Keep the dispatcher's order, including returns, user waits and optional stages."""
    stage = report.get("stage_progress") or {}
    action = report.get("next_action") or {}
    items = stage.get("todos") or action.get("stage_update", {}).get("arguments", {}).get("todos", [])
    rows = []
    for entry in items:
        if entry["status"] not in ("completed","in_progress","pending"):
            return None
        title = re.sub(r"^RTL \d+\. | \([\w-]+\)$", "", entry['content'])
        rows.append({"title": title, "state": entry["status"]})
    status = report.get("status", "")
    if not rows:
        return None
    if report.get("passed") and status in {"complete", "design_verified"}:
        state = "已完成"
    elif status.startswith("await_") or action.get("wait_for_user_reply"):
        state = "等待确认"
    elif status.startswith(("repair_", "diagnose_", "revise")):
        state = "待修正"
    elif status in {"synthesize_external", "verify_external"}:
        state = "等待外部工具"
    elif status.startswith("blocked") or status == "resolve_goal_conflict":
        state = "受阻"
    else:
        state = "进行中"
    return {"state":state, "step":status, "rows":rows,
            "completed":sum(r["state"]=="completed" for r in rows)}


class Monitor:
    """A single last-good design snapshot with independent graph and progress clocks."""
    def __init__(self, root, sources, includes, top):
        self.root = root
        self.args = (root, sources, includes, top)
        self.changed = Condition()
        self.closed = False
        self.snapshot = {"project":root.name, "top":top, "revision":None, "graphs":{}, "files":{}}
        self.version = 0
        self.progress = None
        self.progress_stamp = None
        self.history_stamp = None
        self.sources_stamp = None
        self.next_poll = self.next_rtl = self.checked = 0
        self.updated = None
        self.health = "waiting"
        self.message = ""
        self.tick(force=True)

    def _progress(self):
        legacy = (self.root/"spec.json").is_file() or (self.root/"model.py").is_file()
        folder = self.root/(".readable-verilog" if legacy else "reports/workflow")
        path = folder/"last-run.json"
        if any(protected(p) for p in (path,folder,folder.parent)):
            path = None
        stamp = (path, _stamp(path)) if path else None
        if stamp != self.progress_stamp:
            try:
                self.progress = progress_of(json.loads(path.read_bytes())) if stamp and stamp[1] else None
            except (OSError, ValueError, AttributeError, KeyError, TypeError):
                # Dispatch can replace an incomplete JSON file on the next poll.
                return
            self.progress_stamp = stamp
            self.version += 1
            self.changed.notify_all()

    def _inputs(self):
        root,sources,includes,top = self.args
        try:
            files,inc,configured = project_files(root,sources,includes)
            paths = set(files)
            paths.update(root/name for name in self.snapshot["files"])
            return (top or configured,tuple(files),tuple(inc),tuple((p,_stamp(p)) for p in sorted(paths)))
        except (OSError,ValueError,AttributeError,TypeError) as exc:
            return str(exc)

    def tick(self, force=False):
        now = monotonic()
        if not force and now < self.next_poll:
            return
        self.next_poll = now + .18
        with self.changed:
            self._progress()
            try:
                stamp = _stamp(history_file(self.root))
            except (OSError,ValueError):
                stamp = None
            if stamp!=self.history_stamp:
                self.history_stamp=stamp
                self.version+=1
                self.changed.notify_all()
            if not force and now < self.next_rtl:
                return
            self.next_rtl = now + 5
            self.checked = int(time()*1000)
            self.version += 1
            self.changed.notify_all()
            signature = self._inputs()
            if not force and signature == self.sources_stamp and self.health == "ready":
                return
            try:
                candidate = extract(*self.args)
                if self._inputs() != signature:
                    # A writer replaced an input while parsing. Do not publish mixed revisions.
                    raise ValueError("正在写入 RTL，下一轮自动重试")
                self.snapshot = candidate
                self.updated = int(time()*1000)
                self.health,self.message = "ready",""
            except (OSError,ValueError,RuntimeError,AttributeError,TypeError,IndexError) as exc:
                self.message = str(exc)[:1200]
                empty = not self.snapshot["graphs"] and "未找到有效的 Verilog" in self.message
                self.health = "waiting" if empty else "error"
            self.sources_stamp = signature

    def status(self):
        progress = self.progress
        if progress and self.progress_stamp and self.progress_stamp[1]:
            last = self.progress_stamp[1][0]
            progress = {**progress, "recorded":last//1_000_000}
            if progress["state"]=="已完成" and (self.health!="ready" or any(
                    (_stamp(self.root/f) or (last+1,))[0]>last for f in self.snapshot["files"])):
                progress = {**progress, "state":"源码已变更", "stale":True}
        return {"serial":self.version, "history":str(self.history_stamp), "revision":self.snapshot["revision"], "health":self.health,
                "message":self.message, "checked":self.checked, "updated":self.updated, "progress":progress}

    def events(self):
        last = -1
        while True:
            with self.changed:
                self.changed.wait_for(lambda: last!=self.version or self.closed, timeout=12)
                if self.closed:
                    return
                update = self.status() if self.version!=last else None
                last = self.version
            yield update
