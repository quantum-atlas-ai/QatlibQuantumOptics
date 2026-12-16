"""Bind the initial Lean tree without publishing paper or declaration inventories."""
import argparse
import json
import re
import subprocess
from pathlib import Path

from check import ROOT, lint, load, require


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT, text=True).strip()


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--bind", help="Initial source commit. Only used once before publication.")
    args.add_argument("--reference", type=Path, help="Pinned checkout of qatlib-metadata")
    opts = args.parse_args()
    lint()
    info = load("workflow/baseline.json")
    name = info["namespace"]
    path = ROOT / "metadata/manifest.json"
    if opts.bind:
        require(not path.exists(), "a binding already exists")
    commit = opts.bind or load("metadata/manifest.json")["libraries"][0]["commit"]
    require(re.fullmatch("[a-f0-9]{40}", commit), "expected a full commit")
    initial = "0cead34f6811924bcabe1b4fd74b77f1cfa5844a"
    require(git("rev-list", "--parents", "-n", "1", initial) == initial, "invalid source origin")
    if opts.bind:
        require(commit == initial, "initial binding must name the source origin")
    git("merge-base", "--is-ancestor", initial, commit)
    for p in [name + ".lean", "verification/Import.lean", "lean-toolchain"]:
        require(git("rev-parse", f"{initial}:{p}") == git("rev-parse", f"{commit}:{p}"),
                f"bootstrap source changed: {p}")
    git("merge-base", "--is-ancestor", commit, "HEAD")
    for p in [name + ".lean", "verification/Import.lean", "lakefile.toml", "lake-manifest.json", "lean-toolchain"]:
        require(git("show", f"{commit}:{p}") == (ROOT / p).read_text().strip(), f"source changed: {p}")
    expected = {"schema_version": 4, "libraries": [
        {"repository": f"quantum-atlas-ai/{name}", "namespace": name,
         "commit": commit, "lean_toolchain": info["lean"]},
        {"repository": "quantum-atlas-ai/qatlib", "namespace": "Qatlib",
         "commit": info["qatlib"], "lean_toolchain": info["lean"]},
    ]}
    if opts.reference:
        ref = opts.reference.resolve()
        actual = subprocess.check_output(["git", "-C", str(ref), "rev-parse", "HEAD"], text=True).strip()
        require(actual == info["reference_metadata"]["commit"], "wrong Metadata checkout")
        upstream = json.loads((ref / "metadata/manifest.json").read_text())
        require(upstream["schema_version"] == 4 and expected["libraries"][1] in upstream["libraries"],
                "the pinned Metadata release is not paired with this Qatlib")
    if opts.bind:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(expected, indent=2) + "\n")
    require(load("metadata/manifest.json") == expected, "source binding drift")
    require({f.relative_to(ROOT).as_posix() for f in path.parent.rglob("*") if f.is_file()}
            == {"metadata/manifest.json"}, "unexpected inventory in the intake phase")
    print("Source binding verified", commit, "paper inventory absent")


if __name__ == "__main__":
    main()
