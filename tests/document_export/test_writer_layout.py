"""Check the layout applied before Writer imports an embedded Pandoc document."""
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from verilog_generator.manuals.writer_layout import DRAWING, REL, WORD, check_media, prepare


class WriterLayout(unittest.TestCase):
    def test_spec_only_typography_and_page_parts(self):
        xml = f'''<w:document xmlns:w="{WORD}" xmlns:r="{REL}" xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><w:body>
        <w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t>运算</w:t></w:r></w:p>
        <w:p><w:r><w:t>输入 data</w:t></w:r></w:p>
        <w:p><w:pPr><w:pStyle w:val="SourceCode"/></w:pPr><w:r><w:t>p ← a × b</w:t></w:r></w:p>
        <w:p><m:oMathPara><m:oMath><m:r><m:t>y</m:t></m:r></m:oMath></m:oMathPara></w:p>
        <w:p><w:r><w:t>表 1　模块信号接口</w:t></w:r></w:p>
        <w:tbl>
          <w:tr><w:tc><w:p><w:r><w:t>信号名称</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc><w:tc><w:p/></w:tc><w:tc><w:p/></w:tc></w:tr>
          <w:tr><w:tc><w:p><w:r><w:t>i_clk</w:t></w:r></w:p></w:tc><w:tc><w:p/></w:tc><w:tc><w:p/></w:tc><w:tc><w:p/></w:tc></w:tr>
        </w:tbl><w:sectPr/></w:body></w:document>'''
        with tempfile.TemporaryDirectory() as tmp:
            source, dest = (Path(tmp, name) for name in ("input.docx", "output.docx"))
            with ZipFile(source, "w") as z:
                z.writestr("word/document.xml", xml)
                z.writestr("word/_rels/document.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
                z.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
            prepare(source, dest, spec=True)
            w = "{" + WORD + "}"
            with ZipFile(dest) as z:
                doc = ElementTree.fromstring(z.read("word/document.xml"))
                self.assertIn("目　录", "".join(doc.itertext()))
                link = doc.find(f".//{w}hyperlink")
                self.assertEqual("".join(link.itertext()), "1　运算")
                anchor = doc.find(f".//{w}bookmarkStart").get(w+"name")
                self.assertEqual(link.get(w+"anchor"), anchor)
                self.assertEqual(doc.find(f".//{w}fldSimple").get(w+"instr"), "PAGEREF " + anchor)
                self.assertEqual(doc.find(f".//{w}pgNumType").get(w+"start"), "1")
                paragraphs = doc.find(w+"body").findall(w+"p")[-5:]
                fonts = [p.find(f".//{w}rFonts") for p in paragraphs]
                self.assertEqual(fonts[1].get(w+"ascii"), "Times New Roman")
                self.assertEqual(fonts[1].get(w+"eastAsia"), "Microsoft YaHei")
                self.assertEqual(fonts[2].get(w+"ascii"), "Consolas")
                self.assertEqual(doc.find(f".//{w}color").get(w+"val"), "000000")
                self.assertIsNotNone(doc.find(f".//{w}tblHeader"))
                cells = doc.findall(f".//{w}tr")[1].findall(w+"tc")
                self.assertEqual([cell.find(f".//{w}jc").get(w+"val") for cell in cells],
                                 ["center"] * 4)
                self.assertEqual(cells[-1].find(f"{w}tcPr/{w}tcW").get(w+"w"), "6123")
                self.assertIn("y(1)", "".join(paragraphs[3].itertext()))
                self.assertEqual(paragraphs[4].find(f".//{w}jc").get(w+"val"), "center")
                self.assertIsNotNone(paragraphs[4].find(f".//{w}keepNext"))
                for cell in cells:
                    self.assertEqual(cell.find(f"{w}tcPr/{w}vAlign").get(w+"val"), "center")
                self.assertEqual(doc.find(f".//{w}pgSz").get(w+"w"), "11906")
                links = ElementTree.fromstring(z.read("word/_rels/document.xml.rels"))
                for rel in links:
                    target = ElementTree.fromstring(z.read("word/" + rel.get("Target")))
                    if target.tag == w+"ftr":
                        self.assertEqual([f.get(w+"instr") for f in target.findall(f".//{w}fldSimple")],
                                         ["PAGE", "SECTIONPAGES"])
                self.assertEqual(len(links), 2)
            for mode in ("manual", "individual"):
                prepare(source, dest, **{mode: True})
                with ZipFile(dest) as z:
                    doc = ElementTree.fromstring(z.read("word/document.xml"))
                    self.assertEqual("目　录" in "".join(doc.itertext()), mode == "manual")
                    self.assertEqual(len(doc.findall(f".//{w}sectPr")), 2 if mode == "manual" else 1)
                    self.assertIn(b"Microsoft YaHei", z.read("word/document.xml"))
                    label = "RTL 实现手册" if mode == "manual" else "源码说明"
                    self.assertIn(label, z.read("word/spec-header.xml").decode())
            prepare(source, dest)
            with ZipFile(dest) as z:
                self.assertNotIn("word/spec-footer.xml", z.namelist())
                self.assertNotIn(b"Microsoft YaHei", z.read("word/document.xml"))

    def test_center_picture_and_set_all_six_table_edges(self):
        xml = f'''<w:document xmlns:w="{WORD}" xmlns:a="{DRAWING}" xmlns:r="{REL}">
        <w:body><w:p><w:pPr><w:jc w:val="left"/></w:pPr><w:r><w:drawing><a:blip r:embed="img"/></w:drawing></w:r></w:p>
        <w:tbl><w:tblPr/><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl></w:body></w:document>'''
        with tempfile.TemporaryDirectory() as tmp:
            source, dest = (Path(tmp, name) for name in ("input.docx", "output.docx"))
            with ZipFile(source, "w") as z:
                z.writestr("word/document.xml", xml)
                z.writestr("word/media/chart.svg", b"<svg/>")
            prepare(source, dest)
            with ZipFile(dest) as z:
                doc = ElementTree.fromstring(z.read("word/document.xml"))
                self.assertEqual(z.read("word/media/chart.svg"), b"<svg/>")
            w = "{" + WORD + "}"
            self.assertEqual(doc.find(f".//{w}pPr/{w}jc").get(w+"val"), "center")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                self.assertEqual(doc.find(f".//{w}tblBorders/{w}{edge}").get(w+"val"), "single")

    def test_pandoc_media_must_exist_in_the_delivery(self):
        def image(ref):
            return {"blocks": [{"t": "Image", "c": [[], [], [ref, ""]]}]}

        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root = Path(tmp).resolve()
            chart = root / "sample chart.svg"
            chart.write_text("<svg/>")
            check_media(image(chart.relative_to(Path.cwd()).as_posix().replace(" ", "%20")), root)
            for ref in ("missing.svg", "https://example.com/chart.svg", "../chart.svg"):
                with self.assertRaises(ValueError):
                    check_media(image(ref), root)
