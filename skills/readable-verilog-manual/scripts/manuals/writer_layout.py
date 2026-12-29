"""Prepare Pandoc's embedded pictures and table grids for LibreOffice import."""
import json
from datetime import date
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit
from xml.sax.saxutils import escape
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


def spec_layout(doc, *, manual=False):
    """Apply direct formatting so Pandoc theme fonts cannot override the printed spec."""
    sections = [0, 0, 0]
    title = ""
    equation = 0
    has_index = any(t.firstChild and t.firstChild.data in ("插图目录", "表格目录")
                    for t in doc.getElementsByTagNameNS(WORD, "t"))
    for p in doc.getElementsByTagNameNS(WORD, "p"):
        props = child(p, "pPr", first=True)
        styles = props.getElementsByTagNameNS(WORD, "pStyle")
        style = styles[0].getAttributeNS(WORD, "val") if styles else ""
        level = {"Heading1": 1, "Heading2": 2, "Heading3": 3, "Heading4": 4}.get(style)
        cell = p.parentNode.localName == "tc"
        code = style == "SourceCode"
        text = "".join(t.firstChild.data for t in p.getElementsByTagNameNS(WORD, "t") if t.firstChild)
        if level == 1 and not title and text != "RTL 设计规格":
            title = text
        caption = not cell and not code and text.startswith(("表 ", "图 ")) and "　" in text
        if caption:
            child(props, "jc").setAttributeNS(WORD, "w:val", "center")
        if p.getElementsByTagNameNS("*", "oMathPara"):
            equation += 1
            for position, align in ((5103, "center"), (10206, "right")):
                tab = doc.createElementNS(WORD, "w:tab")
                tab.setAttributeNS(WORD, "w:val", align)
                tab.setAttributeNS(WORD, "w:pos", str(position))
                child(props, "tabs").appendChild(tab)
            math = p.getElementsByTagNameNS("*", "oMathPara")[0]
            leading = doc.createElementNS(WORD, "w:r")
            child(leading, "tab")
            p.insertBefore(leading, math)
            # Center the existing math between the first tab and the right-hand number.
            for expr in list(math.getElementsByTagNameNS("*", "oMath")):
                p.insertBefore(expr, math)
            p.removeChild(math)
            trailing = leading.cloneNode(True)
            child(trailing, "t").appendChild(doc.createTextNode(f"({equation})"))
            p.appendChild(trailing)
        size = {1: 44, 2: 32, 3: 26, 4: 24}.get(level, 21 if cell or caption else 20 if code else 22)
        spacing = child(props, "spacing")
        spacing.setAttributeNS(WORD, "w:line", "240" if cell or code else "312")
        spacing.setAttributeNS(WORD, "w:lineRule", "auto")
        spacing.setAttributeNS(WORD, "w:after", "0" if cell or code else "80")
        if level or (caption and text.startswith("表 ")) or p.getElementsByTagNameNS(DRAWING, "blip"):
            child(props, "keepNext")
        if code:
            child(props, "keepLines")
            child(props, "shd").setAttributeNS(WORD, "w:fill", "F4F4F4")
            child(props, "ind").setAttributeNS(WORD, "w:left", "200")
        if level in (2, 3, 4):
            if has_index and level == 2 and not sections[0]:
                child(props, "pageBreakBefore")
            for i in range(level - 1, len(sections)):
                sections[i] = 0
            sections[level-2] += 1
            texts = p.getElementsByTagNameNS(WORD, "t")
            if texts and texts[0].firstChild:
                heading = texts[0].firstChild
                if level == 3 and ". " in heading.data and heading.data.partition(". ")[0].isdigit():
                    heading.data = heading.data.partition(". ")[2]
                heading.data = ".".join(map(str, sections[:level-1])) + "　" + heading.data
        for run in p.getElementsByTagNameNS(WORD, "r"):
            rpr = child(run, "rPr", first=True)
            fonts = child(rpr, "rFonts")
            for key in ("ascii", "hAnsi"):
                fonts.setAttributeNS(WORD, "w:" + key, "Consolas" if code else "Times New Roman")
            fonts.setAttributeNS(WORD, "w:eastAsia", "Microsoft YaHei")
            child(rpr, "color").setAttributeNS(WORD, "w:val", "000000")
            child(rpr, "sz").setAttributeNS(WORD, "w:val", str(size))
            if level:
                child(rpr, "b")
    widths = (2041, 1021, 1429, 5715) if manual else (1531, 1123, 1429, 6123)
    for table in doc.getElementsByTagNameNS(WORD, "tbl"):
        signal_table = False
        for i, row in enumerate(table.getElementsByTagNameNS(WORD, "tr")):
            props = child(row, "trPr", first=True)
            child(props, "cantSplit")
            if i == 0:
                child(props, "tblHeader")
            cells = row.getElementsByTagNameNS(WORD, "tc")
            if i == 0 and cells:
                texts = cells[0].getElementsByTagNameNS(WORD, "t")
                signal_table = "".join(t.firstChild.data for t in texts if t.firstChild).strip() in {"信号", "信号名称"}
                if signal_table and len(cells) == 4:
                    for col, width in zip(table.getElementsByTagNameNS(WORD, "gridCol"), widths):
                        col.setAttributeNS(WORD, "w:w", str(width))
            for j, cell in enumerate(cells):
                if signal_table:
                    tc = child(cell, "tcPr", first=True)
                    if len(cells) == 4:
                        child(tc, "tcW").setAttributeNS(WORD, "w:w", str(widths[j]))
                        child(tc, "tcW").setAttributeNS(WORD, "w:type", "dxa")
                    child(tc, "vAlign").setAttributeNS(WORD, "w:val", "center")
                centered = i == 0 or (signal_table and j < len(cells)-1) or (j == 1 and len(cells) == 3)
                align = "center" if centered else "left"
                for p in cell.getElementsByTagNameNS(WORD, "p"):
                    child(child(p, "pPr"), "jc").setAttributeNS(WORD, "w:val", align)
    for section in doc.getElementsByTagNameNS(WORD, "sectPr"):
        for key, value in {"w":11906, "h":16838}.items():
            child(section, "pgSz").setAttributeNS(WORD, "w:" + key, str(value))
        for key, value in {"top":1134, "bottom":1134, "left":850, "right":850, "header":540, "footer":540}.items():
            child(section, "pgMar").setAttributeNS(WORD, "w:" + key, str(value))
    return title


def spec_front_matter(doc, title, *, manual=False):
    """Insert a cover and linked page references without guessing Writer pagination."""
    body = doc.getElementsByTagNameNS(WORD, "body")[0]
    start = body.firstChild
    section = doc.getElementsByTagNameNS(WORD, "sectPr")[-1]
    names = [int(mark.getAttributeNS(WORD, "id")) for mark in doc.getElementsByTagNameNS(WORD, "bookmarkStart")]
    index = max(names, default=0)
    labels = title.split("　", 1)
    english = "RTL  IMPLEMENTATION  MANUAL" if manual else "RTL  DESIGN  SPECIFICATION"
    chinese = "RTL 实现手册" if manual else "RTL 设计规格书"
    cover = [(english, 24), (chinese, 36),
             (labels[0], 60), (labels[1] if len(labels) > 1 else english.title(), 40),
             ("生成日期　" + date.today().isoformat(), 22), ("目　录", 44)]
    entries = []
    for i, (label, size) in enumerate(cover):
        page = '<w:pageBreakBefore/>' if i == 5 else ''
        before = (0, 360, 3560, 240, 4400, 0)[i]
        entries.append(f'<w:p><w:pPr>{page}<w:spacing w:before="{before}" w:after="160"/>'
                       f'<w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Times New Roman" '
                       f'w:eastAsia="Microsoft YaHei"/><w:sz w:val="{size}"/></w:rPr>'
                       f'<w:t>{escape(label)}</w:t></w:r></w:p>')
    for p in body.getElementsByTagNameNS(WORD, "p"):
        styles = p.getElementsByTagNameNS(WORD, "pStyle")
        style = styles[0].getAttributeNS(WORD, "val") if styles else ""
        if style not in ("Heading2", "Heading3"):
            continue
        label = "".join(t.firstChild.data for t in p.getElementsByTagNameNS(WORD, "t") if t.firstChild)
        index += 1
        anchor = f"SpecHeading{index}"
        mark = doc.createElementNS(WORD, "w:bookmarkStart")
        mark.setAttributeNS(WORD, "w:id", str(index))
        mark.setAttributeNS(WORD, "w:name", anchor)
        p.insertBefore(mark, child(p, "pPr").nextSibling)
        end = doc.createElementNS(WORD, "w:bookmarkEnd")
        end.setAttributeNS(WORD, "w:id", str(index))
        p.appendChild(end)
        indent = 0 if style == "Heading2" else 360
        entries.append(f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:pos="10206" w:leader="dot"/></w:tabs>'
                       f'<w:ind w:left="{indent}"/></w:pPr><w:hyperlink w:anchor="{anchor}">'
                       f'<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="Microsoft YaHei"/>'
                       f'<w:color w:val="000000"/></w:rPr><w:t>{escape(label)}</w:t></w:r></w:hyperlink>'
                       f'<w:r><w:tab/></w:r><w:fldSimple w:instr="PAGEREF {anchor}"/></w:p>')
    fragment = parseString(f'<root xmlns:w="{WORD}">{"".join(entries)}</root>')
    for item in fragment.documentElement.childNodes:
        body.insertBefore(doc.importNode(item, True), start)
    boundary = doc.createElementNS(WORD, "w:p")
    layout = child(child(boundary, "pPr"), "sectPr")
    for key in ("pgSz", "pgMar"):
        layout.appendChild(child(section, key).cloneNode(True))
    body.insertBefore(boundary, start)
    child(section, "pgNumType").setAttributeNS(WORD, "w:start", "1")


def spec_page_parts(doc, original, title, label):
    """Link the running title and page field to Pandoc's single section."""
    section = doc.getElementsByTagNameNS(WORD, "sectPr")[0]
    doc.documentElement.setAttribute("xmlns:r", REL)
    rels = "word/_rels/document.xml.rels"
    types = "[Content_Types].xml"
    parts = {key: parseString(original.read(key)) for key in (rels, types)}
    result = {}
    run_props = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
                 'w:eastAsia="Microsoft YaHei"/><w:color w:val="000000"/><w:sz w:val="18"/></w:rPr>')
    for kind, tag, align, content in (
        ("header", "hdr", "left", f"<w:r>{run_props}<w:t>{escape(title)}</w:t><w:tab/><w:t>{label}</w:t></w:r>"),
        ("footer", "ftr", "right", f'<w:fldSimple w:instr="PAGE"><w:r>{run_props}<w:t>1</w:t></w:r></w:fldSimple>'
         f'<w:r>{run_props}<w:t> / </w:t></w:r><w:fldSimple w:instr="SECTIONPAGES"/>'),
    ):
        if section.getElementsByTagNameNS(WORD, kind + "Reference"):
            continue
        name = f"spec-{kind}.xml"
        link = "rIdSpec" + kind
        ref = child(section, kind + "Reference", first=True)
        ref.setAttributeNS(WORD, "w:type", "default")
        ref.setAttributeNS(REL, "r:id", link)
        for key, node, attrs in (
            (rels, "Relationship", {"Id": link, "Type": REL + "/" + kind, "Target": name}),
            (types, "Override", {"PartName": "/word/" + name,
                                 "ContentType": f"application/vnd.openxmlformats-officedocument.wordprocessingml.{kind}+xml"}),
        ):
            root = parts[key].documentElement
            item = parts[key].createElementNS(root.namespaceURI, node)
            for attr, value in attrs.items():
                item.setAttribute(attr, value)
            root.appendChild(item)
        rule = '<w:pBdr><w:bottom w:val="single" w:sz="4"/></w:pBdr>' if kind == "header" else ""
        if kind == "header":
            rule += '<w:tabs><w:tab w:val="right" w:pos="10206"/></w:tabs>'
        result["word/" + name] = (
            f'<w:{tag} xmlns:w="{WORD}"><w:p><w:pPr>{rule}<w:jc w:val="{align}"/></w:pPr>'
            f'{content}</w:p></w:{tag}>').encode()
    result.update({key: value.toxml(encoding="utf-8") for key, value in parts.items()})
    return result


def prepare(source, destination, *, spec=False, manual=False, individual=False):
    with ZipFile(source) as original, ZipFile(destination, "w") as output:
        doc = parseString(original.read("word/document.xml"))
        updates = {}
        styled = spec or manual or individual
        if styled:
            title = spec_layout(doc, manual=manual)
            label = "RTL 设计规格" if spec else "RTL 实现手册" if manual else "源码说明"
            updates = spec_page_parts(doc, original, title, label)
            if not individual:
                spec_front_matter(doc, title, manual=manual)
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
                for key, value in (("val", "single"), ("sz", "4" if styled else "6"), ("color", "444444" if styled else "B6C2CB")):
                    edge.setAttributeNS(WORD, "w:" + key, value)
        updates["word/document.xml"] = doc.toxml(encoding="utf-8")
        for entry in original.infolist():
            if entry.filename not in updates:
                output.writestr(entry, original.read(entry))
        for name, data in updates.items():
            output.writestr(name, data)


if __name__ == "__main__":
    if sys.argv[1] == "--check-media":
        check_media(json.loads(Path(sys.argv[2]).read_bytes()), Path(sys.argv[3]).resolve())
    else:
        prepare(Path(sys.argv[1]), Path(sys.argv[2]), spec="--spec" in sys.argv[3:],
                manual="--manual" in sys.argv[3:], individual="--source" in sys.argv[3:])
