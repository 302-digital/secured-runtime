#!/usr/bin/env python3
"""Сводка по паре образов: размер, пользователь, шелл, уязвимости Trivy. Пишет markdown в stdout."""
import json
import subprocess
import sys


def sh(*args, check=True):
    return subprocess.run(args, capture_output=True, text=True, check=check)


def inspect(ref):
    d = json.loads(sh("docker", "image", "inspect", ref).stdout)[0]
    return d["Size"], d["Config"].get("User") or "root (не задан)", (d.get("Created") or "")[:10]


def has_shell(ref):
    r = sh("docker", "run", "--rm", "--entrypoint", "/bin/sh", ref, "-c", "true", check=False)
    return r.returncode == 0


def vulns(ref):
    out = sh("trivy", "image", "--image-src", "docker", "--scanners", "vuln",
             "--format", "json", "--quiet", ref).stdout
    doc = json.loads(out)
    os_ = (doc.get("Metadata") or {}).get("OS") or {}
    os_name = f"{os_.get('Family', '?')} {os_.get('Name', '')}".strip() if os_ else "не определена"
    res = doc.get("Results") or []
    sev = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    fixable_hc = 0
    total = 0
    for r in res:
        for v in r.get("Vulnerabilities") or []:
            total += 1
            s = v.get("Severity", "UNKNOWN")
            if s in sev:
                sev[s] += 1
            if s in ("HIGH", "CRITICAL") and v.get("FixedVersion"):
                fixable_hc += 1
    return sev, fixable_hc, total, os_name


def row(label, ref):
    size, user, created = inspect(ref)
    sev, fixable, total, os_name = vulns(ref)
    return (f"| {label} | `{ref}` | {created} | {os_name} | {size / 1e6:.1f} МБ | {user} | "
            f"{'да' if has_shell(ref) else 'нет'} | {sev['CRITICAL']} | {sev['HIGH']} | "
            f"{fixable} | {sev['MEDIUM']} | {sev['LOW']} |")


def main():
    pairs = [p.split("=", 1) for p in sys.argv[1:]]  # метка=образ
    print("| Образ | Ссылка | Собран | ОС по Trivy | Размер | Пользователь | Шелл | CRIT | HIGH | HIGH+CRIT с фиксом | MED | LOW |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for label, ref in pairs:
        print(row(label, ref))


main()
