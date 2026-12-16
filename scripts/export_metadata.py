"""Export the domain inventory through the pinned qatlib-metadata tools."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

NAMESPACE = "QatlibQuantumOptics"
SCHEMA_DIR = Path("metadata/schemas/v4")



def adapt_schema(value):
    if isinstance(value, list):
        return [adapt_schema(child) for child in value]
    if not isinstance(value, dict):
        return value
    result = {key: adapt_schema(child) for key, child in value.items()}
    if result.get("enum") in (["Qatlib", "QatlibDev"], ["QatlibDev", "Qatlib"]):
        result["enum"] = [*result["enum"], NAMESPACE]
    if isinstance(result.get("pattern"), str):
        for original in ("(Qatlib|QatlibDev)", "(QatlibDev|Qatlib)"):
            result["pattern"] = result["pattern"].replace(original, original[:-1] + "|" + NAMESPACE + ")")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--artifacts", type=Path, default=Path(".lake/build/lib/lean"))
    parser.add_argument("--lean-path", action="append", type=Path, default=[])
    parser.add_argument("--registry-only", action="store_true")
    parser.add_argument("--reuse-registry", action="store_true", help="Check the exact export for this checkout instead of running the exporter")
    args = parser.parse_args()

    root = Path.cwd()
    reference = args.reference.resolve()
    pin = json.loads(Path("workflow/baseline.json").read_text())["reference_metadata"]["commit"]
    pin_from_git = subprocess.check_output(["git", "-C", reference, "rev-parse", "HEAD"], text=True).strip()
    if pin_from_git != pin:
        raise SystemExit(f"Metadata tools {pin_from_git} do not match the pinned revision {pin}")

    sys.path.insert(0, str(reference / "python"))
    from qatlib_metadata.cli import registry_file
    from qatlib_metadata.common import atomic_write, read_json
    from qatlib_metadata.declarations import build_declaration_registry, load_verified_registry
    from qatlib_metadata.indexes import write_indexes
    from verify_transfer import validate_export, with_shared
    from qatlib_metadata.web_reader import generate

    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted((reference / SCHEMA_DIR).glob("*.schema.json")):
        atomic_write(SCHEMA_DIR / path.name, adapt_schema(read_json(path)))

    code_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    out = Path(".lake/metadata/declarations.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    dependencies = sorted(Path(".lake/packages").glob("*/.lake/build/lib/lean"))
    if not args.reuse_registry:
        build_declaration_registry(
            root,
            args.artifacts,
            sorted(Path(NAMESPACE).rglob("*.lean")),
            namespace=NAMESPACE,
            commit=code_commit,
            out=out,
            extra_lean_paths=[*dependencies, *args.lean_path],
        )
    verified = load_verified_registry(out, root)
    expected = {".".join(p.with_suffix("").parts) for p in Path(NAMESPACE).rglob("*.lean")}
    if set(verified["modules"]) != expected:
        raise SystemExit("The declaration inventory does not cover exactly the current source modules")
    if not args.registry_only:
        registry = with_shared(registry_file(out), reference)
        write_indexes(root, registry)
        findings = validate_export(root, registry)
        if findings:
            raise SystemExit("\n".join(str(finding) for finding in findings))
        reader = generate(root)
        print("DOMAIN_METADATA_V4_OK")
        print(f'DOMAIN_METADATA_READER_OK files={reader["files"]} bytes={reader["bytes"]}')


if __name__ == "__main__":
    main()
