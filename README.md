<div align="center">

# Qatlib · Quantum optics and physical implementations

[简体中文](README.zh.md) · [Papers](https://quantum-atlas-ai.github.io/qatlib/en/papers.html?repo=QatlibQuantumOptics) · [Findings](https://quantum-atlas-ai.github.io/qatlib/en/papers.html?repo=QatlibQuantumOptics&tab=errata) · [Dependencies & builds](https://quantum-atlas-ai.github.io/qatlib/en/papers.html?tab=build) · [Apache-2.0](LICENSE) · [NOTICE](NOTICE)

</div>

The library focuses on photonic states and the physical systems used to manipulate them. Topics include light–matter interfaces, models of quantum hardware and geometric phases.

The [reading list](workflow/candidates.csv) is available for review. This library has not yet published paper-specific Lean results. The [source register](workflow/admitted.json) is empty.

## Using this library

Install [elan](https://github.com/leanprover/elan) and run the commands from the repository root. The [toolchain](lean-toolchain) selects Lean 4.35.0. [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10) is the only direct [Lake dependency](lakefile.toml). You can build this library without cloning other domain repositories.

The [root module](QatlibQuantumOptics.lean) currently imports no Qatlib modules. The [import example](verification/Import.lean) shows how to load the package.

```lean
import QatlibQuantumOptics
```

## Papers and findings

We formalize results from original research papers. Reviews, surveys, tutorials, lecture notes and textbooks serve as background and help locate primary sources.

### Source editions

Use Python 3.11 or later to inspect the reading list. Until an edition and its digest have been verified, the download command retrieves no files.

```sh
python3 -m venv ../QatlibQuantumOptics-paper-tools
. ../QatlibQuantumOptics-paper-tools/bin/activate
python -m pip install 'qatlas-cli==0.34.0'
python -B scripts/fetch_papers.py --list
python -B scripts/fetch_papers.py --download ../QatlibQuantumOptics-papers
```

## Verification

The [version record](workflow/baseline.json) pairs [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10) with [Metadata v2026.12.10](https://github.com/quantum-atlas-ai/qatlib-metadata/releases/tag/v2026.12.10). The [Lake manifest](lake-manifest.json) fixes transitive dependencies. The [verification workflow](.github/workflows/verify.yml) lists all checks.

These checks validate the package and reference data. The optional Lean check in GitHub Actions verifies the root module and its import example.

```sh
python3 -B scripts/check.py lint
python3 -B scripts/check_work_identities.py
python3 -B scripts/export_metadata.py
```

[Qatlib](https://github.com/quantum-atlas-ai/qatlib) · [Metadata v4](metadata/manifest.json) · [Optional certificates](https://github.com/quantum-atlas-ai/qatlib-certificates)
