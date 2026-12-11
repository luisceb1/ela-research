"""One bounded publisher-PDF coverage sentinel; no detector invocation."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from urllib.request import Request, urlopen
import pypdfium2 as pdfium
from contextlib import closing

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from extract_pdf import extract
from segment_panels import segment

URL="https://actaneurocomms.biomedcentral.com/counter/pdf/10.1186/s40478-025-02084-y.pdf"
CAP=16*1024*1024

def main():
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=False)
    reference=list(csv.DictReader((HERE/"manual_reference.csv").open()))
    pages={int(r["pdf_page"]) for r in reference}
    report={"status":"unresolved","source":URL,"doi":"10.1186/s40478-025-02084-y",
        "attribution":"Feneberg et al. (2025), Acta Neuropathologica Communications 13:175",
        "license":"CC BY 4.0; third-party exclusions may apply",
        "reference_figures":reference,"biological_image_eligible_reference_figures":0,
        "biological_image_coverage":None,"detector_calls":0,"misconduct_inference":False,
        "manual_mapping_verified":False}
    try:
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/coverage-pilot"}),timeout=30) as r:
            report.update(http_status=r.status,final_url=r.url)
            if not r.url.startswith("https://"):
                raise ValueError("Non-HTTPS redirect")
            data=r.read(CAP+1)
        report.update(pdf_bytes=len(data),pdf_sha256=hashlib.sha256(data).hexdigest())
        if report["pdf_sha256"]!="2c421cd95c2e1dbbbe7f1904f4767c501a71ea228493adf8de4ab1162d1d6dc4":
            raise ValueError("PDF identity changed")
        if len(data)>CAP or not data.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF or byte cap")
        with pdfium.PdfDocument(data) as doc:
            if len(doc)!=11:
                raise ValueError("Unexpected page count")
            with closing(doc[0]) as p:
                with closing(p.get_textpage()) as t:
                    text=t.get_text_range()
            norm=" ".join(text.lower().split())
            if not all(x in norm for x in ("10.1186/s40478-025-02084-y","feneberg","tdp-43","divergent protein profiles","creative commons attribution 4.0")):
                raise ValueError("Publisher PDF identity/license text gate")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            src=root/"input.pdf";src.write_bytes(data)
            intake=root/"intake"
            m=extract(src,intake,sorted(pages))
            report["intake"]=m
            if m["status"]!="completed":
                raise ValueError("Extractor did not complete")
            subset=[o for o in m["occurrences"] if o["page"] in pages]
            resources=sorted({o["resource"] for o in subset if o["status"]=="extracted"})
            expected={4:"61c503ac54249e4d6b5efeee95d1f01db72155194067d4b9e8d06569091ccab4",
                      5:"02032226a2b0c87f2bc58134c0161e6c8d3b91d19d6a0de3bea21849957b30f3",
                      6:"25354f2828e1e9c0b71b66592a1426c55067b9628b75c569fb3f41603fd0ebbe",
                      7:"8414eaa0a4b82f8c4ee2504e2354b01bc6b4856129363116dc12492bcead4beb"}
            if len(subset)!=4 or {o["page"]:o.get("resource") for o in subset}!=expected:
                raise ValueError("Selected-page raster identity mismatch")
            report["selected_scope_only"]=True
            report["reference_page_occurrences"]=subset
            report["segmentation"]=[]
            for key in resources:
                resource=m["resources"][key]
                row={"resource":key,"status":"unresolved"}
                try:
                    row["manifest"]=segment(intake/resource["file"],root/("p-"+key),resource["png_sha256"])
                    row["status"]="completed"
                except ValueError as exc:
                    row.update(status="skipped",reason=str(exc))
                report["segmentation"].append(row)
            report["page_counts"]=[dict(page=page,occurrences=sum(o["page"]==page for o in subset),
                extracted=sum(o["page"]==page and o["status"]=="extracted" for o in subset)) for page in sorted(pages)]
            report["reference_page_resource_count"]=len(resources)
            report["proposal_count"]=sum(len(r.get("manifest",{}).get("panels",[])) for r in report["segmentation"])
            report["status"]="completed"
    except Exception as exc:
        report.update(status="unresolved",error_type=type(exc).__name__,error=str(exc))
    p=out/"report.json"
    p.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("COVERAGE_SUMMARY "+json.dumps({k:v for k,v in report.items() if k not in ("intake","segmentation","reference_page_occurrences","reference_figures")},sort_keys=True))
    if "intake" in report:
        print("INTAKE_STATUS "+json.dumps({k:report["intake"].get(k) for k in ("status","error","objects_visited","coverage_limited","selected_pages","excluded_pages","page_scope_complete")},sort_keys=True))
    for row in report.get("reference_page_occurrences",[]):
        print("COVERAGE_OCCURRENCE "+json.dumps(row,sort_keys=True))
    for row in report.get("segmentation",[]):
        print("COVERAGE_PROPOSAL "+json.dumps({"resource":row["resource"],"status":row["status"],"reason":row.get("reason"),"manifest":row.get("manifest")},sort_keys=True))
    print("COVERAGE_SHA256 "+hashlib.sha256(p.read_bytes()).hexdigest())
    return 0 if report["status"]=="completed" else 1

if __name__=="__main__":
    raise SystemExit(main())
