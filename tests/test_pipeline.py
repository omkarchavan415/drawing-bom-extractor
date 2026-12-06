import unittest
import pymupdf
from bom.pipeline import extract_pdf


class DrawingTest(unittest.TestCase):
    def test_pdf_to_rows(self):
        with pymupdf.open() as pdf:
            pdf.new_page()
            page = pdf.new_page()
            for y, cells in [(50, ["ITEM","QTY","DESCRIPTION","MATERIAL"]),
                             (68, ["K3","2,5","Hex bolt","Steel"])]:
                for x,text in zip([45,95,150,320], cells):
                    page.insert_text((x,y),text,fontsize=10)
            result = extract_pdf(pdf.tobytes(), "demo.pdf")
        self.assertEqual(result["pages"][0], {"page":1,"boms":[]})
        row, = result["pages"][1]["boms"][0]["rows"]
        self.assertEqual(row,dict(item="K3",quantity=2.5,description="Hex bolt",
                                  material="Steel",part_number=None,extra={}))
