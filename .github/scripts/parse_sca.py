#!/usr/bin/env python3
"""Parse Trivy + pip-audit JSON outputs and generate SCA summary."""

import json
import argparse
from collections import defaultdict

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "UNKNOWN": 4}

def parse_trivy(filepath: str) -> list:
    vulns = []
    try:
        with open(filepath) as f:
            data = json.load(f)
        results = data.get("Results", [])
        for result in results:
            for v in result.get("Vulnerabilities", []):
                vulns.append({
                    "id": v.get("VulnerabilityID", "N/A"),
                    "pkg": v.get("PkgName", "N/A"),
                    "version": v.get("InstalledVersion", "N/A"),
                    "fixed": v.get("FixedVersion", "N/A"),
                    "severity": v.get("Severity", "UNKNOWN").upper(),
                    "title": v.get("Title", v.get("Description", ""))[:100],
                    "source": "trivy",
                })
    except Exception as e:
        print(f"[parse_sca] Could not parse Trivy: {e}")
    return vulns

def parse_pip_audit(filepath: str) -> list:
    vulns = []
    try:
        with open(filepath) as f:
            data = json.load(f)
        for dep in data.get("dependencies", []):
            for vuln in dep.get("vulns", []):
                vulns.append({
                    "id": vuln.get("id", "N/A"),
                    "pkg": dep.get("name", "N/A"),
                    "version": dep.get("version", "N/A"),
                    "fixed": ", ".join(vuln.get("fix_versions", [])) or "N/A",
                    "severity": "HIGH",  # pip-audit doesn't always give severity
                    "title": vuln.get("description", "")[:100],
                    "source": "pip-audit",
                })
    except Exception as e:
        print(f"[parse_sca] Could not parse pip-audit: {e}")
    return vulns

def generate_summary(trivy_file: str, pip_audit_file: str, output_file: str):
    trivy_vulns = parse_trivy(trivy_file)
    pip_vulns = parse_pip_audit(pip_audit_file)
    all_vulns = trivy_vulns + pip_vulns

    all_vulns.sort(key=lambda v: SEVERITY_ORDER.get(v["severity"], 99))

    severity_counts = defaultdict(int)
    for v in all_vulns:
        severity_counts[v["severity"]] += 1

    lines = []
    lines.append("=" * 60)
    lines.append("  SCA (Software Composition Analysis) SUMMARY")
    lines.append("=" * 60)
    lines.append(f"  Total Vulnerabilities : {len(all_vulns)}")
    lines.append(f"  🔴 CRITICAL           : {severity_counts.get('CRITICAL', 0)}")
    lines.append(f"  🟠 HIGH               : {severity_counts.get('HIGH', 0)}")
    lines.append(f"  🟡 MEDIUM             : {severity_counts.get('MEDIUM', 0)}")
    lines.append(f"  🟢 LOW                : {severity_counts.get('LOW', 0)}")
    lines.append(f"  Sources: Trivy ({len(trivy_vulns)}) | pip-audit ({len(pip_vulns)})")
    lines.append("=" * 60)

    if all_vulns:
        lines.append("\n📋 TOP VULNERABILITIES:\n")
        for v in all_vulns[:20]:
            icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(v["severity"], "⚪")
            lines.append(f"{icon} [{v['severity']}] {v['id']}")
            lines.append(f"   Package : {v['pkg']} @ {v['version']}")
            lines.append(f"   Fix     : {v['fixed']}")
            lines.append(f"   Detail  : {v['title']}")
            lines.append(f"   Source  : {v['source']}")
            lines.append("")
        if len(all_vulns) > 20:
            lines.append(f"  ... and {len(all_vulns) - 20} more (see full JSON reports)")
    else:
        lines.append("\n✅ No dependency vulnerabilities found!\n")

    summary = "\n".join(lines)
    print(summary)
    with open(output_file, "w") as f:
        f.write(summary)
    print(f"[parse_sca] Summary written to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trivy", required=True)
    parser.add_argument("--pip-audit", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    generate_summary(args.trivy, args.pip_audit, args.output)
