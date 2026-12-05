"""Prepare Pandoc's embedded pictures and table grids for LibreOffice import."""
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit
from xml.dom.minidom import parseString
from zipfile import ZipFile


WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
DRAWING = "http://schemas.openxmlformats.org/drawingml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def check_media(node, root):
    """Resolve Markdown images relative to the current input before Pandoc embeds them."""
    if isinstance(node, list):
        for item in node:
            check_media(item, root)
    elif isinstance(node, dict):
        if node.get("t") == "Image":
            ref = node["c"][-1][0]
            uri = urlsplit(ref)
            image = Path(unquote(uri.path)).resolve()
            if uri.scheme or uri.netloc or root not in image.parents or not image.is_file():
                raise ValueError(f"Image outside the delivery or unavailable: {ref}")
        for item in node.values():
            check_media(item, root)


def child(parent, name, *, first=False):
    for node in parent.childNodes:
        if node.namespaceURI == WORD and node.localName == name:
            return node
    node = parent.ownerDocument.createElementNS(WORD, "w:" + name)
    return parent.insertBefore(node, parent.firstChild if first else None)


def prepare(source, destination):
    with ZipFile(source) as original, ZipFile(destination, "w") as output:
        doc = parseString(original.read("word/document.xml"))
        for picture in doc.getElementsByTagNameNS(DRAWING, "blip"):
            if not picture.hasAttributeNS(REL, "embed") or picture.hasAttributeNS(REL, "link"):
                raise ValueError("Expected an embedded image in the Pandoc document")
            paragraph = picture.parentNode
            while paragraph and (paragraph.namespaceURI, paragraph.localName) != (WORD, "p"):
                paragraph = paragraph.parentNode
            if paragraph:
                child(child(paragraph, "pPr", first=True), "jc").setAttributeNS(WORD, "w:val", "center")
        for table in doc.getElementsByTagNameNS(WORD, "tbl"):
            props = child(table, "tblPr", first=True)
            child(props, "jc").setAttributeNS(WORD, "w:val", "center")
            borders = child(props, "tblBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                edge = child(borders, side)
                for key, value in (("val", "single"), ("sz", "6"), ("color", "B6C2CB")):
                    edge.setAttributeNS(WORD, "w:" + key, value)
        for entry in original.infolist():
            data = doc.toxml(encoding="utf-8") if entry.filename == "word/document.xml" else original.read(entry)
            output.writestr(entry, data)


if __name__ == "__main__":
    if sys.argv[1] == "--check-media":
        check_media(json.loads(Path(sys.argv[2]).read_bytes()), Path(sys.argv[3]).resolve())
    else:
        prepare(Path(sys.argv[1]), Path(sys.argv[2]))
