# 量子光学与实现模型

[English](README.md) · [规划与台账](https://github.com/quantum-atlas-ai/QatlibQuantumOptics/issues) · [Apache-2.0](LICENSE) · [NOTICE](NOTICE)

本仓按 [分组清册](workflow/scope.json) 核对 1,236 篇[候选论文](workflow/candidates.csv)。当前准入 0 篇，登记 0 篇，Lean 根尚无领域声明。第 157 批用于总验收。

新增形式化只面向原始研究论文。综述、调查文章、教程、讲义和教科书用于查找原始出处，保留引用和历史记录，不作为新的形式化目标。

| 组号 | 范围 | 候选数 | 批次 |
|---|---|---:|---:|
| C31 | 高斯态、高斯操作与协方差矩阵 | 103 | 1–13 |
| C34 | 多光子干涉与光子不可分辨性 | 103 | 14–26 |
| D12 | 量子存储和光物质接口 | 103 | 27–39 |
| C32 | 压缩光与自旋压缩 | 103 | 40–52 |
| C33 | 非高斯光、光子加减与猫态制备 | 103 | 53–65 |
| C35 | 腔量子电动力学与光物质耦合 | 103 | 66–78 |
| C36 | 超导电路量子电动力学 | 103 | 79–91 |
| C37 | 囚禁离子门与内部运动态 | 103 | 92–104 |
| C38 | 里德堡阻塞与中性原子阵列 | 103 | 105–117 |
| C39 | 腔光力学与机械量子态 | 103 | 118–130 |
| C40 | 单光子源、发射统计与反聚束 | 103 | 131–143 |
| D14 | 几何相位、Berry 相位与 holonomy | 103 | 144–156 |

## 论文核读

在仓库根目录用 Python 3.11 或更高版本检查清册。批号保留组内原序，单批最多八篇。下载只接受已经核定版次和摘要的原件。当前[准入清单](workflow/admitted.json)为空，下载命令不会访问网络或保存文件。

```sh
python3 -B scripts/fetch_papers.py --check
python3 -B scripts/fetch_papers.py --list --batch 1
python3 -m venv .paper-tools
. .paper-tools/bin/activate
python -m pip install 'qatlas-cli==0.34.0'
python -B scripts/fetch_papers.py --download .papers --batch 1
```

## 独立构建

使用 Lean 4.35.0。唯一直接依赖是 [Qatlib v2026.12.10](https://github.com/quantum-atlas-ai/qatlib/releases/tag/v2026.12.10)。上游 Metadata v2026.12.10 及模板版本见[基线](workflow/baseline.json)。其他领域仓无需安装。

```sh
python3 -B scripts/check.py lint
python3 -B scripts/check_work_identities.py
python3 -B scripts/export_metadata.py
```

自动检查核对清册、依赖锁和源码绑定。空根没有导入 Qatlib 模块，无需下载其编译缓存。可在[工作流](.github/workflows/verify.yml)手动选择 Lean 检查，验证空根与导入。首次收录前必须启用固定版原件取件、全库构建、lint、普通消费者、公理闭包及真实编译声明导出和逐篇复审。
