"""Bounded local raster occurrence inventory; not figure segmentation or clearance."""
import argparse
from contextlib import closing
import hashlib
import io
import json
import math
from importlib.metadata import version
from pathlib import Path
import pypdfium2 as pdfium
import pypdfium2.raw as raw
from PIL import Image

MAX_PDF = 16 * 1024 * 1024
MAX_PAGES = 30
MAX_OBJECTS = 3000
MAX_IMAGES = 100
MAX_PIXELS = 4_000_000
TOTAL_PIXELS = 24_000_000
MAX_EXPORT_BYTES = 48 * 1024 * 1024
MAX_DEPTH = 6

def sha(data):
    return hashlib.sha256(data).hexdigest()

def extract(source, output, selected_pages=None):
    source, output = Path(source), Path(output)
    if not source.is_file() or source.stat().st_size > MAX_PDF:
        raise ValueError("PDF size cap or invalid input")
    if output.exists():
        raise ValueError("Output must be a new directory")
    with source.open("rb") as f:
        data = f.read(MAX_PDF + 1)
    if len(data) > MAX_PDF or not data.startswith(b"%PDF-"):
        raise ValueError("PDF signature or size cap")
    output.mkdir()
    report = {"status":"incomplete", "pdf_sha256":sha(data), "pdf_bytes":len(data),
              "versions":{"pypdfium2":version("pypdfium2"), "Pillow":version("Pillow")},
              "coordinate_system":"unrotated PDF user space, left/bottom/right/top; unclipped",
              "resource_identity":"decoded RGB pixels and dimensions, not PDF object identity",
              "occurrences":[], "resources":{}, "pages":[], "limitations":[
                  "Raster objects only; not figure or panel segmentation.",
                  "Native decoded bitmap, not source compressed bytes or rendered page; masks/clipping may differ.",
                  "No inference of independent capture, legitimate reuse, or manipulation.",
                  "Vector graphics, annotations and content below form depth cap are not extracted."]}
    objects = pixels = exported = 0
    try:
        with pdfium.PdfDocument(data) as doc:
            if len(doc) > MAX_PAGES:
                raise ValueError("Page cap")
            report["page_count"] = len(doc)
            pages = list(range(1, len(doc)+1)) if selected_pages is None else list(selected_pages)
            if (not pages or any(type(p) is not int or p<1 or p>len(doc) for p in pages)
                    or len(set(pages))!=len(pages)):
                raise ValueError("Invalid selected page roster")
            pages.sort()
            report["selected_pages"]=pages
            report["excluded_pages"]=[p for p in range(1,len(doc)+1) if p not in pages]
            report["page_scope_complete"]=not report["excluded_pages"]
            for i in (p-1 for p in pages):
                with closing(doc[i]) as page:
                    page_record = {"page":i+1, "bbox":list(page.get_bbox()),
                                   "rotation":page.get_rotation(), "image_occurrences":0,
                                   "depth_limited_forms":0}
                    report["pages"].append(page_record)
                    for obj in page.get_objects(max_depth=MAX_DEPTH):
                        objects += 1
                        if objects > MAX_OBJECTS:
                            raise ValueError("Object cap")
                        if obj.type == raw.FPDF_PAGEOBJ_FORM and obj.level == MAX_DEPTH-1:
                            page_record["depth_limited_forms"] += 1
                        if obj.type != raw.FPDF_PAGEOBJ_IMAGE:
                            continue
                        if len(report["occurrences"]) >= MAX_IMAGES:
                            raise ValueError("Image occurrence cap")
                        w,h = obj.get_px_size()
                        m = obj.get_matrix()
                        parent = obj.container
                        while parent is not None:
                            m = m.multiply(parent.get_matrix())
                            parent = parent.container
                        matrix = list(m.get())
                        bounds = list(m.on_rect(0,0,1,1))
                        if not all(math.isfinite(x) for x in matrix+bounds):
                            raise ValueError("Nonfinite image geometry")
                        row = {"id":len(report["occurrences"])+1,"page":i+1,
                               "form_depth":obj.level,"native_size":[w,h],"matrix":matrix,
                               "bbox":bounds,"status":"skipped","reason":None}
                        report["occurrences"].append(row)
                        page_record["image_occurrences"] += 1
                        if w<1 or h<1 or w*h>MAX_PIXELS or pixels+w*h>TOTAL_PIXELS:
                            row["reason"]="pixel_cap"
                            continue
                        pixels += w*h
                        with closing(obj.get_bitmap(render=False)) as bitmap:
                            im = bitmap.to_pil().convert("RGB")
                            if im.size != (w,h):
                                raise ValueError("Native bitmap dimensions differ")
                            rgb = im.tobytes()
                            key = sha(f"RGB:{w}:{h}:".encode()+rgb)
                            if key not in report["resources"]:
                                b = io.BytesIO()
                                im.save(b,format="PNG")
                                png = b.getvalue()
                                if exported+len(png)>MAX_EXPORT_BYTES:
                                    row["reason"]="export_cap"
                                    continue
                                name = key+".png"
                                (output/name).write_bytes(png)
                                exported += len(png)
                                report["resources"][key] = {"file":name,"png_sha256":sha(png),
                                    "native_size":[w,h],"bytes":len(png),"occurrence_ids":[],
                                    "scanner_size_eligible":all(64<=n<=1024 for n in (w,h)),
                                    "scanner_bytes_eligible":len(png)<=4*1024*1024}
                        report["resources"][key]["occurrence_ids"].append(row["id"])
                        row.update(status="extracted",reason=None,resource=key)
        report["status"]="completed"
    except Exception as exc:
        report["error"]={"type":type(exc).__name__,"message":str(exc)}
    report["objects_visited"]=objects
    report["coverage_limited"]=report["status"]!="completed" or not report.get("page_scope_complete",False) or any(x["status"]!="extracted" for x in report["occurrences"]) or any(p["depth_limited_forms"] for p in report["pages"])
    (output/"manifest.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--pages",type=int,nargs="+",help="Explicit one-based page roster")
    args=parser.parse_args()
    r=extract(args.pdf,args.output,args.pages)
    print(json.dumps({"status":r["status"],"occurrences":len(r["occurrences"]),"resources":len(r["resources"]),"coverage_limited":r["coverage_limited"]}))
    return 0 if r["status"]=="completed" else 1

if __name__=="__main__":
    raise SystemExit(main())
