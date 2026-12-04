"""建立套件私有虚拟环境，配置 Python 解析库和 Icarus 工具。"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import tarfile
from urllib.request import urlopen
import venv
from zipfile import ZipFile, BadZipFile
from contextlib import contextmanager

ICARUS_ARCHIVE = "toolchain-iverilog-windows_amd64-1.2.1.tar.gz"
ICARUS_URL = "https://github.com/FPGAwars/toolchain-iverilog/releases/download/v1.2.1/" + ICARUS_ARCHIVE
ICARUS_SHA256 = "c75f801c60e738868af0227729ebccd0f953efa5fa34d01a0351c3a78cb41122"
COMPANION = "workbuddy-offline-windows-x64-cp311.zip"
WHEELS = {
    "nanobind_backend-1.0.0-cp311-cp311-win_amd64.whl": "691be892dcd6b4b1317d628b49bf3e688470f4f927ac316dca233ee19fab7ecd",
    "pyslang-12.0.0-cp311-abi3-win_amd64.whl": "90848d0a3853f7f4ed7f021df4af83c8e2130d7a498449c26f27a4509934596e",
}


def install_windows_archive(target, archive):
    """Publish a pinned relocatable binary tree only after a real compile and simulation."""
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staging = Path(tmp)
        if archive is None:
            archive = staging / ICARUS_ARCHIVE
            print("> INFO: [Icarus] Downloading pinned Windows x64 runtime", file=sys.stderr)
            with urlopen(ICARUS_URL, timeout=90) as response, archive.open("wb") as output:
                shutil.copyfileobj(response, output)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != ICARUS_SHA256:
            raise ValueError(f"Icarus SHA-256 mismatch: {archive}")
        tree = staging / "runtime"
        with tarfile.open(archive, "r:gz") as bundle:
            for member in bundle.getmembers():
                if member.isfile() and member.name.startswith(("bin/", "lib/ivl/")):
                    path = tree / member.name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.extractfile(member) as src, path.open("xb") as dst:
                        shutil.copyfileobj(src, dst)
        compiler, runner = binaries(tree)
        probe = staging / "probe.v"
        probe.write_text('module probe; initial $display("RVG_OK"); endmodule', encoding="ascii")
        backend = tree / "lib/ivl"
        image = staging / "probe.vvp"
        subprocess.run([compiler, "-g2001", "-B", ".", "-s", "probe", "-o", image, probe],
                       cwd=backend, check=True, capture_output=True, timeout=30)
        result = subprocess.run([runner, "-M", backend, image], check=True, capture_output=True, timeout=30)
        if b"RVG_OK" not in result.stdout.splitlines():
            raise ValueError("Windows Icarus smoke test did not run the design")
        tree.rename(target)


def binaries(prefix):
    """识别原生发行包和 Windows conda 的可执行文件布局。"""
    suffix = ".exe" if os.name == "nt" else ""
    for base in (prefix, prefix / "Library"):
        folder = base / "bin"
        compiler, runner = folder / ("iverilog" + suffix), folder / ("vvp" + suffix)
        if compiler.is_file() and runner.is_file():
            return compiler, runner
    raise ValueError(f"Icarus distribution is missing iverilog or vvp: {prefix}")


@contextmanager
def setup_lock(environment):
    """系统锁随进程退出释放，避免并行初始化同一解释器。"""
    with environment.with_name(environment.name + ".setup.lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def configure_icarus(environment, source=None, offline=False, archive=None):
    tools = environment / "tools"
    target = tools / "iverilog"
    if target.exists():
        return binaries(target)
    tools.mkdir(exist_ok=True)
    windows_x64 = sysconfig.get_platform() == "win-amd64"
    if windows_x64 and source is None and archive is not None:
        install_windows_archive(target, archive)
        return binaries(target)
    found = shutil.which("iverilog")
    if source is None and found:
        source = Path(found).resolve().parents[1]
    if source:
        compiler, runner = binaries(source)
        libraries = compiler.parent.parent / "lib"
        backends = [p.parent for p in libraries.glob("*/ivl/ivl") if p.is_file()]
        backend = libraries / "ivl"
        if not backend.is_dir() and len(backends) == 1:
            backend = backends[0]
        if not (backend / "vvp.conf").is_file():
            raise ValueError(f"Icarus installation is missing ivl backend files: {source}")
        with tempfile.TemporaryDirectory(dir=tools) as temp:
            staged = Path(temp, "iverilog")
            bindir = staged / "bin"
            bindir.mkdir(parents=True)
            for exe in (compiler, runner):
                shutil.copy2(exe, bindir)
            shutil.copytree(backend, staged / "lib/ivl")
            # Windows 后端目录包含运行时 DLL，同一组库也供 bin 下的两个进程加载。
            for lib in backend.glob("*.dll"):
                shutil.copy2(lib, bindir)
            licenses = compiler.parent.parent / "share/doc"
            if licenses.is_dir():
                for folder in licenses.glob("iverilog*"):
                    if folder.is_dir():
                        shutil.copytree(folder, staged / "share/doc" / folder.name)
            subprocess.run([str(binaries(staged)[1]), "-V"], check=True, capture_output=True)
            staged.rename(target)
    elif windows_x64:
        install_windows_archive(target, None)
    else:
        if offline:
            raise ValueError("Offline setup requires a local Icarus installation. Use --icarus-prefix to specify its directory.")
        conda = os.environ.get("CONDA_EXE") or shutil.which("conda")
        if not conda:
            raise ValueError("Install conda or use --icarus-prefix to specify an existing Icarus installation.")
        try:
            subprocess.run([conda, "create", "--yes", "--prefix", str(target),
                            "--override-channels", "-c", "conda-forge", "iverilog=13_0"], check=True)
            binaries(target)
        except (OSError, ValueError, subprocess.CalledProcessError):
            # 只回收本次新建的失败前缀，保留已配置的 Python 环境供重试。
            if target.is_dir() and not target.is_symlink():
                with tempfile.TemporaryDirectory(dir=tools) as failed:
                    target.rename(Path(failed, "incomplete"))
            raise
    return binaries(target)


def environment_path(skill, root, override):
    if override:
        return Path(override).expanduser().absolute()
    local = (root or skill) / ".venv"
    if root or (local / "pyvenv.cfg").is_file():
        return local
    cache = os.environ.get("LOCALAPPDATA" if os.name == "nt" else "XDG_CACHE_HOME")
    owner = hashlib.sha256(os.path.normcase(str(skill)).encode()).hexdigest()[:16]
    legacy = (Path(cache) if cache else Path.home() / ".cache") / "readable-verilog" / owner / ".venv"
    return legacy if (legacy / "pyvenv.cfg").is_file() else local


def probe_python(python, environment, skill, *, capture=False):
    """使用目标解释器检查隔离前缀、已锁定依赖和实际导入的套件路径。"""
    probe = """
import sys
from importlib import import_module
from importlib.metadata import distribution
from pathlib import Path
env, skill = map(Path, sys.argv[1:])
if Path(sys.prefix).resolve() != env.resolve() or sys.prefix == sys.base_prefix:
    print(f"Interpreter is not isolated or its path does not match the target: {sys.prefix}", file=sys.stderr)
    sys.exit(3)
failed = False
for line in (skill / 'requirements.txt').read_text().splitlines():
    name, pinned = line.split('==')
    try:
        dist = distribution(name)
        location = Path(dist.locate_file("")).resolve()
        if dist.version != pinned or not location.is_relative_to(env.resolve()):
            raise ValueError(f"found version {dist.version} at {location}")
        module = import_module(name.replace('-', '_'))
        if not module.__file__ or not Path(module.__file__).resolve().is_relative_to(env.resolve()):
            raise ValueError(f"Module was imported from outside the target environment: {module.__file__}")
        if name == "pyslang":
            from pyslang import syntax
            syntax.SyntaxTree.fromText("module environment_probe; endmodule")
    except (ImportError, OSError, ValueError, AttributeError, RuntimeError) as error:
        print(f"{line}: {error}", file=sys.stderr)
        failed = True
if failed:
    sys.exit(4)
try:
    import verilog_generator
    if Path(verilog_generator.__file__).resolve().parent != skill / 'scripts/verilog_generator':
        raise ImportError(f"Suite was imported from the wrong path: {verilog_generator.__file__}")
except ImportError as error:
    print(f"verilog_generator: {error}", file=sys.stderr)
    sys.exit(5)
"""
    return subprocess.run([str(python), "-IB", "-X", "utf8", "-c", probe, str(environment), str(skill)],
                          capture_output=capture, encoding="utf-8", errors="replace", timeout=30)


def configure(environment, source, wheelhouse, check, archive=None):
    skill = Path(__file__).resolve().parents[1]
    if environment.is_symlink():
        raise ValueError("Cannot write to a linked virtual environment.")
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    status = probe_python(python, environment, skill).returncode if python.is_file() else None
    if status == 0:
        try:
            binaries(environment / "tools/iverilog")
            return python
        except ValueError:
            if check:
                raise
    if check and not python.is_file():
        raise ValueError(f"Environment is missing its Python interpreter: {python}")
    if check:
        raise ValueError(f"Environment is not ready: {environment}")
    environment.parent.mkdir(parents=True, exist_ok=True)
    with setup_lock(environment):
        if not (environment / "pyvenv.cfg").is_file():
            if environment.exists() and any(environment.iterdir()):
                raise ValueError(f"Target must be an empty directory or a virtual environment: {environment}")
            venv.EnvBuilder(with_pip=True).create(environment)
        status = probe_python(python, environment, skill).returncode
        if status not in (0, 4, 5):
            raise ValueError(f"Could not verify the isolated interpreter: {python}")
        if status == 4:
            # An existing venv may have been created with --without-pip.
            if subprocess.run([str(python), "-I", "-m", "pip", "--version"], capture_output=True).returncode:
                subprocess.run([str(python), "-I", "-m", "ensurepip"], check=True)
            options = ["--no-index", "--find-links", str(wheelhouse)] if wheelhouse else []
            subprocess.run([str(python), "-I", "-m", "pip", "install", "--disable-pip-version-check",
                            "--no-input", "--force-reinstall", *options, "-r", str(skill / "requirements.txt")], check=True)
        if status:
            site = subprocess.check_output([str(python), "-I", "-X", "utf8", "-c",
                                            "import sysconfig;print(sysconfig.get_path('purelib'))"], encoding="utf-8").strip()
            directory = Path(site)
            if not directory.resolve().is_relative_to(environment.resolve()):
                raise ValueError("Python installation target is outside the virtual environment.")
            # ASCII 路径字面量也适用于按本地代码页读取 .pth 的 Python。
            binding = f"import sys; sys.path.append({ascii(str(skill / 'scripts'))})\n"
            (directory / "readable_verilog.pth").write_text(binding, encoding="ascii")
        configure_icarus(environment, source, offline=wheelhouse is not None, archive=archive)
        if probe_python(python, environment, skill).returncode:
            raise ValueError(f"Could not load the suite or its pinned dependencies after setup: {python}")
        return python


def main(root=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--icarus-prefix", type=Path, help="use an existing Icarus distribution for offline setup")
    parser.add_argument("--env-dir", type=Path, help="path to the virtual environment (or set READABLE_VERILOG_ENV)")
    parser.add_argument("--wheelhouse", type=Path, help="install offline from a local wheel directory")
    parser.add_argument("--offline-bundle", type=Path, help="WorkBuddy companion ZIP (Windows x64)")
    parser.add_argument("--blocked-markdown", type=Path, help="write the project verification blocker on setup failure")
    parser.add_argument("--check", action="store_true", help="check the environment and print the interpreter path on success")
    args = parser.parse_args()
    try:
        skill = Path(__file__).resolve().parents[1]
        environment = environment_path(skill, root, args.env_dir or os.environ.get("READABLE_VERILOG_ENV"))
        wheelhouse = args.wheelhouse
        if wheelhouse is None and any((skill / "wheelhouse").glob("*.whl")):
            wheelhouse = skill / "wheelhouse"
        windows_cp311 = (sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11)
                         and sysconfig.get_platform() == "win-amd64")
        if wheelhouse is None and windows_cp311:
            # A marketplace copies its source subtree; the DSH npm package retains the suite root.
            for bundle, marker in ((skill.parent, ".codebuddy-plugin/plugin.json"), (skill.parents[1], "VERSION"),
                                   (skill.parents[1], "cordis.patch.yml")):
                bundled = bundle / "assets/offline/windows-x64-cp311/wheelhouse"
                if (bundle / marker).is_file() and bundled.is_dir():
                    wheelhouse = bundled
                    break
        archives = (skill / "offline" / ICARUS_ARCHIVE,
                    skill.parents[1] / "assets/offline/windows-x64-icarus" / ICARUS_ARCHIVE)
        archive = next((path for path in archives if path.is_file()), None)
        companion = args.offline_bundle or Path.cwd() / COMPANION
        if not args.check and (args.offline_bundle or companion.is_file()):
            if not windows_cp311:
                raise ValueError("The offline companion requires Windows x64 CPython 3.11")
            with tempfile.TemporaryDirectory() as temp, ZipFile(companion) as bundle:
                folder = Path(temp)
                archive = folder / ICARUS_ARCHIVE
                archive.write_bytes(bundle.read(ICARUS_ARCHIVE))
                if hashlib.sha256(archive.read_bytes()).hexdigest() != ICARUS_SHA256:
                    raise ValueError("Icarus companion checksum mismatch")
                if windows_cp311 and not wheelhouse:
                    for filename, sha in WHEELS.items():
                        data = bundle.read("wheelhouse/" + filename)
                        if hashlib.sha256(data).hexdigest() != sha:
                            raise ValueError(f"Companion wheel checksum mismatch: {filename}")
                        (folder / filename).write_bytes(data)
                    wheelhouse = folder
                python = configure(environment, args.icarus_prefix, wheelhouse, False, archive)
        else:
            python = configure(environment, args.icarus_prefix, wheelhouse, args.check, archive)
        print(str(python) if args.check else f"> INFO: [Environment] Python={python}")
    except (OSError, KeyError, ValueError, BadZipFile, tarfile.TarError, subprocess.SubprocessError) as error:
        if args.blocked_markdown or not args.check:
            # Even the developer bootstrap via runpy can fail before importing the package.
            import runpy
            writer = runpy.run_path(str(skill / "scripts/verilog_generator/blocked_report.py"))["write_blocked"]
            writer(args.blocked_markdown or Path("output/verification-blocked.md"), [sys.executable, *sys.argv], error)
        print(f"> ERR: [Environment] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
