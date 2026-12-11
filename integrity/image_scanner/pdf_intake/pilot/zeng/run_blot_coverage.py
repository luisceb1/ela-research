"""One source-data PDF coverage sentinel; temporary pixel handling, no detector calls."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from urllib.request import Request,urlopen
import pypdfium2 as pdfium

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from extract_pdf import extract
from segment_panels import segment

URL="https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-025-02049-3/MediaObjects/41593_2025_2049_MOESM7_ESM.pdf"
CAP=8*1024*1024

def main():
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=False)
    report={"status":"unresolved","source":URL,"doi":"10.1038/s41593-025-02049-3",
        "figure":"Source Data Fig. 5c","attribution":"Zeng et al. (2025), Nature Neuroscience 28:2180–2189",
        "rights":"article CC BY-NC-ND 4.0; no broader separate source-data license verified; metadata only",
        "visible_reference_fields":["upper SFPQ/GAPDH","lower TDP-43/GAPDH"],
        "manual_mapping_verified":False,"detector_calls":0,"misconduct_inference":False,
        "pixel_redistribution":False}
    try:
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/coverage-pilot"}),timeout=30) as r:
            report.update(http_status=r.status,final_url=r.url)
            if not r.url.startswith("https://"):
                raise ValueError("Non-HTTPS redirect")
            data=r.read(CAP+1)
        report.update(pdf_bytes=len(data),pdf_sha256=hashlib.sha256(data).hexdigest())
        if len(data)>CAP or not data.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF or byte cap")
        with pdfium.PdfDocument(data) as doc:
            if len(doc)!=1:
                raise ValueError("Expected single-page source data")
            with closing(doc[0]) as p:
                with closing(p.get_textpage()) as t:
                    text=" ".join(t.get_text_range().lower().split())
            if not all(token in text for token in ("figure 5c","sfpq","tdp-43","gapdh")):
                raise ValueError("Source-data identity text gate")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            src=root/"input.pdf";src.write_bytes(data)
            intake=root/"intake"
            m=extract(src,intake,[1])
            report["intake"]=m
            if m["status"]!="completed":
                raise ValueError("Extractor did not complete")
            report["segmentation"]=[]
            for key,resource in sorted(m["resources"].items()):
                row={"resource":key,"status":"unresolved"}
                try:
                    row["manifest"]=segment(intake/resource["file"],root/("p-"+key),resource["png_sha256"])
                    row["status"]="completed"
                except ValueError as exc:
                    row.update(status="skipped",reason=str(exc))
                report["segmentation"].append(row)
            report.update(raster_occurrences=len(m["occurrences"]),resource_count=len(m["resources"]),
                mechanically_eligible_whole_resources=sum(x["scanner_size_eligible"] and x["scanner_bytes_eligible"] for x in m["resources"].values()),
                geometric_proposals=sum(len(x.get("manifest",{}).get("panels",[])) for x in report["segmentation"]),
                mechanically_eligible_proposals=sum(y["scanner_eligible"] for x in report["segmentation"] for y in x.get("manifest",{}).get("panels",[])),
                status="completed")
    except Exception as exc:
        report.update(status="unresolved",error_type=type(exc).__name__,error=str(exc))
    p=out/"report.json"
    p.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("BLOT_COVERAGE_SUMMARY "+json.dumps({k:v for k,v in report.items() if k not in ("intake","segmentation")},sort_keys=True))
    for x in report.get("intake",{}).get("occurrences",[]):
        print("BLOT_COVERAGE_OCCURRENCE "+json.dumps(x,sort_keys=True))
    for key,x in report.get("intake",{}).get("resources",{}).items():
        print("BLOT_COVERAGE_RESOURCE "+json.dumps(dict(resource=key,**x),sort_keys=True))
    for x in report.get("segmentation",[]):
        print("BLOT_COVERAGE_PROPOSAL "+json.dumps(x,sort_keys=True))
    print("BLOT_COVERAGE_SHA256 "+hashlib.sha256(p.read_bytes()).hexdigest())
    return 0 if report["status"]=="completed" else 1

if __name__=="__main__":
    raise SystemExit(main())
