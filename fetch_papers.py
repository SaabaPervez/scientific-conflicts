"""Download titles and abstracts (and optionally PDFs) for every pair in data/gold/.

Writes data/inputs/<pair_id>.json with the exact text given to the model, so every
prompting strategy sees identical input. PDFs go to data/pdfs/ for Assignment 2.

Usage:
    python3 fetch_papers.py            # abstracts only
    python3 fetch_papers.py --pdfs     # abstracts and full-text PDFs
"""
import argparse
import glob
import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
ATOM = "{http://www.w3.org/2005/Atom}"
HEADERS = {"User-Agent": "scientific-conflicts-course-assignment/1.0"}


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def fetch_arxiv(arxiv_id):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": arxiv_id})
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        root = ET.fromstring(resp.read())
    entry = root.find(ATOM + "entry")
    if entry is None or entry.find(ATOM + "summary") is None:
        raise RuntimeError("arXiv returned no entry for " + arxiv_id)
    return {
        "arxiv_id": arxiv_id,
        "title": clean(entry.find(ATOM + "title").text),
        "abstract": clean(entry.find(ATOM + "summary").text),
    }


def download_pdf(arxiv_id, out_dir):
    path = os.path.join(out_dir, arxiv_id + ".pdf")
    if os.path.exists(path):
        return path
    req = urllib.request.Request("https://arxiv.org/pdf/" + arxiv_id, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=120) as resp, open(path, "wb") as fh:
        fh.write(resp.read())
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pdfs", action="store_true", help="also download full-text PDFs to data/pdfs/")
    args = parser.parse_args()

    os.makedirs(os.path.join(ROOT, "data", "inputs"), exist_ok=True)
    pdf_dir = os.path.join(ROOT, "data", "pdfs")
    if args.pdfs:
        os.makedirs(pdf_dir, exist_ok=True)

    for gold_path in sorted(glob.glob(os.path.join(ROOT, "data", "gold", "*.json"))):
        gold = json.load(open(gold_path))
        record = {"pair_id": gold["pair_id"]}
        for side in ("paper_a", "paper_b"):
            arxiv_id = gold[side]["arxiv_id"]
            record[side] = fetch_arxiv(arxiv_id)
            time.sleep(3)  # arXiv asks API clients to wait 3 s between requests
            if args.pdfs:
                download_pdf(arxiv_id, pdf_dir)
        out_path = os.path.join(ROOT, "data", "inputs", gold["pair_id"] + ".json")
        with open(out_path, "w") as fh:
            json.dump(record, fh, indent=2, ensure_ascii=False)
        print("wrote", os.path.relpath(out_path, ROOT))


if __name__ == "__main__":
    main()
