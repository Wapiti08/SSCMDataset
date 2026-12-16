<div align="center">

# SSCMDataset · SynthChain

[English](README.md) | **简体中文**

**追踪软件供应链中的跨源证据。**

面向软件供应链攻击研究的多源运行时监测数据集。

[![ACM CCS 2026](https://img.shields.io/badge/ACM_CCS-2026_Accepted-2563eb?style=flat-square)](https://dl.acm.org/doi/abs/10.1145/3830454.3846623)
[![Paper DOI](https://img.shields.io/badge/DOI-10.1145%2F3830454.3846623-blue?style=flat-square)](https://doi.org/10.1145/3830454.3846623)
[![Full dataset](https://img.shields.io/badge/Full_dataset-Zenodo-1682d4?style=flat-square)](https://zenodo.org/records/22133892)
![Python](https://img.shields.io/badge/Python-3.10-brightgreen.svg)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue?style=flat-square)](LICENSE)
[![Scenarios](https://img.shields.io/badge/Scenarios-7-8b5cf6?style=flat-square)](#scenarios)
![Platforms](https://img.shields.io/badge/Platforms-Windows_%7C_Linux_%7C_Docker-0d9488?style=flat-square)
[![Use](https://img.shields.io/badge/Purpose-Education_%26_Research-f59e0b?style=flat-square)](#responsible-use)

[论文](https://dl.acm.org/doi/abs/10.1145/3830454.3846623) · [完整数据集](#full-dataset) · [工作流](#workflow) · [场景](#scenarios) · [入门](#getting-started) · [引用](#citation)

</div>

## 论文录用

本项目对应论文已被 **ACM CCS 2026（ACM SIGSAC 计算机与通信安全会议）**录用并发表。论文中的数据集名称为 **SynthChain**，本仓库保留 **SSCMDataset** 名称。

> **An Empirical Study of Observability Limits in Advanced Software Supply Chain Attacks**<br>
> Zhuoran Tan, Wenbo Guo, Jiewen Luo, Taylor Brierley, Jeremy Singer, and Christos Anagnostopoulos.

[ACM 论文页面](https://dl.acm.org/doi/abs/10.1145/3830454.3846623) · [开放获取论文与发表记录](https://eprints.gla.ac.uk/390812/)

<a id="full-dataset"></a>
## 完整数据集

通过 **[Zenodo 下载完整数据集](https://zenodo.org/records/22133892)**。该记录提供本项目配套完整数据集的获取入口。

## 项目亮点

软件供应链攻击涉及软件包、主机、服务与容器。本项目整合场景实现、正常行为模拟、监测配置与分析材料，帮助研究者理解分散在不同日志源中的证据如何关联。

- **七类场景：**涵盖软件包滥用、木马化软件、CI/CD 入侵及条件触发载荷。
- **正常行为背景：**模拟办公、浏览网页、SSH、文件传输、软件更新与开发任务，并引入随机时间安排。
- **多层观测：**收集主机事件、进程活动、网络流量、服务日志及容器跟踪信息。
- **分析材料：**[`ana/`](ana/) 提供解析、标注、攻击链重建及可观测性分析材料。

<a id="workflow"></a>
## 动态工作流

![动态工作流：攻击场景与正常行为进入受监测实验环境，Azure 与本地采集数据汇入转换、假名化、解析、标注、攻击链重建及分析流程。](docs/assets/workflow.svg)

[打开动画](docs/assets/workflow.svg) · [静态版本](docs/assets/workflow-static.svg)

依据[论文](https://eprints.gla.ac.uk/390812/)图 1（Simulation Workflow and Analysis Pipeline）及第 5.1 节重新绘制的简化动画。移动光点表示数据流向，不表示实际执行时间或吞吐量。图中保留英文技术标识，两份 README 共用同一图示。

1. **模拟：**在受控实验环境中同时运行攻击场景与正常行为。
2. **采集：**通过 Azure Log Analytics 接入受支持的数据源，其他日志直接从主机提取。
3. **处理：**转换字段、对标识符进行假名化，并解析为统一模式。
4. **分析：**标注阶段、重建攻击链、对齐 TTP 并比较证据覆盖范围。攻击者及 C2 侧记录用于支持真值标注，不计入防御侧可观测性指标。

<a id="scenarios"></a>
## 场景覆盖

| 场景 | 研究内容 | 文档 |
| --- | --- | --- |
| **Stegano** | 仿冒包名与图像隐写载荷 | [SC1](scenarios/sc1/readme.md) |
| **Starter** | 启动项持久化与文件替换 | [SC2](scenarios/sc2/readme.md) |
| **Parallel** | npm 包链并行执行 | [SC3](scenarios/sc3/readme.md) |
| **NPMEX** | 依赖链分阶段载荷投递 | [SC4](scenarios/sc4/readme.md) |
| **3CX** | 木马化软件与 DLL 侧加载 | [SC5](scenarios/sc5/README.zh-CN.md) |
| **CloudEX** | CI/CD 凭据滥用与制品篡改 | [SC6](scenarios/sc6/readme.md) |
| **LayerInj** | 容器化机器学习任务中的条件触发执行 | [SC7](scenarios/sc7/readme.md) |

除 SC5 外，场景详情文档目前为英文。

<a id="getting-started"></a>
## 入门导航

建议先离线查看数据与分析材料。复现场景需要自行配置并获得授权的实验环境；本项目没有一键部署完整实验平台的命令。

| 路径 | 内容 |
| --- | --- |
| [`sanidata/`](https://zenodo.org/records/22133892) | 按场景整理的脱敏数据 — 前往 Zenodo 下载完整数据集 |
| [`logs_examples/`](logs_examples/) | 日志样例 |
| [`scenarios/`](scenarios/) | 场景实现与说明 |
| [`daily/`](daily/) | 正常用户行为模拟 |
| [`monitor/`](monitor/) | 监测配置与标注材料 |
| [`clean/`](clean/) | 各日志源清洗笔记本 |
| [`ana/`](ana/) | 解析、标注、重建与分析 |
| [`docs/setup.md`](docs/setup.md) | 详细环境搭建与采集记录 |

如需复现，请依次阅读[用途声明](#responsible-use)、[环境配置](docs/setup.md)、[监测说明](monitor/readme.md)及对应场景文档。原 README 的详细配置记录已保留在英文环境配置文档中。

<a id="responsible-use"></a>
## 教育用途与免责声明

本项目仅用于教育、学术研究及经授权的防御性安全测试，不用于违法活动、未授权访问、恶意部署，或损害第三方系统与数据。请仅在自有或获得明确测试授权的隔离环境中开展实验，使用合成测试数据与凭据，并将实验载荷和流量限制在授权范围内。

使用者应对自身行为负责，自行取得必要授权，并遵守适用法律及相关政策。本项目材料按**“现状”提供，不作任何担保**。在适用法律允许的范围内，作者及贡献者不对使用或滥用本项目造成的损失或损害承担责任。本声明说明项目的预期用途；许可、担保免责及责任限制以 [Apache License 2.0](LICENSE) 为准。

<a id="citation"></a>
## 引用

如果本项目对您的研究有所帮助，请引用对应论文。

```bibtex
@inproceedings{tan2026observability,
  author    = {Tan, Zhuoran and Guo, Wenbo and Luo, Jiewen and Brierley, Taylor
               and Singer, Jeremy and Anagnostopoulos, Christos},
  title     = {An Empirical Study of Observability Limits in Advanced Software Supply Chain Attacks},
  booktitle = {Proceedings of the 2026 ACM SIGSAC Conference on Computer and Communications Security},
  year      = {2026},
  pages     = {257--271},
  publisher = {Association for Computing Machinery},
  doi       = {10.1145/3830454.3846623},
  url       = {https://doi.org/10.1145/3830454.3846623}
}
```
