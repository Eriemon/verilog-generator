"""Local HDL browser with explicit, revision-checked parameter and layout saves."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import mimetypes
import math
import os
import tempfile
from .monitor import Monitor
from urllib.parse import urlsplit

from .extract import preview
from .parameters import save_parameters
from .edits import edit
from .revisions import history, respond
from .workspace_edit import update
from verilog_generator.workspaces.layout import protected

WEB = Path(__file__).resolve().parents[2]/"assets/web"
if not WEB.is_dir():
    WEB = Path(__file__).with_name("web")
ASSETS = {"index.html", "workspace.css", "diagram.js", "app.js", "editor.js", "vendor/elk.bundled.js", "vendor/LICENSE.md"}


def layout_path(root):
    area = ".readable-verilog" if (root/"spec.json").is_file() or (root/"model.py").is_file() else "reports/workflow"
    file = root/area/"schematic/layout.json"
    if any(protected(p) for p in (file,*file.parents) if p.is_relative_to(root)):
        raise ValueError("布局目录包含链接")
    return file


def validate_layout(data):
    """Never forward arbitrary non-numeric SVG coordinates from a saved file."""
    def point(p):
        return isinstance(p,list) and len(p)==2 and all(
            type(x) in (int,float) and abs(x)<1e8 and math.isfinite(x) for x in p)

    if not isinstance(data,dict):
        raise ValueError("布局格式无效")
    for entry in data.values():
        if not isinstance(entry,dict) or set(entry)!={"positions","bends","locks"}:
            raise ValueError("只接受模块位置、折点与锁定记录")
        if not isinstance(entry["positions"],dict) or not all(point(p) for p in entry["positions"].values()):
            raise ValueError("模块坐标无效")
        if not isinstance(entry["bends"],dict) or not all(isinstance(route,list) and
                4<=len(route)<=4096 and all(point(p) for p in route) for route in entry["bends"].values()):
            raise ValueError("连线坐标无效")
        if not isinstance(entry["locks"],list) or not all(isinstance(s,str) for s in entry["locks"]):
            raise ValueError("锁定列表无效")
    return data


def save_layout(root, top, data):
    validate_layout(data)
    path = layout_path(root)
    path.parent.mkdir(parents=True,exist_ok=True)
    layouts = json.loads(path.read_bytes()) if path.is_file() else {}
    layouts[top] = data
    with tempfile.NamedTemporaryFile(dir=path.parent,mode="w",encoding="utf8",delete=False) as temp:
        json.dump(layouts,temp,ensure_ascii=False,allow_nan=False)
    try:
        os.replace(temp.name,path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def create_server(work, sources=(), includes=(), top=None, port=0):
    root = Path(work).resolve(strict=True)
    live = Monitor(root, sources, includes, top)

    class Server(ThreadingHTTPServer):
        def service_actions(self):
            live.tick()

        def server_close(self):
            with live.changed:
                live.closed = True
                live.changed.notify_all()
            super().server_close()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def reply(self,data,media="application/json",status=200):
            if not isinstance(data,bytes):
                data = json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type",media+"; charset=utf-8")
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'")
            self.end_headers()
            self.wfile.write(data)

        def permitted(self):
            host = f"127.0.0.1:{self.server.server_port}"
            return (self.headers.get("Host")==host and
                    self.headers.get("Origin","http://"+host)=="http://"+host and
                    self.headers.get("Sec-Fetch-Site")!="cross-site")

        def stream(self):
            self.send_response(200)
            self.send_header("Content-Type","text/event-stream")
            self.send_header("Cache-Control","no-cache, no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            try:
                for event in live.events():
                    packet = "data: "+json.dumps(event) if event else ": keepalive"
                    self.wfile.write((packet+"\n\n").encode())
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return

        def do_GET(self):
            if not self.permitted():
                return self.reply({"error":"仅限本机同源访问"},status=403)
            name = urlsplit(self.path).path[1:] or "index.html"
            if name in ASSETS:
                media = "text/javascript" if name.endswith(".js") else mimetypes.guess_type(name)[0] or "text/plain"
                return self.reply((WEB/name).read_bytes(),media)
            if name=="api/events":
                return self.stream()
            if name=="api/revisions":
                try:
                    return self.reply(history(root))
                except (ValueError,OSError) as error:
                    return self.reply({"error":str(error)},status=400)
            if name!="api/design":
                return self.reply({"error":"Not found"},status=404)
            try:
                with live.changed:
                    snapshot = live.snapshot
                    file = layout_path(root)
                    layouts = json.loads(file.read_bytes()) if file.is_file() else {}
                    self.reply({**snapshot, "live":live.status(), "parameterWrite":True, "rtlEdit":True, "workspaceEdit":True, "layout":validate_layout(layouts.get(snapshot["top"],{}))})
            except (ValueError,OSError) as error:
                self.reply({"error":str(error)},status=400)

        def do_POST(self):
            if not self.permitted() or self.headers.get("X-Schematic")!="1":
                return self.reply({"error":"需要本机工作台请求"},status=403)
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0<size<=2_000_000:
                    raise ValueError("请求大小无效")
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict):
                    raise ValueError("请求格式无效")
                with live.changed:
                    snapshot = live.snapshot
                    if data.get("revision")!=snapshot["revision"]:
                        raise ValueError("工程源码已改变，请关闭窗口并重新打开最新版本")
                    if self.path=="/api/reply":
                        respond(root,data)
                        live.tick(force=True)
                        self.reply({"live":live.status()})
                    elif self.path in ("/api/reset-options","/api/workspace-diff","/api/workspace-save"):
                        if live.health!="ready":
                            raise ValueError("当前源码与已解析版本不一致，请先修复外部修改")
                        result=update(snapshot,root,sources,includes,top,data,self.path[5:])
                        if self.path=="/api/workspace-save":
                            live.tick(force=True)
                            result["live"]=live.status()
                        self.reply(result)
                    elif self.path=="/api/layout":
                        if not snapshot["graphs"]:
                            raise ValueError("暂无可保存的模块布局")
                        save_layout(root,snapshot["top"],data["layout"])
                        self.reply({"saved":True})
                    elif self.path=="/api/preview":
                        self.reply(preview(snapshot,root,sources,includes,data["path"],data["values"]))
                    elif self.path in ("/api/selection","/api/diff","/api/edit"):
                        if live.health!="ready":
                            raise ValueError("请先修正工程解析错误")
                        result=edit(snapshot,root,sources,includes,top,data,self.path[5:])
                        if self.path=="/api/edit":
                            live.tick(force=True)
                            result["live"]=live.status()
                        self.reply(result)
                    elif self.path=="/api/parameters":
                        if live.health!="ready":
                            raise ValueError("当前工程未成功解析，请先修正 RTL")
                        file = save_parameters(snapshot,root,sources,includes,top,data["path"],data["values"])
                        live.tick(force=True)
                        self.reply({"saved":file, "live":live.status()})
                    elif self.path=="/api/refresh":
                        live.tick(force=True)
                        if live.health!="ready":
                            raise ValueError(live.message)
                        self.reply({**live.snapshot, "live":live.status()})
                    else:
                        self.reply({"error":"Not found"},status=404)
            except (ValueError,KeyError,TypeError,RuntimeError,OSError) as error:
                self.reply({"error":str(error)},status=400)

    return Server(("127.0.0.1",port),Handler)


def serve(args):
    if not 0<=args.port<=65535:
        raise ValueError("端口应为 0 至 65535")
    with create_server(args.work_dir,args.source,args.include,args.top,args.port) as server:
        print(f"> INFO: [Schematic] http://127.0.0.1:{server.server_port}/",flush=True)
        try:
            server.serve_forever(poll_interval=.2)
        except KeyboardInterrupt:
            pass
    return 0
