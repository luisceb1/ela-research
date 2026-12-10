"""Synthetic geometric controls; no real figure or biological validation."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import numpy as np
from PIL import Image
from segment_panels import proposals,segment
from extract_pdf import extract
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def grid():
    a=np.full((212,212,3),255,np.uint8)
    for y in (0,116):
        for x in (0,116):
            a[y:y+96,x:x+96]=[30+x//4,50+y//4,90]
    return a

class SegmentationTests(unittest.TestCase):
    def test_grid(self):
        r=proposals(grid())
        self.assertEqual(r["boxes"],[[0,0,96,96],[116,0,212,96],[0,116,96,212],[116,116,212,212]])
        self.assertEqual(len(r["cuts"]),3)
        self.assertTrue(r["manual_review_required"])
        self.assertFalse(r["semantic_panel_identity_verified"])

    def test_two_columns(self):
        a=grid()[:96]
        self.assertEqual(proposals(a)["boxes"],[[0,0,96,96],[116,0,212,96]])

    def test_single_textured_panel(self):
        a=np.random.default_rng(20261210).integers(0,220,(200,220,3),dtype=np.uint8)
        self.assertEqual(proposals(a)["status"],"unsplit")

    def test_dark_blot_bands_not_split(self):
        a=np.full((200,240,3),180,np.uint8)
        a[25:40,20:220]=30
        a[100:115,20:220]=40
        self.assertEqual(proposals(a)["status"],"unsplit")

    def test_narrow_gutter(self):
        a=np.zeros((100,200,3),np.uint8)
        a[:,96:104]=255
        self.assertEqual(proposals(a)["status"],"unsplit")

    def test_blank(self):
        r=proposals(np.full((200,200,3),255,np.uint8))
        self.assertEqual(r["status"],"unsplit")
        self.assertEqual(r["unresolved"][0]["reason"],"low_foreground")

    def test_label_like_margin(self):
        a=np.full((100,240,3),255,np.uint8)
        a[0:100,100:240]=30
        a[1:4,1:4]=0
        self.assertEqual(proposals(a)["status"],"unsplit")

    def test_exact_pixel_export_and_hash_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"figure.png";Image.fromarray(grid()).save(p)
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                segment(p,Path(d)/"bad","0"*64)
            out=Path(d)/"out";r=segment(p,out,h)
            self.assertEqual(len(r["panels"]),4)
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),h)
            for row in r["panels"]:
                x,y,xx,yy=row["box"]
                with Image.open(out/row["file"]) as im:
                    np.testing.assert_array_equal(np.array(im),grid()[y:yy,x:xx])
                self.assertEqual(hashlib.sha256((out/row["file"]).read_bytes()).hexdigest(),row["sha256"])
            with self.assertRaises(ValueError):
                segment(p,out,h)

    def test_pdf_to_proposals(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);pdf=root/"input.pdf"
            c=canvas.Canvas(str(pdf),pagesize=(400,400),invariant=1)
            im=ImageReader(Image.fromarray(grid()))
            c.drawImage(im,10,20,212,212);c.showPage();c.save()
            intake=root/"intake";r=extract(pdf,intake)
            self.assertEqual(r["status"],"completed",r.get("error"))
            self.assertEqual(len(r["resources"]),1)
            resource=next(iter(r["resources"].values()))
            s=segment(intake/resource["file"],root/"panels",resource["png_sha256"])
            self.assertEqual(len(s["panels"]),4)
            self.assertEqual(s["boxes"],[[0,0,96,96],[116,0,212,96],[0,116,96,212],[116,116,212,212]])

if __name__=="__main__":
    unittest.main()
