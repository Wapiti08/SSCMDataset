<div align="center">

# SSCMDataset · SynthChain

**English** | [简体中文](README.zh-CN.md)

**Follow the evidence across the software supply chain.**

Multi-source runtime telemetry for studying software supply chain attacks.

[![ACM CCS 2026](https://img.shields.io/badge/ACM_CCS-2026_Accepted-2563eb?style=flat-square)](https://dl.acm.org/doi/abs/10.1145/3830454.3846623)
[![Paper DOI](https://img.shields.io/badge/DOI-10.1145%2F3830454.3846623-blue?style=flat-square)](https://doi.org/10.1145/3830454.3846623)
[![Full dataset](https://img.shields.io/badge/Full_dataset-Zenodo-1682d4?style=flat-square)](https://zenodo.org/records/22133892)
![Python](https://img.shields.io/badge/Python-3.10-brightgreen.svg)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue?style=flat-square)](LICENSE)
[![Scenarios](https://img.shields.io/badge/Scenarios-7-8b5cf6?style=flat-square)](#scenarios)
![Platforms](https://img.shields.io/badge/Platforms-Windows_%7C_Linux_%7C_Docker-0d9488?style=flat-square)
[![Use](https://img.shields.io/badge/Purpose-Education_%26_Research-f59e0b?style=flat-square)](#responsible-use)

[Paper](https://dl.acm.org/doi/abs/10.1145/3830454.3846623) · [Full dataset](#full-dataset) · [Workflow](#workflow) · [Scenarios](#scenarios) · [Getting started](#getting-started) · [Citation](#citation)

</div>

## Publication

**Accepted at ACM CCS 2026** — the ACM SIGSAC Conference on Computer and Communications Security.

> **An Empirical Study of Observability Limits in Advanced Software Supply Chain Attacks**<br>
> Zhuoran Tan, Wenbo Guo, Jiewen Luo, Taylor Brierley, Jeremy Singer, and Christos Anagnostopoulos.

[Read on ACM Digital Library](https://dl.acm.org/doi/abs/10.1145/3830454.3846623) · [Open-access paper and publication record](https://eprints.gla.ac.uk/390812/)

The dataset is named **SynthChain** in the paper; this repository retains the name **SSCMDataset**.

<a id="full-dataset"></a>
## Full dataset

Download the **[full dataset from Zenodo](https://zenodo.org/records/22133892)**. Use this record to access the complete dataset accompanying the project.

## Why this dataset?

Supply chain attacks unfold across packages, hosts, services, and containers. SSCMDataset brings together scenario implementations, background activity, monitoring configurations, and analysis artifacts so researchers can examine how evidence connects across sources.

- **Seven scenarios:** package abuse, trojanized software, compromised CI/CD, and conditional payloads.
- **Realistic background activity:** office work, browsing, SSH, file transfers, updates, and development tasks with randomized timing.
- **Multiple observation layers:** host events, process activity, network traffic, service logs, and container tracing.
- **Analysis artifacts:** parsing, labeling, chain reconstruction, and observability analysis in [`ana/`](ana/).

<a id="workflow"></a>
## Workflow

![Animated workflow: controlled scenarios and normal activity feed a monitored testbed; Azure and local collection converge into transformation, pseudonymization, parsing, labeling, reconstruction, and analysis.](docs/assets/workflow.svg)

[Open animation](docs/assets/workflow.svg) · [Static version](docs/assets/workflow-static.svg)

A simplified animated adaptation of **Figure 1, “Simulation Workflow and Analysis Pipeline”**, and Section 5.1 of the [paper](https://eprints.gla.ac.uk/390812/). Moving dots indicate data flow, not measured timing or throughput.

1. **Emulate** run scenarios alongside benign activity in the controlled testbed.
2. **Collect** ingest supported sources through Azure Log Analytics; extract other logs directly from hosts.
3. **Prepare** transform, pseudonymize identifiers, and parse into a unified schema.
4. **Analyze** label stages, reconstruct chains, align TTPs, and compare evidence coverage. Attacker/C2 provenance supports ground truth and is excluded from defender observability metrics.

<a id="scenarios"></a>
## Scenarios

| Scenario | Focus| Guide|
| --- | --- | --- |
| **Stegano** | Typosquatting and image-hidden payloads | [SC1](scenarios/sc1/readme.md) |
| **Starter** | Startup persistence and file replacement | [SC2](scenarios/sc2/readme.md) |
| **Parallel** | Parallel execution across npm packages | [SC3](scenarios/sc3/readme.md) |
| **NPMEX** | Sequential payload delivery through dependencies | [SC4](scenarios/sc4/readme.md) |
| **3CX** | Trojanized software and DLL side-loading | [SC5](scenarios/sc5/readme.md) |
| **CloudEX** | CI/CD credential abuse and artifact tampering | [SC6](scenarios/sc6/readme.md) |
| **LayerInj** | Conditional execution in containerized ML workloads | [SC7](scenarios/sc7/readme.md) |

<a id="getting-started"></a>
## Getting started

Start with the collected artifacts for offline exploration. Scenario reproduction requires a separately configured, authorized lab; there is no single command that provisions the complete testbed.

| Path | Contents|
| --- | --- |
| [`sanidata/`](https://zenodo.org/records/22133892) | Sanitized scenario data — download the full dataset from Zenodo |
| [`logs_examples/`](logs_examples/) | Example log records|
| [`scenarios/`](scenarios/) | Scenario implementations and guides|
| [`daily/`](daily/) | Normal user activity simulation|
| [`monitor/`](monitor/) | Monitoring configuration and labeling materials|
| [`clean/`](clean/) | Source-specific cleaning notebooks|
| [`ana/`](ana/) | Parsing, labeling, reconstruction, and analysis|
| [`docs/setup.md`](docs/setup.md) | Detailed environment and collection notes|

For lab reproduction, read the [responsible-use notice](#responsible-use), then the [setup notes](docs/setup.md), [monitoring guide](monitor/readme.md), and the relevant scenario guide. The original detailed setup instructions remain available in the setup notes.

<a id="responsible-use"></a>
## Educational use & disclaimer

This project is provided for education, academic research, and authorized defensive security testing only. It is not intended for illegal activity, unauthorized access, malicious deployment, or harm to third-party systems or data. Run experiments only in isolated environments that you own or have explicit permission to test. Use synthetic test data and credentials, and keep experimental payloads and traffic within the authorized scope.

Users are responsible for their actions, obtaining required permissions, and complying with applicable laws and policies. The materials are provided **“AS IS,” without warranties**. To the extent permitted by applicable law, the authors and contributors disclaim liability for loss or damage arising from use or misuse. This notice describes the project's intended use; the [Apache License 2.0](LICENSE) governs licensing, warranty disclaimers, and limitations of liability.

<a id="citation"></a>
## Citation

If these materials support your research, please cite the accompanying paper.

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
