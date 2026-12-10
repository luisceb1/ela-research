"""Local-only single-pair or single-panel triage; no acquisition or redistribution."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
from triage import summarize

MAX_BYTES=4*1024*1024

def read_panel(path):
    if not path.is_file() or path.stat().st_size>MAX_BYTES:
        raise ValueError("Expected a local regular file within 4 MiB")
    with path.open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    if not raw or len(raw)>MAX_BYTES:
        raise ValueError("Empty file or size cap exceeded")
    return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel_a",type=Path)
    parser.add_argument("panel_b",type=Path,nargs="?")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists; preserve previous evidence")
    from scanner import decode
    from scanner_v04 import compare as whole
    from scanner_v05_partial import compare as partial
    from scanner_v06_copymove import compare as internal
    import cv2, numpy, PIL
    inputs=[read_panel(p) for p in (args.panel_a,args.panel_b) if p is not None]
    receipts=[]
    for i,raw in enumerate(inputs):
        a=decode(raw)
        receipts.append({"input":i+1,"sha256":hashlib.sha256(raw).hexdigest(),
                         "bytes":len(raw),"decoded_luminance_shape":list(a.shape)})
    if len(inputs)==2:
        report=summarize({"whole_panel":whole(*inputs),"partial_overlap":partial(*inputs)})
    else:
        report=summarize({"within_panel":internal(inputs[0])})
    report.update(inputs=receipts,versions={"python":platform.python_version(),
        "numpy":numpy.__version__,"pillow":PIL.__version__,"opencv":cv2.__version__},
        scope="local exploratory triage; no publication-level validation")
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")
    print(json.dumps({"priority":report["priority"],"human_review_required":report["human_review_required"]}))
    return 0

if __name__=="__main__":
    sys.exit(main())
