"""Compare original source with a comment-only edit before preprocessing."""
from pathlib import Path
import re

import pyslang
from pyslang import parsing


def signature(path):
    source = Path(path).read_text(encoding="utf-8-sig")
    manager = pyslang.SourceManager()
    allocation = pyslang.BumpAllocator()
    diagnostics = pyslang.Diagnostics()
    lexer = parsing.Lexer(manager.assignText(source), allocation, diagnostics, manager)
    code, comments = [], []
    track_lines = "`__LINE__" in source
    while True:
        token = lexer.lex()
        for trivia in token.trivia:
            kind, text = trivia.kind.name, trivia.getRawText()
            if kind == "LineComment" and not re.search(
                    r"\b(pragma|synopsys|synthesis|verilator|translate_(on|off)|altera|xilinx)\b", text, re.I):
                comments.append(text)
            elif kind not in {"Whitespace", "EndOfLine"}:
                code.append((kind, text))
        if token.kind.name == "EndOfFile":
            break
        line = manager.getLineNumber(token.location) if track_lines else None
        code.append((token.kind.name, token.rawText, line))
    if any(d.isError() for d in diagnostics):
        raise ValueError(pyslang.DiagnosticEngine.reportAll(manager, diagnostics))
    # Macro arguments and continuation newlines can be meaningful even with identical tokens.
    directives, continued = [], False
    for line in source.splitlines():
        if continued or line.lstrip().startswith("`"):
            directives.append(line)
            continued = line.rstrip().endswith("\\")
    return (code, directives), comments


def compare(before, after):
    original, old_comments = signature(before)
    candidate, new_comments = signature(after)
    same_code, changed = original == candidate, old_comments != new_comments
    return {"passed": same_code and changed, "code_unchanged": same_code, "comments_changed": changed}


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["comment-check", *sys.argv[1:]]))
