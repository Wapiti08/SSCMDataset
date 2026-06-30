from __future__ import annotations

import argparse
import csv
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, Sequence

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


SCENARIO_FILES = {
    "SC1": [
        "sanidata/sc1/windows/azure_conn.csv",
        "sanidata/sc1/windows/azure_events.csv",
        "sanidata/sc1/windows/azure_port.csv",
        "sanidata/sc1/windows/azure_process.csv",
        "sanidata/sc1/windows/azure_security.csv",
    ],
    "SC2": ["sanidata/sc2/azure_events.csv"],
    "SC3": [
        "sanidata/sc3/azure_syslog.csv",
        "sanidata/sc3/zeek_conn.csv",
        "sanidata/sc3/zeek_dns.csv",
        "sanidata/sc3/zeek_files.csv",
        "sanidata/sc3/zeek_http.csv",
        "sanidata/sc3/zeek_ssl.csv",
    ],
    "SC4": [
        "sanidata/sc4/azure_syslog.csv",
        "sanidata/sc4/zeek_conn.csv",
        "sanidata/sc4/zeek_dns.csv",
        "sanidata/sc4/zeek_files.csv",
        "sanidata/sc4/zeek_http.csv",
        "sanidata/sc4/zeek_ssl.csv",
    ],
    "SC5": ["sanidata/sc5/azure_events.csv"],
    "SC6": ["sanidata/sc6/victim/azure_events.csv"],
    "SC7": [
        "sanidata/sc7/azure_syslog.csv",
        "sanidata/sc7/zeek_conn.csv",
        "sanidata/sc7/zeek_dns.csv",
        "sanidata/sc7/zeek_files.csv",
        "sanidata/sc7/zeek_http.csv",
        "sanidata/sc7/zeek_ssl.csv",
    ],
}


# UTC-normalized attack intervals, derived from the scenario READMEs. These are
# intentionally window-level labels for candidate-volume analysis, not event GT.
ATTACK_INTERVALS = {
    "SC1": [("2025-04-22 13:21:00", "2025-04-22 15:37:30")],
    "SC2": [("2025-12-10 10:13:00", "2025-12-10 15:22:30")],
    "SC3": [("2025-12-14 16:00:00", "2025-12-14 16:30:30")],
    "SC4": [("2025-12-15 14:41:00", "2025-12-15 15:00:00")],
    "SC5": [
        ("2025-12-16 11:14:00", "2025-12-16 11:20:00"),
        ("2025-12-16 13:10:00", "2025-12-16 13:27:00"),
    ],
    "SC6": [("2025-11-13 11:13:00", "2025-11-13 12:01:00")],
    "SC7": [("2025-12-08 11:14:00", "2025-12-08 11:30:30")],
}


FIRST_PATTERNS = {
    "INSTALL": [
        r"\bpip(?:3)?\s+install\b",
        r"\bpython(?:3(?:\.exe)?)?\s+setup\.py\s+install\b",
        r"\bsetup\.py\s+install\b",
        r"\bnpm\s+(?:install|i)\b",
        r"\byarn\s+add\b",
        r"\bpnpm\s+add\b",
        r"\bapt(?:-get)?\s+install\b",
        r"\bchoco(?:latey)?\s+install\b",
        r"\bwinget\s+install\b",
        r"\bmsiexec(?:\.exe)?\b.*\s/i\b",
        r"\bsetup\.exe\b",
        r"\bdocker\s+(?:build|run|pull)\b",
    ],
    "DOWNLOAD": [
        r"\bdownload(?:ed|ing)?\b",
        r"\bcurl\b[^\n]*https?://",
        r"\bwget\b[^\n]*https?://",
        r"\binvoke-webrequest\b",
        r"\binvoke-restmethod\b",
        r"\bstart-bitstransfer\b",
        r"\bbitsadmin\b",
        r"\bcertutil\b[^\n]*-urlcache\b",
        r"https?://\S+\.(?:exe|dll|ps1|zip|msi|jar|tgz|png|jpg|jpeg)\b",
        r"\bzone\.identifier\b",
        r"\bhosturl=https?://",
        r"\bresp_filenames\b",
        r"\bresponse_body_len\b",
        r"\bzeek_files\b.*\b(?:http|ftp)\b",
    ],
}


DOWNSTREAM_PATTERNS = {
    "OUTBOUND_CONN": [
        r"\bnetwork connection detected\b",
        r"\bdestinationip\b",
        r"\bdestinationport\b",
        r"\bdns query\b",
        r"\bzeek_(?:conn|dns|http|ssl)\b",
        r"\bhttp\b",
        r"\bssl\b",
        r"\btls\b",
        r"\bconnect(?:ion)?\b",
    ],
    "AUTH": [
        r"\bsshd\b",
        r"\bfailed password\b",
        r"\baccepted password\b",
        r"\baccepted publickey\b",
        r"\buser_auth\b",
        r"\buser_login\b",
        r"\blogon\b",
        r"\b4624\b",
        r"\b4625\b",
        r"\bauthentication\b",
    ],
    "EXFIL": [
        r"\bexfil(?:trat(?:e|ion))?\b",
        r"\bupload(?:ed|ing)?\b",
        r"\bcurl\b[^\n]*(?:-f|--form|-t|--upload-file)\b",
        r"\bwget\b[^\n]*--post-(?:data|file)\b",
        r"\bmethod\b.*\b(?:post|put)\b",
        r"\bmultipart/form-data\b",
        r"\bftp\b",
        r"\b2121\b",
        r"\b5000[0-9]\b",
        r"\b8081\b",
    ],
}


SCENARIO_CONTEXT_PATTERNS = {
    "SC1": r"20\.93\.23\.234",
    "SC2": r"20\.93\.23\.234|\b8081\b|runtime\.exe",
    "SC3": r"20\.93\.23\.234|\b2121\b|\b5000[0-9]\b|\bftp\b",
    "SC4": r"20\.93\.23\.234",
    "SC5": r"192\.124\.249\.36|cloudproxy10036|sucuri|x_trader|X_TRADER\.msi",
    "SC6": r"20\.93\.23\.234|\b8081\b",
    "SC7": r"20\.93\.23\.234|\b8081\b",
}


FIELD_REGEXES = {
    "proc_guid": re.compile(r"ProcessGuid:\s*(\{[^}]+\})", re.I),
    "pid": re.compile(r"ProcessId:\s*([0-9]+)", re.I),
    "process": re.compile(r"Image:\s*(.*?)(?=\s+[A-Za-z][A-Za-z0-9_]+:|$)", re.I),
    "user": re.compile(r"User:\s*(.*?)(?=\s+[A-Za-z][A-Za-z0-9_]+:|$)", re.I),
    "src": re.compile(r"SourceIp:\s*([^\s]+)", re.I),
    "dst": re.compile(r"DestinationIp:\s*([^\s]+)", re.I),
    "dst_port": re.compile(r"DestinationPort:\s*([^\s]+)", re.I),
}


TEXT_COLUMNS = [
    "RenderedDescription",
    "Message",
    "SyslogMessage",
    "CommandLine",
    "ExecutablePath",
    "Image",
    "TargetFilename",
    "EventData",
    "EventDataXml",
    "ProcessName",
    "ExecutableName",
    "Activity",
    "OperationName",
    "method",
    "host",
    "uri",
    "uid",
    "id.orig_h",
    "id.resp_h",
    "id.resp_p",
    "service",
    "source",
    "mime_type",
    "filename",
    "resp_filenames",
    "orig_filenames",
    "eventName",
    "processName",
]


@dataclass
class Event:
    scenario: str
    ts: datetime
    path: Path
    line_no: int
    host_key: str
    user: str
    process: str
    pid: str
    proc_guid: str
    uid: str
    src: str
    dst: str
    dst_port: str
    steps: tuple[str, ...]
    text: str

    @property
    def pointer(self) -> str:
        return f"{self.path.relative_to(ROOT)}:{self.line_no}"


def _compile(patterns: dict[str, Sequence[str]]) -> dict[str, re.Pattern]:
    return {k: re.compile("|".join(f"(?:{p})" for p in vals), re.I) for k, vals in patterns.items()}


FIRST_RX = _compile(FIRST_PATTERNS)
DOWNSTREAM_RX = _compile(DOWNSTREAM_PATTERNS)
CONTEXT_RX = {k: re.compile(v, re.I) for k, v in SCENARIO_CONTEXT_PATTERNS.items()}


def _parse_dt(value: object) -> datetime | None:
    if value is None:
        return None
    s = str(value).strip().strip('"')
    if not s:
        return None
    if s.isdigit() and len(s) >= 13:
        try:
            return datetime.utcfromtimestamp(int(s) / 1_000_000_000)
        except Exception:
            return None

    # Fast paths for the sanitized CSV formats used in this repository.
    for fmt in ("%d/%m/%Y, %H:%M:%S.%f", "%d/%m/%Y, %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass

    # Zeek CSVs may preserve nanoseconds; datetime supports microseconds.
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})(?:\.(\d+))?", s)
    if m:
        frac = (m.group(3) or "")[:6].ljust(6, "0")
        try:
            return datetime.strptime(f"{m.group(1)} {m.group(2)}.{frac}", "%Y-%m-%d %H:%M:%S.%f")
        except ValueError:
            pass

    dt = pd.to_datetime(s, errors="coerce", dayfirst=True, utc=True)
    if pd.isna(dt):
        dt = pd.to_datetime(s, errors="coerce", utc=True)
    if pd.isna(dt):
        return None
    return dt.to_pydatetime().replace(tzinfo=None)


def _coalesce(row: dict, names: Sequence[str]) -> str:
    for name in names:
        val = row.get(name)
        if val is not None and str(val).strip():
            return str(val).strip()
    return ""


def _regex_field(name: str, text: str) -> str:
    m = FIELD_REGEXES[name].search(text)
    return m.group(1).strip() if m else ""


def _clean_text(parts: Iterable[object], max_len: int = 800) -> str:
    text = " | ".join(str(p) for p in parts if p is not None and str(p).strip())
    text = re.sub(r"\s+", " ", text.replace("\x1d", " ")).strip()
    return text[:max_len]


def _source_hint(path: Path) -> str:
    name = path.name.lower()
    if name.startswith("zeek_"):
        return name.replace(".csv", "")
    if "azure_syslog" in name:
        return "azure_syslog"
    if "azure_events" in name:
        return "azure_events"
    if "azure_conn" in name:
        return "azure_conn"
    if "azure_process" in name:
        return "azure_process"
    if "azure_security" in name:
        return "azure_security"
    if "tracee" in name:
        return "tracee"
    return name


def _steps_for(text: str, path: Path) -> tuple[str, ...]:
    source_text = f"{_source_hint(path)} | {text}"
    steps: list[str] = []
    for step, rx in FIRST_RX.items():
        if rx.search(source_text):
            steps.append(step)
    for step, rx in DOWNSTREAM_RX.items():
        if rx.search(source_text):
            steps.append(step)
    return tuple(steps)


def _event_from_row(scenario: str, path: Path, line_no: int, row: dict) -> Event | None:
    text_cols = [c for c in TEXT_COLUMNS if c in row]
    text = _clean_text([_source_hint(path)] + [row.get(c, "") for c in text_cols])
    if not text:
        text = _clean_text(row.values())

    steps = _steps_for(text, path)
    if not steps:
        return None

    ts = _parse_dt(
        _coalesce(row, ["TimeGenerated [UTC]", "EventTime [UTC]", "ts", "timestamp", "time"])
    )
    if ts is None:
        return None

    host_key = _coalesce(
        row,
        [
            "HostIP",
            "SourceIp",
            "SourceIP",
            "id.orig_h",
            "Computer",
            "HostName",
            "hostName",
            "host",
        ],
    )
    user = _coalesce(row, ["User", "UserName", "username", "user"]) or _regex_field("user", text)
    process = _coalesce(
        row,
        ["Image", "ProcessName", "processName", "ExecutableName", "ExecutablePath", "process"],
    ) or _regex_field("process", text)
    pid = _coalesce(row, ["ProcessID", "ProcessId", "pid", "processId"]) or _regex_field("pid", text)
    proc_guid = _coalesce(row, ["ProcessGuid", "proc_guid"]) or _regex_field("proc_guid", text)
    uid = _coalesce(row, ["uid"])
    src = _coalesce(row, ["SourceIp", "SourceIP", "id.orig_h", "src"]) or _regex_field("src", text)
    dst = _coalesce(row, ["DestinationIp", "DestinationIP", "id.resp_h", "dst"]) or _regex_field("dst", text)
    dst_port = _coalesce(row, ["DestinationPort", "id.resp_p", "dst_port"]) or _regex_field("dst_port", text)

    return Event(
        scenario=scenario,
        ts=ts,
        path=path,
        line_no=line_no,
        host_key=host_key,
        user=user,
        process=process,
        pid=pid,
        proc_guid=proc_guid,
        uid=uid,
        src=src,
        dst=dst,
        dst_port=dst_port,
        steps=steps,
        text=text,
    )


def _read_csv_events(scenario: str, path: Path) -> list[Event]:
    events: list[Event] = []
    with path.open("r", errors="ignore", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            event = _event_from_row(scenario, path, line_no, row)
            if event:
                events.append(event)
    return events


def _read_jsonl_events(scenario: str, path: Path) -> list[Event]:
    events: list[Event] = []
    with path.open("r", errors="ignore") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            row = {
                "timestamp": obj.get("timestamp"),
                "eventName": obj.get("eventName", ""),
                "processName": obj.get("processName", ""),
                "hostName": obj.get("hostName", ""),
                "processId": obj.get("processId", ""),
            }
            exe = obj.get("executable") or {}
            if isinstance(exe, dict):
                row["ExecutablePath"] = exe.get("path", "")
            row["Message"] = json.dumps(obj, sort_keys=True)[:2000]
            event = _event_from_row(scenario, path, line_no, row)
            if event:
                events.append(event)
    return events


def load_events() -> list[Event]:
    events: list[Event] = []
    for scenario, rels in SCENARIO_FILES.items():
        for rel in rels:
            path = ROOT / rel
            if not path.exists():
                continue
            if path.suffix.lower() == ".csv":
                events.extend(_read_csv_events(scenario, path))
            elif path.suffix.lower() == ".json":
                events.extend(_read_jsonl_events(scenario, path))
    events.sort(key=lambda e: (e.scenario, e.ts, e.pointer))
    return events


def _dt(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def _is_attack(scenario: str, ts: datetime) -> bool:
    for start, end in ATTACK_INTERVALS.get(scenario, []):
        if _dt(start) <= ts <= _dt(end):
            return True
    return False


def _window_floor(ts: datetime, minutes: int) -> datetime:
    discard = timedelta(
        minutes=ts.minute % minutes,
        seconds=ts.second,
        microseconds=ts.microsecond,
    )
    return ts - discard


def _first_steps(e: Event) -> list[str]:
    return [s for s in e.steps if s in {"INSTALL", "DOWNLOAD"}]


def _downstream_steps(e: Event) -> list[str]:
    return [s for s in e.steps if s in {"OUTBOUND_CONN", "AUTH", "EXFIL"}]


def _is_relevant_downstream(e: Event) -> bool:
    rx = CONTEXT_RX.get(e.scenario)
    return bool(rx and rx.search(e.text))


def _join_reason(a: Event, b: Event) -> str:
    if a.proc_guid and b.proc_guid and a.proc_guid == b.proc_guid:
        return "proc_guid"
    if a.uid and b.uid and a.uid == b.uid:
        return "uid"
    if a.pid and b.pid and a.pid == b.pid and a.process and b.process and a.process == b.process:
        return "pid_process"
    if a.host_key and b.host_key and a.host_key == b.host_key:
        return "host"
    if a.user and b.user and a.user == b.user and a.scenario == b.scenario:
        return "user"
    return "time_only"


def build_candidates(events: list[Event], *, chain_minutes: int, window_minutes: int) -> tuple[list[dict], list[dict]]:
    first_events = [e for e in events if _first_steps(e)]
    downstream = [e for e in events if _downstream_steps(e)]
    downstream_by_scenario: dict[str, list[Event]] = {}
    for e in downstream:
        downstream_by_scenario.setdefault(e.scenario, []).append(e)

    first_only_rows: list[dict] = []
    chain_rows: list[dict] = []

    for e in first_events:
        label = "attack" if _is_attack(e.scenario, e.ts) else "benign"
        row_base = {
            "scenario": e.scenario,
            "setting": "first_step_only",
            "label": label,
            "window_start": _window_floor(e.ts, window_minutes).isoformat(sep=" "),
            "event_time": e.ts.isoformat(sep=" "),
            "first_step": "|".join(_first_steps(e)),
            "downstream_step": "",
            "join_reason": "",
            "first_pointer": e.pointer,
            "downstream_pointer": "",
            "first_text": e.text,
            "downstream_text": "",
        }
        first_only_rows.append(row_base)

        best: tuple[Event, str] | None = None
        end = e.ts + timedelta(minutes=chain_minutes)
        for d in downstream_by_scenario.get(e.scenario, []):
            if d.ts <= e.ts:
                continue
            if d.ts > end:
                break
            if not _is_relevant_downstream(d):
                continue
            reason = _join_reason(e, d)
            if reason == "time_only":
                # Keep time-only only when no better join appears later. This
                # preserves cross-source chains where process keys are absent.
                if best is None:
                    best = (d, reason)
                continue
            best = (d, reason)
            break

        if best is None:
            continue

        d, reason = best
        chain_rows.append(
            {
                **row_base,
                "setting": "chain_context",
                "downstream_step": "|".join(_downstream_steps(d)),
                "join_reason": reason,
                "downstream_pointer": d.pointer,
                "downstream_text": d.text,
            }
        )

    return first_only_rows, chain_rows


def _summarize(rows: list[dict], *, setting: str) -> dict:
    by_label = {"benign": [], "attack": []}
    for r in rows:
        by_label.setdefault(r["label"], []).append(r)

    def uniq_windows(items: list[dict]) -> int:
        return len({(r["scenario"], r["window_start"]) for r in items})

    return {
        "setting": setting,
        "candidate_events_benign": len(by_label["benign"]),
        "candidate_events_attack": len(by_label["attack"]),
        "candidate_windows_benign": uniq_windows(by_label["benign"]),
        "candidate_windows_attack": uniq_windows(by_label["attack"]),
        "retained_attack_scenarios": len({r["scenario"] for r in by_label["attack"]}),
        "attack_scenarios": ",".join(sorted({r["scenario"] for r in by_label["attack"]})),
    }


def _scenario_summary(rows: list[dict], setting: str) -> list[dict]:
    out: list[dict] = []
    scenarios = sorted(SCENARIO_FILES)
    for sc in scenarios:
        sub = [r for r in rows if r["scenario"] == sc]
        for label in ["benign", "attack"]:
            items = [r for r in sub if r["label"] == label]
            out.append(
                {
                    "scenario": sc,
                    "setting": setting,
                    "label": label,
                    "candidate_events": len(items),
                    "candidate_windows": len({r["window_start"] for r in items}),
                    "join_reasons": ";".join(
                        f"{k}:{v}"
                        for k, v in sorted(
                            {jr: sum(1 for r in items if r["join_reason"] == jr) for jr in {r["join_reason"] for r in items if r["join_reason"]}}.items()
                        )
                    ),
                }
            )
    return out


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _pct_drop(first: int, chain: int) -> float | None:
    if first == 0:
        return None
    return 100.0 * (first - chain) / first


def main() -> None:
    ap = argparse.ArgumentParser(description="First-step-only vs chain-context candidate reduction.")
    ap.add_argument("--out-dir", default="ana/candidate_reduction")
    ap.add_argument("--chain-minutes", type=int, default=15)
    ap.add_argument("--window-minutes", type=int, default=5)
    args = ap.parse_args()

    events = load_events()
    first_rows, chain_rows = build_candidates(
        events,
        chain_minutes=args.chain_minutes,
        window_minutes=args.window_minutes,
    )

    first_summary = _summarize(first_rows, setting="first_step_only")
    chain_summary = _summarize(chain_rows, setting="chain_context")
    comparison = {
        "metric": "candidate_reduction",
        "chain_minutes": args.chain_minutes,
        "window_minutes": args.window_minutes,
        "first_step_only_benign_windows": first_summary["candidate_windows_benign"],
        "chain_context_benign_windows": chain_summary["candidate_windows_benign"],
        "benign_window_reduction_pct": _pct_drop(
            first_summary["candidate_windows_benign"],
            chain_summary["candidate_windows_benign"],
        ),
        "first_step_only_benign_events": first_summary["candidate_events_benign"],
        "chain_context_benign_events": chain_summary["candidate_events_benign"],
        "benign_event_reduction_pct": _pct_drop(
            first_summary["candidate_events_benign"],
            chain_summary["candidate_events_benign"],
        ),
        "first_step_only_attack_windows": first_summary["candidate_windows_attack"],
        "chain_context_attack_windows": chain_summary["candidate_windows_attack"],
        "first_step_only_retained_attack_scenarios": first_summary["retained_attack_scenarios"],
        "chain_context_retained_attack_scenarios": chain_summary["retained_attack_scenarios"],
    }

    out_dir = ROOT / args.out_dir
    _write_csv(out_dir / "summary.csv", [first_summary, chain_summary])
    _write_csv(out_dir / "comparison.csv", [comparison])
    _write_csv(
        out_dir / "scenario_summary.csv",
        _scenario_summary(first_rows, "first_step_only") + _scenario_summary(chain_rows, "chain_context"),
    )
    _write_csv(out_dir / "candidate_windows.csv", first_rows + chain_rows)

    samples = []
    for rows in [first_rows, chain_rows]:
        for label in ["benign", "attack"]:
            samples.extend([r for r in rows if r["label"] == label][:20])
    _write_csv(out_dir / "event_samples.csv", samples)

    readme = f"""# Candidate Reduction Analysis

This directory contains the first-step-only vs chain-context analysis used as a
false-positive proxy for rebuttal.

- `summary.csv`: aggregate candidate counts.
- `comparison.csv`: benign candidate-volume reduction and retained attack scenarios.
- `scenario_summary.csv`: per-scenario counts.
- `candidate_windows.csv`: candidate-level details.
- `event_samples.csv`: compact examples for manual sanity checks.

Definitions:

- First-step-only: any event tagged as INSTALL or DOWNLOAD.
- Chain-context: a first-step event followed within {args.chain_minutes} minutes by
  a scenario-relevant downstream OUTBOUND_CONN/AUTH/EXFIL context, with best-effort
  join reason recorded where available. This filters ordinary DNS, update, IMDS,
  and browser background noise from the downstream context.
- Attack/benign labels are scenario-level time windows derived from README attack
  timelines. This is a candidate-volume analysis, not detector accuracy.
"""
    (out_dir / "README.md").write_text(readme, encoding="utf-8")

    print(f"loaded_step_events={len(events)}")
    print(f"first_step_candidates={len(first_rows)}")
    print(f"chain_context_candidates={len(chain_rows)}")
    print(f"wrote={out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
