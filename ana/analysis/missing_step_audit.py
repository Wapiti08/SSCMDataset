from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence


MISSING_ANCHORS = [
    ("SC1", "DOWNLOAD"),
    ("SC1", "OUTBOUND_CONN"),
    ("SC1", "EXFIL"),
    ("SC2", "OUTBOUND_CONN"),
    ("SC3", "DOWNLOAD"),
    ("SC3", "EXFIL"),
    ("SC4", "EXFIL"),
    ("SC5", "DOWNLOAD"),
    ("SC5", "OUTBOUND_CONN"),
    ("SC5", "EXFIL"),
    ("SC6", "DOWNLOAD"),
    ("SC6", "OUTBOUND_CONN"),
    ("SC6", "EXFIL"),
    ("SC7", "DOWNLOAD"),
]


VICTIM_LOG_GLOBS = {
    "SC1": ["sanidata/sc1/windows/*.csv"],
    "SC2": ["sanidata/sc2/azure_events.csv"],
    "SC3": [
        "sanidata/sc3/*.csv",
        "sanidata/sc3/*.log",
        "sanidata/sc3/eve.json",
    ],
    "SC4": [
        "sanidata/sc4/*.csv",
        "sanidata/sc4/*.log",
        "sanidata/sc4/eve.json",
    ],
    "SC5": ["sanidata/sc5/azure_events.csv"],
    "SC6": ["sanidata/sc6/victim/*"],
    "SC7": [
        "sanidata/sc7/*.csv",
        "sanidata/sc7/*.log",
        "sanidata/sc7/eve.json",
        "sanidata/sc7/tracee-events.json",
    ],
}


SCENARIO_TERMS = {
    "SC1": ["colorsapi", "largeimage", "steg", "python3", "python.exe", "20.93.23.234"],
    "SC2": ["pystallerer", "runtime.exe", "bitsadmin", "win32.vbs", "win64.vbs", "20.93.23.234"],
    "SC3": ["olymptrade", "server.js", "ftp", "2121", "50000", "50001", "50002", "50003", "50004", "50005", "20.93.23.234"],
    "SC4": ["audit-ejs", "audit-vue", "server.js", "443", "20.93.23.234"],
    "SC5": ["ampglobalusa5setup", "x_trader", "stub32i", "c:\\tt", "metatrader", "mql5", "ampfutures"],
    "SC6": ["downstream_consume", "setup.py", "artifact/downstream", "8081", "20.93.23.234"],
    "SC7": ["m-model", "model.py", "docker run", "prediction", "8081", "20.93.23.234"],
}


ANCHOR_PATTERNS = {
    "DOWNLOAD": [
        r"\bdownload(?:ed|ing)?\b",
        r"\bbitsadmin\b",
        r"\binvoke-webrequest\b",
        r"\binvoke-restmethod\b",
        r"\bcurl\b",
        r"\bwget\b",
        r"https?://",
        r"\bdl/runtime\b",
        r"\bresponse_body_len\b",
        r"\bresp_bytes\b",
        r"\bfiles\b",
        r"\bmime_type\b",
        r"\bresp_filenames\b",
        r"\bampglobalusa5setup\.exe\b",
        r"\.exe\b",
        r"\.zip\b",
    ],
    "OUTBOUND_CONN": [
        r"\bconn\b",
        r"\bhttp\b",
        r"\bssl\b",
        r"\btls\b",
        r"\bdns\b",
        r"\bDestinationIp\b",
        r"\bDestinationPort\b",
        r"\bRemoteIp\b",
        r"\bRemotePort\b",
        r"\boutbound\b",
        r"\bconnect(?:ion)?\b",
    ],
    "EXFIL": [
        r"\bexfil(?:trat(?:e|ion))?\b",
        r"\bupload(?:ed|ing)?\b",
        r"\bpost\b",
        r"\bput\b",
        r"\bftp\b",
        r"\bscp\b",
        r"\bsftp\b",
        r"\brsync\b",
        r"\bBytesSent\b",
        r"\borig_bytes\b",
        r"\bresp_bytes\b",
        r"\b8081\b",
        r"\b2121\b",
        r"\b5000[0-5]\b",
        r"\bmultipart/form-data\b",
    ],
}


JOIN_HINTS = [
    "uid",
    "process",
    "processname",
    "command",
    "commandline",
    "computer",
    "machine",
    "host",
    "hostname",
    "user",
    "username",
    "account",
    "pid",
    "processid",
    "connectionid",
    "id.orig_h",
    "id.resp_h",
    "sourceip",
    "destinationip",
    "src_ip",
    "dst_ip",
    "containerid",
    "processentityid",
    "session",
]


SKIP_NAME_PATTERNS = [
    "attack_navigator",
    "payload_ttp",
    ".parquet",
    ".ds_store",
]


@dataclass
class Evidence:
    scenario: str
    anchor: str
    path: Path
    line_no: int
    score: int
    joinable: bool
    matched_terms: List[str]
    snippet: str

    def pointer(self, root: Path) -> str:
        return f"{self.path.relative_to(root)}:{self.line_no}"


def _clean_line(s: str, max_len: int = 420) -> str:
    s = re.sub(r"\s+", " ", s.replace("\x1d", " ")).strip()
    if len(s) > max_len:
        return s[: max_len - 3] + "..."
    return s


def _contains_any(patterns: Sequence[re.Pattern], text: str) -> bool:
    return any(p.search(text) for p in patterns)


def _victim_files(root: Path, scenario: str) -> List[Path]:
    files: List[Path] = []
    for glob_pat in VICTIM_LOG_GLOBS[scenario]:
        files.extend(root.glob(glob_pat))
    out = []
    for p in files:
        if not p.is_file():
            continue
        low = p.name.lower()
        if any(x in low for x in SKIP_NAME_PATTERNS):
            continue
        if "/attacker/" in p.as_posix():
            continue
        out.append(p)
    return sorted(set(out))


def _header_for(path: Path) -> str:
    try:
        with path.open("r", errors="ignore", newline="") as f:
            return f.readline()
    except Exception:
        return ""


def _joinable_from_text(path: Path, header: str, line: str) -> bool:
    text = f"{path.name} {header} {line}".lower()
    return any(h in text for h in JOIN_HINTS)


def _line_score(
    *,
    scenario: str,
    anchor: str,
    scenario_terms: Sequence[str],
    anchor_patterns: Sequence[re.Pattern],
    line_lower: str,
    path_lower: str,
) -> tuple[int, List[str]]:
    score = 0
    matched: List[str] = []

    for term in scenario_terms:
        t = term.lower()
        if t and t in line_lower:
            matched.append(term)
            if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", t):
                score += 7
            elif re.fullmatch(r"\d{2,5}", t):
                score += 2
            else:
                score += 4

    if _anchor_gate(scenario, anchor, line_lower, path_lower) and _contains_any(anchor_patterns, line_lower):
        matched.append("anchor_pattern")
        score += 4

    # Network/file logs with scenario IoCs are often the only raw evidence for
    # missing DOWNLOAD/EXFIL anchors, so give them enough weight to surface.
    if any(x in path_lower for x in ["zeek_", "conn", "http", "files", "ssl", "eve", "azure_conn"]):
        if any(term.lower() in line_lower for term in scenario_terms):
            score += 2

    return score, matched


def _anchor_gate(scenario: str, anchor: str, line_lower: str, path_lower: str) -> bool:
    """Keep the triage evidence aligned with the missing anchor semantics."""
    has_attack_ip = "20.93.23.234" in line_lower
    is_network_file = any(
        x in path_lower
        for x in ["zeek_conn", "zeek_http", "zeek_files", "zeek_ssl", "eve.json", "azure_conn"]
    )
    is_azure_conn = "azure_conn" in path_lower
    is_network_event = (
        is_network_file
        or "network connection detected" in line_lower
        or "destinationip" in line_lower
        or "remoteip" in line_lower
        or "sourceip" in line_lower
        or "initiated" in line_lower
    )

    if anchor == "DOWNLOAD":
        explicit = any(
            x in line_lower
            for x in [
                "download",
                "downloads",
                "bitsadmin",
                "invoke-webrequest",
                "invoke-restmethod",
                "curl ",
                "wget ",
                "crdownload",
                "zone.identifier",
                "dl/runtime",
                "ampglobalusa5setup.exe",
            ]
        )
        zeek_file_download = is_network_file and has_attack_ip and any(
            x in line_lower for x in ["files,", "http,", "response_body_len", "resp_bytes", "mime_type", "text/plain"]
        )
        sc1_volume_proxy = scenario == "SC1" and is_azure_conn and has_attack_ip
        return explicit or zeek_file_download or sc1_volume_proxy

    if anchor == "OUTBOUND_CONN":
        if scenario == "SC5":
            # SC5 has clear installer-download evidence but no attack C2 IOC in the
            # ground truth; do not reuse installer file events as outbound evidence.
            return is_network_event and ("destinationip" in line_lower or "remoteip" in line_lower)
        return is_network_event and (has_attack_ip or "outbound" in line_lower or "initiated" in line_lower)

    if anchor == "EXFIL":
        explicit_transfer = any(
            x in line_lower
            for x in [
                "exfil",
                "upload",
                "multipart/form-data",
                "method: post",
                " method post",
                ",post,",
                " method put",
                ",put,",
                "bytessent",
                "orig_bytes",
                "resp_bytes",
            ]
        )
        known_exfil_port = any(x in line_lower for x in ["8081", "2121", "50000", "50001", "50002", "50003", "50004", "50005"])
        sc1_volume_proxy = scenario == "SC1" and is_azure_conn and has_attack_ip
        sc4_tls_proxy = scenario == "SC4" and is_network_file and has_attack_ip and "443" in line_lower
        return (has_attack_ip and (explicit_transfer or known_exfil_port)) or sc1_volume_proxy or sc4_tls_proxy

    return True


def collect_evidence(
    root: Path,
    scenario: str,
    anchor: str,
    *,
    max_per_file: int = 80,
    max_total: int = 80,
) -> List[Evidence]:
    scenario_terms = SCENARIO_TERMS.get(scenario, [])
    anchor_patterns = [re.compile(p, re.IGNORECASE) for p in ANCHOR_PATTERNS[anchor]]
    evidence: List[Evidence] = []

    for path in _victim_files(root, scenario):
        header = _header_for(path)
        path_lower = path.as_posix().lower()
        per_file = 0
        try:
            with path.open("r", errors="ignore", newline="") as f:
                for line_no, line in enumerate(f, start=1):
                    if line_no == 1 and path.suffix.lower() == ".csv":
                        continue
                    line_lower = line.lower()
                    if not _anchor_gate(scenario, anchor, line_lower, path_lower):
                        continue
                    score, matched = _line_score(
                        scenario=scenario,
                        anchor=anchor,
                        scenario_terms=scenario_terms,
                        anchor_patterns=anchor_patterns,
                        line_lower=line_lower,
                        path_lower=path_lower,
                    )

                    # Avoid surfacing generic anchor hits with no scenario IOC.
                    has_scenario_ioc = any(t.lower() in line_lower for t in scenario_terms)
                    if score < 6 or not has_scenario_ioc:
                        continue

                    evidence.append(
                        Evidence(
                            scenario=scenario,
                            anchor=anchor,
                            path=path,
                            line_no=line_no,
                            score=score,
                            joinable=_joinable_from_text(path, header, line),
                            matched_terms=sorted(set(matched)),
                            snippet=_clean_line(line),
                        )
                    )
                    per_file += 1
                    if per_file >= max_per_file:
                        break
        except UnicodeDecodeError:
            continue

    evidence.sort(key=lambda e: (-e.score, e.path.as_posix(), e.line_no))
    return evidence[:max_total]


def _explicit_transfer(evidence: Sequence[Evidence], anchor: str) -> bool:
    if not evidence:
        return False
    if anchor == "DOWNLOAD":
        pats = [r"\bbitsadmin\b", r"\bcurl\b", r"\bwget\b", r"\bdownload\b", r"\bdl/runtime\b", r"\bampglobalusa5setup\.exe\b"]
    elif anchor == "EXFIL":
        pats = [r"\bupload\b", r"\bexfil\b", r"\bpost\b", r"\bput\b", r"\bftp\b", r"\b8081\b", r"\b2121\b", r"\b5000[0-5]\b"]
    else:
        pats = [r"\bconn\b", r"\bhttp\b", r"\bssl\b", r"\bdestinationip\b", r"\bremoteip\b"]
    rx = re.compile("|".join(pats), re.IGNORECASE)
    return any(rx.search(e.snippet) for e in evidence[:12])


def classify_prelim(evidence: Sequence[Evidence], anchor: str) -> tuple[str, str, str]:
    if not evidence:
        return "no", "no", "A. Evidence absent"

    joinable = any(e.joinable for e in evidence)
    raw_evidence = "yes" if len(evidence) >= 2 else "partial"

    if not joinable:
        return raw_evidence, "no", "B. Present but non-joinable"

    if anchor == "EXFIL" and not _explicit_transfer(evidence, anchor):
        return raw_evidence, "yes", "D. Semantic ambiguity"

    return raw_evidence, "yes", "C. Conservative-rule miss"


def _write_csv(path: Path, rows: Iterable[dict], fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _write_markdown(path: Path, audit_rows: Sequence[dict], summary_rows: Sequence[dict]) -> None:
    lines = [
        "# Missing-Step Audit",
        "",
        "This audit covers the 14 missing DOWNLOAD/OUTBOUND_CONN/EXFIL anchors reported for the multi-source setting.",
        "Only defender-visible victim-side telemetry is scanned; attacker-side logs and ATT&CK navigator JSON files are excluded.",
        "",
        "The `prelim_*` columns are a triage aid. Use `manual_cause` and `manual_notes` after human verification as the paper/rebuttal source of truth.",
        "",
        "## Cause Summary",
        "",
        "| Cause | Count |",
        "|---|---:|",
    ]
    for row in summary_rows:
        lines.append(f"| {row['prelim_cause']} | {row['count']} |")

    lines.extend(
        [
            "",
            "## Audit Table",
            "",
            "| Scenario | Missing anchor | Raw-log evidence | Joinable | Preliminary cause | Evidence pointers |",
            "|---|---|---|---|---|---|",
        ]
    )
    for row in audit_rows:
        pointers = str(row["evidence_pointers"]).replace("|", "\\|")
        lines.append(
            f"| {row['scenario']} | {row['missing_anchor']} | {row['prelim_raw_log_evidence']} | "
            f"{row['prelim_joinable']} | {row['prelim_cause']} | {pointers} |"
        )
    path.write_text("\n".join(lines) + "\n")


def run(root: Path, out_dir: Path) -> None:
    audit_rows: List[dict] = []
    evidence_rows: List[dict] = []

    for scenario, anchor in MISSING_ANCHORS:
        ev = collect_evidence(root, scenario, anchor)
        raw_ev, joinable, cause = classify_prelim(ev, anchor)

        pointers = "; ".join(e.pointer(root) for e in ev[:8])
        sources = "; ".join(sorted({e.path.relative_to(root).as_posix() for e in ev[:12]}))
        matched_terms = "; ".join(sorted({t for e in ev[:12] for t in e.matched_terms}))

        audit_rows.append(
            {
                "scenario": scenario,
                "missing_anchor": anchor,
                "prelim_raw_log_evidence": raw_ev,
                "prelim_joinable": joinable,
                "prelim_cause": cause,
                "evidence_count": len(ev),
                "evidence_sources": sources,
                "matched_terms": matched_terms,
                "evidence_pointers": pointers,
                "manual_raw_log_evidence": "",
                "manual_joinable": "",
                "manual_cause": "",
                "manual_notes": "",
            }
        )

        for rank, e in enumerate(ev[:20], start=1):
            evidence_rows.append(
                {
                    "scenario": scenario,
                    "missing_anchor": anchor,
                    "rank": rank,
                    "score": e.score,
                    "joinable_hint": "yes" if e.joinable else "no",
                    "path": e.path.relative_to(root).as_posix(),
                    "line": e.line_no,
                    "matched_terms": "; ".join(e.matched_terms),
                    "snippet": e.snippet,
                }
            )

    counts = {}
    for row in audit_rows:
        counts[row["prelim_cause"]] = counts.get(row["prelim_cause"], 0) + 1
    summary_rows = [{"prelim_cause": k, "count": counts[k]} for k in sorted(counts)]

    _write_csv(
        out_dir / "audit_table.csv",
        audit_rows,
        [
            "scenario",
            "missing_anchor",
            "prelim_raw_log_evidence",
            "prelim_joinable",
            "prelim_cause",
            "evidence_count",
            "evidence_sources",
            "matched_terms",
            "evidence_pointers",
            "manual_raw_log_evidence",
            "manual_joinable",
            "manual_cause",
            "manual_notes",
        ],
    )
    _write_csv(
        out_dir / "evidence_candidates.csv",
        evidence_rows,
        [
            "scenario",
            "missing_anchor",
            "rank",
            "score",
            "joinable_hint",
            "path",
            "line",
            "matched_terms",
            "snippet",
        ],
    )
    _write_csv(out_dir / "prelim_cause_summary.csv", summary_rows, ["prelim_cause", "count"])
    _write_markdown(out_dir / "README.md", audit_rows, summary_rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a manual missing-step audit packet.")
    parser.add_argument("--root", default=".", help="Repository root")
    parser.add_argument("--out-dir", default="ana/missing_step_audit", help="Output directory")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out_dir).resolve()
    run(root, out_dir)
    print(f"Wrote missing-step audit files to {out_dir.relative_to(root)}")


if __name__ == "__main__":
    main()
