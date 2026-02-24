#!/usr/bin/env python3
"""Parse Semgrep JSON output and generate a human-readable summary."""

import json
import argparse
from collections import defaultdict

SEVERITY_EMOJI = {
    "ERROR": "🔴",
    "WARNING": "🟡",
    "INFO": "🔵",
}

def parse_semgrep(input_file: str, output_file: str):
    try:
        with open(input_file, "r") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"[parse_semgrep] Could not read {input_file}: {e}")
        return

    results = data.get("results", [])
    errors = data.get("errors", [])

    severity_counts = defaultdict(int)
    by_rule = defaultdict(list)

    for finding in results:
        severity = finding.get("extra", {}).get("severity", "INFO").upper()
        rule_id = finding.get("check_id", "unknown")
        path = finding.get("path", "unknown")
        line = finding.get("start", {}).get("line", "?")
        message = finding.get("extra", {}).get("message", "No message")

        severity_counts[severity] += 1
        by_rule[rule_id].append({
            "path": path,
            "line": line,
            "message": message,
            "severity": severity,
        })

    lines = []
    lines.append("=" * 60)
    lines.append("  SEMGREP SAST SCAN SUMMARY")
    lines.append("=" * 60)
    lines.append(f"  Total Findings : {len(results)}")
    lines.append(f"  🔴 ERROR        : {severity_counts.get('ERROR', 0)}")
    lines.append(f"  🟡 WARNING      : {severity_counts.get('WARNING', 0)}")
    lines.append(f"  🔵 INFO         : {severity_counts.get('INFO', 0)}")
    lines.append(f"  Scan Errors    : {len(errors)}")
    lines.append("=" * 60)

    if results:
        lines.append("\n📋 FINDINGS BY RULE:\n")
        for rule_id, findings in sorted(by_rule.items()):
            emoji = SEVERITY_EMOJI.get(findings[0]["severity"], "⚪")
            lines.append(f"{emoji} Rule: {rule_id}  ({len(findings)} occurrences)")
            for f in findings[:5]:  # Show max 5 per rule
                lines.append(f"    📁 {f['path']}:{f['line']}")
                lines.append(f"       {f['message'][:100]}")
            if len(findings) > 5:
                lines.append(f"    ... and {len(findings) - 5} more")
            lines.append("")
    else:
        lines.append("\n✅ No findings detected by Semgrep!\n")

    summary = "\n".join(lines)
    print(summary)

    with open(output_file, "w") as f:
        f.write(summary)

    print(f"\n[parse_semgrep] Summary written to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    parse_semgrep(args.input, args.output)
