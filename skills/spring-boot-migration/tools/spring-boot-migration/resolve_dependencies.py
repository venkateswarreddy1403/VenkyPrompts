#!/usr/bin/env python3
"""Opt-in effective Maven/Gradle dependency inspection for Spring Boot migrations."""
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

SECRET = re.compile(r"(?i)((?:password|passwd|secret|token|api[_-]?key)\s*[:=]\s*)([^\s,;]+)")
def clean(value):
    return SECRET.sub(r"\1[REDACTED]", value)

def execute(command, root, timeout):
    start = time.monotonic()
    try:
        p = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout, shell=False)
        return {"command": command, "exit_code": p.returncode, "timed_out": False,
                "seconds": round(time.monotonic()-start, 2), "output": clean(p.stdout[-100000:])}
    except subprocess.TimeoutExpired as e:
        output = e.stdout or ""
        if isinstance(output, bytes): output = output.decode("utf-8", "replace")
        return {"command": command, "exit_code": None, "timed_out": True,
                "seconds": round(time.monotonic()-start, 2), "output": clean(str(output)[-100000:])}
    except OSError as e:
        return {"command": command, "exit_code": None, "timed_out": False,
                "seconds": round(time.monotonic()-start, 2), "output": "Could not start: " + str(e)}

def discover(root, selected):
    has_maven = (root / "pom.xml").is_file()
    has_gradle = any((root / x).is_file() for x in ("settings.gradle", "settings.gradle.kts", "build.gradle", "build.gradle.kts"))
    if selected == "auto":
        if has_maven and has_gradle: raise ValueError("Both Maven and Gradle detected; select --build-tool.")
        if not has_maven and not has_gradle: raise ValueError("No root Maven or Gradle build file found.")
        selected = "maven" if has_maven else "gradle"
    if selected == "maven":
        if not has_maven: raise ValueError("No root pom.xml found.")
        wrapper = root / ("mvnw.cmd" if os.name == "nt" else "mvnw")
        exe = str(wrapper) if wrapper.is_file() else shutil.which("mvn")
    else:
        if not has_gradle: raise ValueError("No root Gradle build file found.")
        wrapper = root / ("gradlew.bat" if os.name == "nt" else "gradlew")
        exe = str(wrapper) if wrapper.is_file() else shutil.which("gradle")
    if not exe: raise ValueError(selected + " wrapper/executable not found.")
    return selected, [exe]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path("."))
    ap.add_argument("--build-tool", choices=("auto", "maven", "gradle"), default="auto")
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--execute", action="store_true", help="Explicitly allow execution of build scripts/plugins.")
    a = ap.parse_args()
    if not a.execute: ap.error("Pass --execute after reviewing and trusting the build scripts/plugins.")
    if a.timeout < 1: ap.error("--timeout must be positive.")
    root, out = a.repo.resolve(), a.output_dir.resolve()
    if not root.is_dir(): ap.error("--repo must be a directory.")
    try: tool, base = discover(root, a.build_tool)
    except ValueError as e: print("error: " + str(e), file=sys.stderr); return 2
    out.mkdir(parents=True, exist_ok=True)
    results, artifacts = [], []
    if tool == "maven":
        pom, tree = out / "maven-effective-pom.xml", out / "maven-dependency-tree.txt"
        results.append(execute(base + ["-B", "-ntp", "help:effective-pom", "-Doutput=" + str(pom)], root, a.timeout))
        results.append(execute(base + ["-B", "-ntp", "org.apache.maven.plugins:maven-dependency-plugin:3.8.1:tree", "-Dverbose", "-DoutputFile=" + str(tree)], root, a.timeout))
        for p in (pom, tree):
            if p.is_file():
                value = p.read_text(encoding="utf-8", errors="replace")
                value = re.sub(r"(?is)(<(?:\w+:)?(?:password|secret|token|apiKey)[^>]*>).*?(</(?:\w+:)?(?:password|secret|token|apiKey)>)", r"\1[REDACTED]\2", value)
                p.write_text(clean(value), encoding="utf-8")
                artifacts.append({"file": p.name, "bytes": p.stat().st_size})
        scope = "Maven effective POM and verbose dependency tree"
    else:
        projects = execute(base + ["-q", "projects"], root, a.timeout)
        results.append(projects)
        project_paths = [":"]
        if projects["exit_code"] == 0:
            for line in projects["output"].splitlines():
                m = re.match(r"^\s*(?:[+|\\-]+\s*)?Project '(:[^']*)'\s*$", line)
                if m and m.group(1) != ":": project_paths.append(m.group(1))
        for path in project_paths:
            for config in ("runtimeClasspath", "compileClasspath", "testRuntimeClasspath"):
                task = (path if path != ":" else "") + ":dependencies"
                results.append(execute(base + ["-q", task, "--configuration", config], root, a.timeout))
        results.append(execute(base + ["-q", "buildEnvironment"], root, a.timeout))
        scope = "Gradle project list, dependency reports per project, and build environment"
    report = {"schemaVersion": 1, "tool": tool, "repository": str(root),
              "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "scope": scope, "results": results, "artifacts": artifacts,
              "limitations": [
                  "Dependency resolution success is not proof of source, runtime, API, data, security, or deployment compatibility.",
                  "Gradle output is textual; custom configurations may need additional reports.",
                  "Maven profiles and Gradle properties can change resolution; repeat with CI/production-equivalent options.",
                  "Build scripts and plugins execute code; run only in a trusted isolated checkout. This tool does not sandbox them.",
                  "No source files are edited and no tests, startup, or migration changes are performed."
              ]}
    (out / "effective-dependencies.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Effective dependency resolution", "", "Build tool: " + tool,
             "Successful commands: " + str(sum(x["exit_code"] == 0 for x in results)) + "/" + str(len(results)),
             "", "## Commands", ""]
    for r in results:
        lines += ["### " + " ".join(r["command"]), "", "Exit code: " + str(r["exit_code"]),
                  "Timed out: " + str(r["timed_out"]), "", "Output:", "", r["output"][-10000:], ""]
    lines += ["## Limitations", ""] + ["- " + x for x in report["limitations"]]
    (out / "effective-dependencies.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote dependency reports to " + str(out))
    return 0 if all(x["exit_code"] == 0 for x in results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
