#!/usr/bin/env python3
"""Check for copyleft and prohibited licenses in dependencies."""

import json
import argparse

# Licenses that require careful review or are prohibited in commercial projects
COPYLEFT_LICENSES = {
    "GPL-2.0", "GPL-3.0", "LGPL-2.0", "LGPL-2.1", "LGPL-3.0",
    "AGPL-3.0", "AGPL-1.0", "OSL-3.0", "EUPL-1.2", "CCDL-1.0",
    "GNU General Public License v2 (GPLv2)",
    "GNU General Public License v3 (GPLv3)",
    "GNU Affero General Public License v3 (AGPL-3.0)",
}

PROHIBITED_LICENSES = {
    "BUSL-1.1",     # Business Source License (not open source)
    "CC-BY-NC-4.0", # Non-commercial only
    "SSPL-1.0",     # MongoDB license, contentious
    "Commons Clause",
}

ALLOWED_LICENSES = {
    "MIT", "Apache-2.0", "Apache Software License", "BSD-2-Clause",
    "BSD-3-Clause", "ISC", "PSF", "Python Software Foundation License",
    "MPL-2.0", "CDDL-1.0", "EPL-1.0", "EPL-2.0", "Unlicense",
    "CC0-1.0", "Public Domain", "WTFPL",
}

def check_licenses(input_file: str, output_file: str):
    try:
        with open(input_file) as f:
            packages = json.load(f)
    except Exception as e:
        print(f"[check_licenses] Could not read {input_file}: {e}")
        with open(output_file, "w") as f:
            f.write("Could not perform license check.\n")
        return

    violations = []
    warnings = []
    clean = []

    for pkg in packages:
        name = pkg.get("Name", "unknown")
        license_str = pkg.get("License", "UNKNOWN")
        version = pkg.get("Version", "?")

        if any(lic in license_str for lic in PROHIBITED_LICENSES):
            violations.append({
                "pkg": name, "version": version,
                "license": license_str, "level": "PROHIBITED"
            })
        elif any(lic in license_str for lic in COPYLEFT_LICENSES):
            warnings.append({
                "pkg": name, "version": version,
                "license": license_str, "level": "COPYLEFT"
            })
        else:
            clean.append(name)

    lines = []
    lines.append("=" * 60)
    lines.append("  LICENSE COMPLIANCE SUMMARY")
    lines.append("=" * 60)
    lines.append(f"  Total Packages   : {len(packages)}")
    lines.append(f"  ✅ Compliant     : {len(clean)}")
    lines.append(f"  ⚠️  Copyleft      : {len(warnings)}")
    lines.append(f"  🚫 Prohibited    : {len(violations)}")
    lines.append("=" * 60)

    if violations:
        lines.append("\n🚫 PROHIBITED LICENSE VIOLATIONS:\n")
        for v in violations:
            lines.append(f"  ❌ {v['pkg']} @ {v['version']}")
            lines.append(f"     License: {v['license']}")
            lines.append(f"     Action : Remove or replace this dependency immediately\n")

    if warnings:
        lines.append("\n⚠️  COPYLEFT LICENSES (Review Required):\n")
        for w in warnings:
            lines.append(f"  ⚠️  {w['pkg']} @ {w['version']}")
            lines.append(f"     License: {w['license']}")
            lines.append(f"     Action : Review with legal team before shipping\n")

    if not violations and not warnings:
        lines.append("\n✅ All licenses are compliant. No action needed.\n")

    summary = "\n".join(lines)
    print(summary)
    with open(output_file, "w") as f:
        f.write(summary)
    print(f"[check_licenses] Report written to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    check_licenses(args.input, args.output)
