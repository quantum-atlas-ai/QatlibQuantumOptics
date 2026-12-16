<div align="center">

# Qatlib · 量子光学与物理实现

[English](README.md) · [论文库](https://quantum-atlas-ai.github.io/qatlib/papers.html?repo=QatlibQuantumOptics) · [论文勘误](https://quantum-atlas-ai.github.io/qatlib/papers.html?repo=QatlibQuantumOptics&tab=errata) · [依赖与编译](https://quantum-atlas-ai.github.io/qatlib/papers.html?tab=build) · [Apache-2.0](LICENSE) · [NOTICE](NOTICE)

</div>

> [!WARNING]
> **快速迭代中，尚不稳定。** 通过本地测试和逐条评审的成果会直接进入 `main`，此时整仓检查可能仍在运行。模块路径、定理陈述和证明范围都可能变化。需要复现时，请固定到已验证的提交。

本库研究光子态及其物理操控方式，涵盖光与物质的相互作用、量子硬件模型和几何相位。

目前可以查阅[候选文献](workflow/candidates.csv)。本库尚未发布论文对应的 Lean 结果，[已核定的原文清单](workflow/admitted.json)为空。

## 使用本库

安装 [elan](https://github.com/leanprover/elan) 后，在仓库根目录执行命令。[工具链](lean-toolchain)固定为 Lean 4.35.0，唯一直接的 [Lake 依赖](lakefile.toml)是 [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10)。无需下载其他领域仓。

[根模块](QatlibQuantumOptics.lean)目前没有导入 Qatlib 模块。可参考[导入示例](verification/Import.lean)加载此包。

```lean
import QatlibQuantumOptics
```

## 论文与勘误

本库只选有原创理论结果的研究论文，至少要有一条能精确陈述、可用证明或反例检验的命题。纯实验、纯数值报告若没有这类命题，直接跳过。综述、调查文章、教程、讲义和教材仅用于追溯原始出处。

**核查论文自身的理论错误是本库的核心任务。** 我们检查假设、推导和边界情形。发现命题不成立时，在论文的 `errata` 中记录原文位置、受影响的主张、反例或推导，以及已核实的修正。证明有缺口本身不足以判定命题为假。

合入前逐条评定主张（Claim）并给出整篇评价，目标是 A（完整覆盖）。B、C 需写明部分成果及其边界。D 表示尚未证明，不能算作证明交付。反例与修正定理单独记录。

### 获取原文

使用 Python 3.11 或更高版本查看候选文献。当前尚无核定版次与摘要，下载命令不会取回文件。

```sh
python3 -m venv ../QatlibQuantumOptics-paper-tools
. ../QatlibQuantumOptics-paper-tools/bin/activate
python -m pip install 'qatlas-cli==0.34.0'
python -B scripts/fetch_papers.py --list
python -B scripts/fetch_papers.py --download ../QatlibQuantumOptics-papers
```

## 验证

[版本记录](workflow/baseline.json)将 [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10) 与 [Metadata v2026.12.10](https://github.com/quantum-atlas-ai/qatlib-metadata/releases/tag/v2026.12.10) 配对。[Lake 清单](lake-manifest.json)锁定间接依赖。全部检查见[验证工作流](.github/workflows/verify.yml)。

以下命令核对包配置和文献数据。GitHub Actions 中可手动运行 Lean 检查，验证根模块与导入示例。

```sh
python3 -B scripts/check.py lint
python3 -B scripts/check_work_identities.py
python3 -B scripts/export_metadata.py
```

[Qatlib](https://github.com/quantum-atlas-ai/qatlib) · [Metadata v4](metadata/manifest.json) · [可选计算证书](https://github.com/quantum-atlas-ai/qatlib-certificates)
