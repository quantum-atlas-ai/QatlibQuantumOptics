"""Check the initial empty root and immutable package inputs without running Lake."""
import argparse
import hashlib
import json
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def require(ok, what):
    if not ok:
        raise SystemExit(what)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def lint():
    baseline = load("workflow/baseline.json")
    cfg = tomllib.loads((ROOT / "lakefile.toml").read_text())
    name = cfg["name"]
    require(name == baseline["namespace"], "root name changed")
    require((ROOT / "lean-toolchain").read_text().strip() == baseline["lean"], "toolchain drift")
    require(cfg["leanOptions"] == {"autoImplicit": False, "warningAsError": True}, "Lean options")
    require(cfg["lean_lib"] == [{"name": name, "requiresModuleSystem": True}], "unexpected library")
    require(cfg["defaultTargets"] == [name], "unexpected default targets")
    url = "https://github.com/quantum-atlas-ai/qatlib.git"
    require(cfg["require"] == [{"name": "Qatlib", "git": url, "rev": baseline["qatlib"]}], "direct dependency")
    pin = ROOT / "lake-manifest.json"
    require(hashlib.sha256(pin.read_bytes()).hexdigest() == baseline["lake_manifest_sha256"], "lock drift")
    manifest = load("lake-manifest.json")
    require(manifest["name"] == name, "wrong lock owner")
    packages = manifest["packages"]
    require([p["name"] for p in packages if not p["inherited"]] == ["Qatlib"], "unexpected direct dependencies")
    for p in packages:
        if p["name"] == "Qatlib":
            require(p["url"] == url and p["rev"] == baseline["qatlib"], "Qatlib lock drift")
        else:
            require(not p["name"].lower().startswith("qatlib") and
                    not p["url"].rsplit("/", 1)[-1].lower().startswith("qatlib"), "peer dependency")
    sources = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.lean")
               if p.relative_to(ROOT).parts[0] not in {".git", ".lake", ".venv"}}
    require(sources == {f"{name}.lean", "verification/Import.lean"},
            "introduce the full paper and axiom gates before adding any result")
    require((ROOT / f"{name}.lean").read_text().strip() == "module", "expected an empty root")
    require((ROOT / "verification/Import.lean").read_text().strip() == f"module\n\nimport {name}",
            "unexpected import check")
    require(load("workflow/work-identities.json") == {"works": []}, "paper registration requires formal review")
    print("Independent empty root verified", name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["lint", "cache"])
    args = p.parse_args()
    lint()
    if args.command == "cache":
        print("No Qatlib modules imported. No cache request.")
