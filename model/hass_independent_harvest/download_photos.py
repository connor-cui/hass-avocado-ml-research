"""Download the Xavier et al. 2024 photo mirror (Hugging Face, c2p-cmd/hass_avocado) to D:, unmodified."""
import json
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "data" / "external" / "hass_xavier_2024" / "images"
API = "https://huggingface.co/api/datasets/c2p-cmd/hass_avocado/tree/main/Avocado%20Ripening%20Dataset"
RES = "https://huggingface.co/datasets/c2p-cmd/hass_avocado/resolve/main/"
UA = {"User-Agent": "research-download/1.0"}


def listing():
    files, url = [], API
    while url:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            files += [x for x in json.load(r) if x["type"] == "file" and x["path"].lower().endswith(".jpg")]
            link = r.headers.get("Link", "")
        url = link.split(";")[0].strip("<> ") if 'rel="next"' in link else None
    return files


def fetch(item):
    name = Path(item["path"]).name
    out = DEST / name
    if out.exists() and out.stat().st_size == item["size"]:
        return "skip"
    req = urllib.request.Request(RES + urllib.parse.quote(item["path"]), headers=UA)
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) == item["size"]:
                out.write_bytes(data)
                return "ok"
        except Exception:
            pass
    return "fail"


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    files = listing()
    (DEST.parent / "image_listing.json").write_text(json.dumps(files), encoding="utf-8")
    print("files listed:", len(files), "bytes:", sum(f["size"] for f in files), flush=True)
    with ThreadPoolExecutor(1) as ex:
        res = list(ex.map(fetch, files))
    print({k: res.count(k) for k in set(res)})


if __name__ == "__main__":
    main()
