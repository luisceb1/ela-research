"""Software-only coordinate and diagnostic controls."""
import io
import unittest
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import pypdfium2 as pdfium
from contextlib import closing
from raster_render_check import assess

class RenderCheckTests(unittest.TestCase):
    def test_rendered_placement_and_wrong_resource(self):
        y,x=np.mgrid[:96,:96]
        p=np.stack([20+(x//16)*35,20+(y//16)*35,20+((x+y)//32)*30],axis=-1).astype(np.uint8)
        f=io.BytesIO()
        c=canvas.Canvas(f,pagesize=(250,250),invariant=1)
        c.drawImage(ImageReader(Image.fromarray(p)),25,30,96,96)
        c.showPage();c.save()
        with pdfium.PdfDocument(f.getvalue()) as doc:
            with closing(doc[0]) as page:
                with closing(page.render(scale=2)) as bitmap:
                    arr=np.array(bitmap.to_pil().convert("RGB"))
        correct=assess(p,arr,[0,0,250,250],[96,0,0,96,25,30])
        self.assertEqual(correct["status"],"consistent",correct)
        self.assertFalse(correct["manual_identity_verified"])
        wrong=assess(255-p,arr,[0,0,250,250],[96,0,0,96,25,30])
        self.assertEqual(wrong["status"],"inconclusive")

    def test_unsupported_geometry(self):
        p=np.zeros((96,96,3),np.uint8)
        self.assertEqual(assess(p,p,[0,0,96,96],[96,1,0,96,0,0])["status"],"unresolved")

    def test_blank_not_confirmed(self):
        p=np.full((96,96,3),128,np.uint8)
        a=np.full((192,192,3),128,np.uint8)
        self.assertEqual(assess(p,a,[0,0,96,96],[96,0,0,96,0,0])["status"],"inconclusive")

if __name__=="__main__":
    unittest.main()
