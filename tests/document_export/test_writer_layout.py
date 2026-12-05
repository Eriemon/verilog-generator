"""Check the layout applied before Writer imports an embedded Pandoc document."""
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from verilog_generator.manuals.writer_layout import DRAWING, REL, WORD, check_media, prepare


class WriterLayout(unittest.TestCase):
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
