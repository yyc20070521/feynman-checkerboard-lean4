#!/usr/bin/env python3
"""Run the strict project build and kernel-dependency audits on the current sources."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tomllib


ROOT = Path(__file__).resolve().parent
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
REQUIRED = {
    "FeynmanCheckerboard.main_sign_and_nonzero",
    "FeynmanCheckerboard.main_sign_pattern",
    "FeynmanCheckerboard.main_negative_pattern",
    "FeynmanCheckerboard.counterexample_d_zero",
    "FeynmanCheckerboard.quadratic_upper",
    "FeynmanCheckerboard.quadratic_lower",
    "FeynmanCheckerboard.sharp_position",
    "FeynmanCheckerboard.odd_limit",
    "FeynmanCheckerboard.even_limit",
}


def source_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.lean") if ".lake" not in p.parts)


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def erase_comments_and_strings(text: str) -> str:
    """Keep line positions while removing nested Lean comments and string literals."""
    result: list[str] = []
    i = 0
    depth = 0
    string = False
    while i < len(text):
        if depth:
            if text.startswith("/-", i):
                depth += 1
                result.extend("  ")
                i += 2
            elif text.startswith("-/", i):
                depth -= 1
                result.extend("  ")
                i += 2
            else:
                result.append("\n" if text[i] == "\n" else " ")
                i += 1
        elif string:
            if text[i] == "\\" and i + 1 < len(text):
                result.extend("  ")
                i += 2
            else:
                if text[i] == '"':
                    string = False
                result.append("\n" if text[i] == "\n" else " ")
                i += 1
        elif text.startswith("/-", i):
            depth = 1
            result.extend("  ")
            i += 2
        elif text.startswith("--", i):
            j = text.find("\n", i)
            if j < 0:
                j = len(text)
            result.extend(" " * (j - i))
            i = j
        elif text[i] == '"':
            string = True
            result.append(" ")
            i += 1
        else:
            result.append(text[i])
            i += 1
    return "".join(result)


def source_audit(files: list[Path]) -> dict:
    forbidden = re.compile(r"\b(?:sorry|admit|axiom|constant|unsafe)\b")
    findings = []
    modules = {".".join(p.relative_to(ROOT).with_suffix("").parts): p for p in files}
    imports: dict[str, set[str]] = {}
    for name, p in modules.items():
        body = erase_comments_and_strings(p.read_text())
        for m in forbidden.finditer(body):
            findings.append({"file": str(p.relative_to(ROOT)),
                             "line": body.count("\n", 0, m.start()) + 1,
                             "token": m.group()})
        imports[name] = set(re.findall(r"(?m)^\s*(?:public\s+)?import\s+([\w.]+)", body))
    config = tomllib.loads((ROOT / "lakefile.toml").read_text())
    targets = set(config["defaultTargets"])
    seeds = [r for lib in config["lean_lib"] if lib["name"] in targets
             for r in lib.get("roots", [lib["name"]])]
    reached = set()
    queue = list(seeds)
    while queue:
        name = queue.pop()
        if name in reached or name not in modules:
            continue
        reached.add(name)
        queue.extend(imports[name])
    uncovered = sorted(set(modules) - reached)
    expected = json.loads((ROOT / "verification/original_core_sha256.json").read_text())
    original = {name: {"expected": sha, "actual": digest(ROOT / name),
                       "unchanged": digest(ROOT / name) == sha}
                for name, sha in expected.items()}
    return {"lean_file_count": len(files), "forbidden_tokens": findings,
            "default_build_uncovered_modules": uncovered,
            "original_core_files": original,
            "pass": not findings and not uncovered and all(v["unchanged"] for v in original.values())}


def run_command(lake: str, args: list[str], log_name: str, env: dict) -> dict:
    start = datetime.now(timezone.utc).isoformat()
    tick = time.monotonic()
    with (ROOT / log_name).open("w", encoding="utf-8") as log:
        process = subprocess.run([lake, *args], cwd=ROOT, env=env,
                                 stdout=log, stderr=subprocess.STDOUT)
    output = (ROOT / log_name).read_text()
    diagnostics = re.findall(r"(?im)^.*?\b(?:warning|error):.*$", output)
    result = {"command": "lake " + " ".join(args), "started_utc": start,
              "elapsed_seconds": round(time.monotonic() - tick, 3),
              "exit_code": process.returncode, "log": log_name,
              "diagnostics": diagnostics, "log_sha256": digest(ROOT / log_name)}
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean", action="store_true",
                        help="Remove only this project's .lake/build before rebuilding.")
    parser.add_argument("--lake", default=shutil.which("lake"))
    options = parser.parse_args()
    if not options.lake:
        parser.error("lake is not available on PATH; supply --lake /absolute/path/to/lake")
    lake = str(Path(options.lake).absolute())
    env = dict(os.environ)
    env["PATH"] = str(Path(lake).parent) + os.pathsep + env.get("PATH", "")
    files = source_files()
    report = {"status": "RUNNING", "started_utc": datetime.now(timezone.utc).isoformat(),
              "clean_project_build": options.clean, "source_audit": source_audit(files),
              "lean_version": subprocess.check_output([lake, "env", "lean", "--version"],
                                                      cwd=ROOT, env=env, text=True).strip(),
              "commands": []}
    manifest = json.loads((ROOT / "lake-manifest.json").read_text())
    report["mathlib_revision"] = next(p["rev"] for p in manifest["packages"] if p["name"] == "mathlib")
    if not report["source_audit"]["pass"]:
        report["status"] = "FAIL"
    else:
        if options.clean:
            shutil.rmtree(ROOT / ".lake/build", ignore_errors=True)
        for args, log in [(["build"], "build.log"),
                          (["env", "lean", "-DwarningAsError=true", "Audit.lean"], "audit.log"),
                          (["env", "lean", "-DwarningAsError=true", "OptimalityAudit.lean"],
                           "optimality-audit.log")]:
            result = run_command(lake, args, log, env)
            report["commands"].append(result)
            if result["exit_code"] or result["diagnostics"]:
                report["status"] = "FAIL"
                break
        if report["status"] != "FAIL":
            audits = {}
            for log in ["audit.log", "optimality-audit.log"]:
                for name, raw in re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]",
                                            (ROOT / log).read_text(), re.S):
                    axioms = [a.strip() for a in raw.split(",") if a.strip()]
                    audits[name] = axioms
            report["axiom_audit"] = audits
            report["missing_required_audits"] = sorted(REQUIRED - set(audits))
            report["unexpected_axioms"] = {name: sorted(set(a) - ALLOWED_AXIOMS)
                                             for name, a in audits.items()
                                             if set(a) - ALLOWED_AXIOMS}
            report["status"] = "PASS" if not report["missing_required_audits"] and not report["unexpected_axioms"] else "FAIL"
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in files}
    (ROOT / "SHA256SUMS").write_text("".join(f"{sha}  {name}\n" for name, sha in hashes.items()))
    report["lean_source_sha256"] = hashes
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (ROOT / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "lean_files": len(files),
                      "report": str(ROOT / "verification.json")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
