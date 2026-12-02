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
import venv
from contextlib import contextmanager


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


def configure_icarus(environment, source=None, offline=False):
    tools = environment / "tools"
    target = tools / "iverilog"
    if target.exists():
        return binaries(target)
    tools.mkdir(exist_ok=True)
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


def configure(environment, source, wheelhouse, check):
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
            site = subprocess.check_output([str(python), "-I", "-c",
                                            "import sysconfig;print(sysconfig.get_path('purelib'))"], text=True).strip()
            directory = Path(site)
            if not directory.resolve().is_relative_to(environment.resolve()):
                raise ValueError("Python installation target is outside the virtual environment.")
            # ASCII 路径字面量也适用于按本地代码页读取 .pth 的 Python。
            binding = f"import sys; sys.path.append({ascii(str(skill / 'scripts'))})\n"
            (directory / "readable_verilog.pth").write_text(binding, encoding="ascii")
        configure_icarus(environment, source, offline=wheelhouse is not None)
        if probe_python(python, environment, skill).returncode:
            raise ValueError(f"Could not load the suite or its pinned dependencies after setup: {python}")
        return python


def main(root=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--icarus-prefix", type=Path, help="use an existing Icarus distribution for offline setup")
    parser.add_argument("--env-dir", type=Path, help="path to the virtual environment (or set READABLE_VERILOG_ENV)")
    parser.add_argument("--wheelhouse", type=Path, help="install offline from a local wheel directory")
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
            for bundle, marker in ((skill.parent, ".codebuddy-plugin/plugin.json"), (skill.parents[1], "cordis.patch.yml")):
                bundled = bundle / "assets/offline/windows-x64-cp311/wheelhouse"
                if (bundle / marker).is_file() and bundled.is_dir():
                    wheelhouse = bundled
                    break
        python = configure(environment, args.icarus_prefix, wheelhouse, args.check)
        print(str(python) if args.check else f"> INFO: [Environment] Python={python}")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"> ERR: [Environment] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
