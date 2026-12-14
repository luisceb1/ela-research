import json
import re
import subprocess


def fetch(canonical, out):
    def get(url, name):
        p = out / name
        subprocess.run(
            ["curl", "-fsSL", "--retry", "2", "--max-time", "20", url, "-o", p],
            check=True,
        )
        return p.read_text() if not name.endswith("gz") else ""

    k = canonical.split()[0]
    if not re.fullmatch("SRR[0-9]{8}", k):
        raise ValueError("Invalid pilot run")
    root = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    uid = json.loads(
        get(root + "esearch.fcgi?db=sra&retmode=json&term=" + k, "lookup")
    )["esearchresult"]["idlist"][0]
    xml = get(root + "efetch.fcgi?db=sra&retmode=xml&id=" + uid, "study.xml")
    project = re.search(r"PRJNA\d+", xml)[0]
    ids = json.loads(
        get(
            root + "esearch.fcgi?db=sra&retmode=json&retmax=500&term=" + project,
            "project",
        )
    )["esearchresult"]["idlist"]
    import time

    for i in range(0, len(ids), 40):
        time.sleep(1)
        get(
            root + "efetch.fcgi?db=sra&retmode=xml&id=" + ",".join(ids[i : i + 40]),
            f"set{i}.xml",
        )
