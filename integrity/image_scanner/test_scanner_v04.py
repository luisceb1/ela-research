"""Software fixtures only; not a population or real-image benchmark."""
import unittest
from unittest.mock import patch
import io
import numpy as np
from PIL import Image
from scanner_v04 import compare, exact_geometry

def png(a):
    f=io.BytesIO()
    Image.fromarray(a.astype(np.uint8)).save(f,format="PNG")
    return f.getvalue()

def smooth():
    y,x=np.mgrid[:160,:192]
    return np.uint8(20+160*np.exp(-((x-70)**2+(y-55)**2)/1500)+40*np.exp(-((x-140)**2+(y-110)**2)/900))

class ExactGeometryTests(unittest.TestCase):
    def test_smooth_orientation(self):
        a=smooth()
        r=compare(png(a),png(np.rot90(a)))
        self.assertEqual(r["status"],"candidate")
        self.assertEqual(r["method"],"exact_luminance_geometry")
        self.assertEqual(r["v02_status"],"abstain")

    def test_smooth_crop(self):
        a=smooth()
        r=compare(png(a),png(np.fliplr(a[20:140,30:150])))
        self.assertEqual(r["status"],"candidate")
        self.assertEqual(r["method"],"exact_luminance_crop")

    def test_near_blank_not_rescued(self):
        a=np.full((160,192),100,dtype=np.uint8)
        b=np.full((160,192),101,dtype=np.uint8)
        self.assertIsNone(exact_geometry(a.astype(np.float32),b.astype(np.float32)))
        self.assertEqual(compare(png(a),png(b))["status"],"abstain")

    def test_changed_pixel_not_exact(self):
        a=smooth().astype(np.float32);b=a.copy();b[30,40]+=1
        self.assertIsNone(exact_geometry(a,b))

    def test_exact_bytes_preserved(self):
        raw=png(smooth())
        self.assertEqual(compare(raw,raw)["method"],"exact_bytes")

    def test_structural_review_not_candidate(self):
        a=smooth();b=a.copy();b[30,40]+=1
        with patch("scanner_v04.v01",return_value={"status":"candidate","method":"global"}), patch("scanner_v04.verify",return_value={"status":"abstain","method":"residual_low_information"}):
            self.assertEqual(compare(png(a),png(b))["status"],"structural_review")

    def test_residual_rejection_not_overridden(self):
        a=png(smooth())
        with patch("scanner_v04.v01",return_value={"status":"candidate","method":"global"}), patch("scanner_v04.verify",return_value={"status":"no_candidate","method":"residual_rejected"}):
            self.assertEqual(compare(a,a)["status"],"no_candidate")

if __name__=="__main__":
    unittest.main()
