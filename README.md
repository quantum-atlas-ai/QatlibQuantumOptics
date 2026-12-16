# Quantum optics and physical implementations

[简体中文](README.zh.md) · [Planning and receipts](https://github.com/quantum-atlas-ai/QatlibQuantumOptics/issues) · [Apache-2.0](LICENSE) · [NOTICE](NOTICE)

Photonic states, light–matter interfaces, quantum hardware models and geometric phases. The [scope](workflow/scope.json) assigns 1,236 [candidate papers](workflow/candidates.csv) to this repository. None have been admitted or registered. The Lean root has no domain declarations. Batch 157 is the final audit.

We formalize original research papers. Reviews, surveys, tutorials, lecture notes and textbooks help locate primary sources. They remain available for citation and do not count as new formalization targets.

| Group | Topic | Candidates | Batches |
|---|---|---:|---:|
| C31 | Gaussian states, operations and covariance matrices | 103 | 1–13 |
| C34 | Multiphoton interference and indistinguishability | 103 | 14–26 |
| D12 | Quantum memories and light–matter interfaces | 103 | 27–39 |
| C32 | Squeezing of light and spins | 103 | 40–52 |
| C33 | Non-Gaussian light and cat states | 103 | 53–65 |
| C35 | Cavity QED | 103 | 66–78 |
| C36 | Superconducting circuit QED | 103 | 79–91 |
| C37 | Trapped-ion gates and motional states | 103 | 92–104 |
| C38 | Rydberg blockade and neutral-atom arrays | 103 | 105–117 |
| C39 | Cavity optomechanics | 103 | 118–130 |
| C40 | Single-photon sources and antibunching | 103 | 131–143 |
| D14 | Geometric phase and holonomy | 103 | 144–156 |

## Paper review

From the repository root, use Python 3.11 or later. Batches preserve the source order within each group and contain at most eight works. Only pinned editions with verified digests can be downloaded. The [admission list](workflow/admitted.json) is empty, so the download command makes no requests and writes no files.

```sh
python3 -B scripts/fetch_papers.py --check
python3 -B scripts/fetch_papers.py --list --batch 1
python3 -m venv .paper-tools
. .paper-tools/bin/activate
python -m pip install 'qatlas-cli==0.34.0'
python -B scripts/fetch_papers.py --download .papers --batch 1
```

## Independent build

Use Lean 4.35.0. The only direct dependency is [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10). The [baseline](workflow/baseline.json) records Metadata v2026.12.10 and the template revision. Other domain repositories are not required.

```sh
python3 -B scripts/check.py lint
python3 -B scripts/check_work_identities.py
python3 -B scripts/export_metadata.py
```

Automatic checks cover the roster, package lock and source binding. The empty root imports no Qatlib modules and needs no Qatlib artifacts. Run the optional Lean check in the [workflow](.github/workflows/verify.yml) to verify the root and its import. Before admitting papers, enable source retrieval for fixed editions, a full build, lint, consumer tests, axiom checks, compiled declaration export and paper review.
