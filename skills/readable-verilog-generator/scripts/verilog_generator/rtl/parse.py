"""在一个 source manager 内解析 RTL，保留字节位置。"""
from pathlib import Path

import pyslang
from pyslang import parsing, syntax


def options():
    dialect = pyslang.LanguageVersion.v1364_2005
    settings = [parsing.LexerOptions(), parsing.ParserOptions(), parsing.PreprocessorOptions()]
    for setting in settings:
        setting.languageVersion = dialect
    return pyslang.Bag(settings)


def parse_text(text, path=None):
    manager = pyslang.SourceManager()
    name = str(path or "input.v")
    tree = syntax.SyntaxTree.fromText(text, manager, name, name, options())
    if any(d.isError() for d in tree.diagnostics):
        raise ValueError(pyslang.DiagnosticEngine.reportAll(manager, tree.diagnostics))
    return tree


def source_tokens(tree):
    result = []
    def collect(node):
        if isinstance(node, parsing.Token) and node.rawText and not node.isMissing:
            result.append(node)
    tree.root.visit(collect)
    return result


def parse_files(files, includes, *, systemverilog=False):
    manager = pyslang.SourceManager()
    for directory in includes:
        manager.addUserDirectories(str(Path(directory).resolve()))
    paths = [str(Path(f).resolve(strict=True)) for f in files]
    return manager, syntax.SyntaxTree.fromFiles(paths, manager, pyslang.Bag() if systemverilog else options())
