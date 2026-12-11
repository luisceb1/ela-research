"""Generated PDF controls only: no publication data."""
import io
from pathlib import Path
import tempfile
import unittest
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from extract_pdf import extract

def picture(color):
    im=Image.new("RGB",(80,64),color)
    for x in range(25):
        for y in range(20):
            im.putpixel((x,y),(x*10,y*12,60))
    return ImageReader(im)

def fixture(path):
    c=canvas.Canvas(str(path),pagesize=(400,500),invariant=1)
    a,b=picture("white"),picture("black")
    c.drawImage(a,20,30,80,64)
    c.drawImage(a,160,40,120,96)
    c.drawImage(b,50,180,80,64)
    c.showPage()
    c.beginForm("panel",0,0,100,100)
    c.drawImage(a,5,7,40,32)
    c.endForm()
    c.saveState();c.translate(110,150);c.scale(2,2);c.doForm("panel");c.restoreState()
    c.showPage()
    c.drawString(20,40,"No raster image")
    c.showPage();c.save()

class ExtractTests(unittest.TestCase):
    def test_occurrences_and_geometry(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";fixture(p)
            out=Path(d)/"out";r=extract(p,out)
            self.assertEqual(r["status"],"completed",r.get("error"))
            self.assertEqual([x["image_occurrences"] for x in r["pages"]],[3,1,0])
            self.assertEqual(len(r["resources"]),2)
            self.assertEqual([x["bbox"] for x in r["occurrences"]],[[20,30,100,94],[160,40,280,136],[50,180,130,244],[120,164,200,228]])
            self.assertEqual(r["occurrences"][3]["form_depth"],1)
            self.assertEqual(sorted(len(v["occurrence_ids"]) for v in r["resources"].values()),[1,3])
            self.assertTrue(all((out/v["file"]).exists() for v in r["resources"].values()))
            self.assertFalse(r["coverage_limited"])

    def test_selected_page_scope(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";fixture(p)
            r=extract(p,Path(d)/"selected",[2])
            self.assertEqual(r["status"],"completed",r.get("error"))
            self.assertEqual(r["selected_pages"],[2])
            self.assertEqual(r["excluded_pages"],[1,3])
            self.assertFalse(r["page_scope_complete"])
            self.assertTrue(r["coverage_limited"])
            self.assertEqual(len(r["occurrences"]),1)
            self.assertEqual(r["occurrences"][0]["page"],2)
            self.assertEqual(r["occurrences"][0]["bbox"],[120,164,200,228])

    def test_invalid_page_scope(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";fixture(p)
            for i,pages in enumerate(([0],[4],[2,2],[])):
                r=extract(p,Path(d)/f"bad{i}",pages)
                self.assertEqual(r["status"],"incomplete")
                self.assertTrue(r["coverage_limited"])
                self.assertIn("Invalid selected page roster",r["error"]["message"])

    def test_output_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";fixture(p)
            with self.assertRaisesRegex(ValueError,"new directory"):
                extract(p,Path(d))

    def test_invalid_input_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";p.write_bytes(b"not pdf")
            with self.assertRaisesRegex(ValueError,"signature"):
                extract(p,Path(d)/"out")

    def test_page_cap(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.pdf";c=canvas.Canvas(str(p))
            for _ in range(31):c.showPage()
            c.save();r=extract(p,Path(d)/"out")
            self.assertEqual(r["status"],"incomplete")
            self.assertTrue(r["coverage_limited"])
            self.assertIn("Page cap",r["error"]["message"])

if __name__=="__main__":
    unittest.main()
