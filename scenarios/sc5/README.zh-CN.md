## 3CX (SC5)

[English](readme.md) | **简体中文**

### 样本获取

[通过 Google Drive 下载 SC5 样本](https://drive.google.com/file/d/1CxpL80gHHFEnMQb9hyK9Pz8T5HNaaBI4/view?usp=sharing)

打开链接后，使用 Google Drive 的 **下载** 功能获取文件。压缩包密码为 `infected`。该样本仅用于教育、研究及隔离实验环境中的授权测试；请阅读项目的[教育用途与免责声明](../../README.zh-CN.md#responsible-use)。

### 准备与分析

1. 使用密码 `infected` 解压 ZIP 文件。
2. 将名称类似哈希值的文件重命名为 `sample.exe`。
3. 使用 [Sysinternals Strings](https://learn.microsoft.com/en-us/sysinternals/downloads/strings) 检查文件字符串：

```powershell
strings64.exe sample.exe
```

### TTP 提取

参考 [3CX 软件供应链入侵报告](https://cloud.google.com/blog/topics/threat-intelligence/3cx-software-supply-chain-compromise)，手动提取战术、技术与过程（TTP）。

### 实验时间线

目标主机为 `host1`，攻击者主机为 `host2`。以下为 `host1` 在 **2025-12-16** 的实验记录：

| 时间 | 活动 |
| --- | --- |
| 12:56 | 运行 `python3 state.py`，开始正常行为模拟 |
| 13:10 | 下载并运行实验中的恶意软件 |
| 13:14 | 安装过程结束 |

### 真值与 IOC 记录

以下文件名、哈希、日志行号及统计数值沿用本场景的实验记录。

- **恶意软件：**`ampglobalusa5setup.exe`，伪装为 MetaTrader 5 安装程序。实际产品为 `X_TRADER`，公司字段为 `Trading Technologies`，原始文件名为 `stub32i.exe`。
- **下载文件哈希：**

```text
MD5=EE2A789BF60C3A9812DE96C503EDA6AB
SHA256=7670591C55612D578F51244E2F55B1A97580C4BEA632F13D3AD8C91C3D0C6379
```

- **执行文件哈希：**

```text
MD5=EF4AB22E565684424B4142B1294F1F4D
SHA256=FBC50755913DE619FB830FB95882E9703DBFDA67DBD0F75BC17EADC9EDA61370
```

- **实验记录中的下载来源：**

```text
https://download.mql5.com/cdn/web/amp.global.clearing/mt5/ampglobalusa5setup.exe
入口：https://downloads.ampfutures.com/meta-trader-5-mt5
```

- **下载事件：**日志第 572–585、600 行，共 21 条记录。

#### X_TRADER 首次安装链

首次通过 `ampglobalusa5setup.exe` 启动，约 117 条关联记录。

| 日志行号 | 事件 |
| --- | --- |
| 604 | `ampglobalusa5setup.exe` 启动，父进程为 `explorer.exe` |
| 616 | `pft552F.tmp\setup.exe` 启动，父进程为 `ampglobalusa5setup.exe` |
| 618 | `pft552F.tmp\X_TRADER.exe` 启动，父进程为 `setup.exe` |
| 621 | 执行 `msiexec /i X_TRADER.msi PKGNUM=608` |
| 643、675、754、871 | 安装子 MSI，包括 TT Messaging 等 |
| 861、864、949 | 出现 `xtservices.exe`、`TraderServices.exe /RegServer` |
| 3147–3153 | `x_trader.exe`、`ttcfreg.exe` 的 DLL 注册及 `GuardianCtrl.exe` 服务启动 |
| 3430–3465 | 安装后运行 `GuardianStart.exe`、`ttmd.exe`、`x_trader.exe`、`guardian.exe`、`GuardianMFC.exe` |

#### X_TRADER 第二次运行

通过 `sample.exe` 启动：

- 第 6311、6314 行：`sample.exe` 启动。
- 第 6421–6985 行：`pftBA4B.tmp` 与 `pftBAB8.tmp` 解压，并行安装 `X_TRADER.msi` 与 vcredist。
- 新增约 402 条记录。

#### 安装产物与后续活动

约 326 条记录引用 `C:\tt\`。关键路径包括：

```text
C:\tt\bin\xtservices.exe
C:\tt\x_trader\bin\x_trader.exe
C:\tt\Guardian\*
C:\tt\ttm\ttmd.exe
C:\tt\x_study\*
```

实验记录将 PowerShell 对 Azure IMDS（`169.254.169.254:80`）的访问标记为侦察活动，共 71 条，贯穿日志。示例行号：28、30、217–218、412–413、457–458、684–685、1225–1226、1236、2433–2434、2826–2827、3244–3245 等。

**去重后的 IOC 记录总数：833。**

#### 详细攻击时间线

| 时间 | 事件 |
| --- | --- |
| 12:56 | `python3 state.py` 启动正常行为模拟，约第 588 行附近 |
| 13:10:00 | 通过 Edge 下载 `ampglobalusa5setup.exe`，第 572–585 行 |
| 13:10:02 | `Zone.Identifier` 记录下载 URL，第 583、585 行 |
| 13:10:11 | 执行 `ampglobalusa5setup.exe`，第 604 行 |
| 13:10:28 | 出现 `setup.exe → X_TRADER.exe → msiexec` 链，第 616–621 行 |
| 13:10–13:14 | 将 `X_TRADER.msi`、TT Messaging.msi 安装至 `C:\tt\` |
| 13:14 之后 | X_TRADER 组件继续活动，包括 Guardian、ttmd、x_trader.exe |
