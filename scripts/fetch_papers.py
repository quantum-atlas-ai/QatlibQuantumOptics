"""List admitted papers or reproduce their frozen arXiv PDF bytes."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import time
import csv
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CLI = "qatlas"
CLI_VERSION = "0.34.0"
ARXIV = re.compile(r"(?:[a-z.-]+/\d{7}|\d{4}\.\d{4,5})")
HEX256 = re.compile(r"[0-9a-f]{64}")


def read(name):
    return json.loads((ROOT / "workflow" / name).read_text())


def validate_roster():
    scope = read("scope.json")
    frozen = ROOT / "workflow/candidates.csv"
    if hashlib.sha256(frozen.read_bytes()).hexdigest() != scope["sha256"]:
        raise ValueError("Historical candidate checksum differs")
    with frozen.open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    candidates = {row["arxiv"]: row for row in records}
    if (len(candidates) != len(records) or len(records) != scope["candidate_count"]
            or len({r["qatlas_id"] for r in records}) != len(records)):
        raise ValueError("Duplicate or missing work in the candidate list")
    rows = read("admitted.json")["papers"]
    for row in rows:
        key = row["arxiv_id"]
        version = row["source_version"]
        item = candidates[key]
        if (not ARXIV.fullmatch(key) or not re.fullmatch(re.escape(key) + r"v[1-9]\d*", version)
                or not HEX256.fullmatch(row["source_pdf_sha256"])
                or row["source_url"] != "https://arxiv.org/pdf/" + version):
            raise ValueError(f"Invalid source lock for {key}")
        if ((item["qatlas_id"], item["field"], int(item["ordinal"]), int(item["batch"])) !=
                (row["qatlas_id"], row["field"], row["field_ordinal"], row["batch"])):
            raise ValueError(f"Work identity or ordering differs for {key}")
        if not row["locator"].strip() or not row["target"].strip():
            raise ValueError(f"Missing proof location for {key}")
    if any(len({r[k] for r in rows}) != len(rows) for k in ("paper_id", "arxiv_id")):
        raise ValueError("Duplicate admission")
    return rows


def digest(path):
    if not path.is_file():
        return ""
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest() if data.startswith(b"%PDF-") else ""


def read_fixed_pdf(request, target):
    for attempt in range(3):
        try:
            with urlopen(request, timeout=45) as response, target.open("wb") as handle:
                shutil.copyfileobj(response, handle)
            return
        except (URLError, TimeoutError, ConnectionError) as error:
            if attempt == 2 or (isinstance(error, HTTPError) and error.code not in {429, 502, 503, 504}):
                raise
            time.sleep(2 ** attempt)


def download(paper, directory):
    version = paper["source_version"]
    filename = version.replace("/", "__") + ".pdf"
    target = directory / filename
    locked = paper["source_pdf_sha256"]
    if digest(target) == locked:
        return "verified cache"
    with tempfile.TemporaryDirectory(prefix="paper-", dir=directory) as temporary:
        root = Path(temporary)
        try:
            parsed = subprocess.run([CLI, "parser", version, "-o", root], capture_output=True, text=True, timeout=45)
            parser_state = f"parser exit {parsed.returncode}"
        except subprocess.TimeoutExpired:
            parser_state = "parser timed out"
        matches = [p for p in root.rglob("*.pdf") if digest(p) == locked]
        if len(matches) == 1:
            matches[0].replace(target)
            return "qatlas parser"
        fallback = root / "fixed-source.pdf"
        request = Request(paper["source_url"], headers={"User-Agent": "Qatlib domain source verification"})
        try:
            read_fixed_pdf(request, fallback)
        except OSError as error:
            raise ValueError(f"{version}: {parser_state}; fixed PDF request failed: {error}") from error
        actual = digest(fallback)
        if actual != locked:
            raise ValueError(f"{version}: expected SHA-256 {locked}, received {actual or 'invalid PDF'}")
        fallback.replace(target)
        return "fixed arXiv URL"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--download", type=Path, metavar="DIRECTORY")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--batch", type=int)
    selection.add_argument("--latest", action="store_true", help="select the latest frozen batch")
    args = parser.parse_args()
    try:
        rows = validate_roster()
        if args.check:
            print(f"Source locks verified: {len(rows)}")
            return
        batch = max(r["batch"] for r in rows) if args.latest and rows else args.batch
        if batch is not None:
            rows = [row for row in rows if row["batch"] == batch]
        if not rows:
            parser.error("no admitted paper for this selection")
        if args.list:
            for r in rows:
                print(r["paper_id"], r["source_version"], r["source_pdf_sha256"], r["title"], sep="\t")
            return
        if subprocess.check_output([CLI, "--version"], text=True).strip() != f"{CLI} {CLI_VERSION}":
            parser.error(f"install qatlas-cli=={CLI_VERSION}")
        args.download.mkdir(parents=True, exist_ok=True)
        failures = []
        for row in rows:
            try:
                method = download(row, args.download)
                print(f'{row["source_version"]}\t{row["source_pdf_sha256"]}\t{method}', flush=True)
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                failures.append(str(error))
        if failures:
            parser.exit(1, "\n".join(failures) + "\n")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
