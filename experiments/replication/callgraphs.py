"""Static call graphs, dynamic call graphs and boundaries with JCG (in Docker).

For each program of a benchmark:
  <program_dir>/dyncg/<p>/Dynamic/Dynamic/cg.json      dynamic call graph (JCG agent)
  <program_dir>/staticcg/<p>/<TOOL>/<ALGO>/cg.json     static call graph of the SA tool
  <program_dir>/boundary/<TOOL>/<ALGO>/boundaries.json edges in the dynamic CG the static CG misses

Failures are appended to <benchmark root>/missed_projects.txt as "<program>,<step>"
and skipped on later runs unless --retry-failed is given.
"""
import os
import re
import subprocess
from pathlib import Path

from . import settings
from .benchmarks import Benchmark


def run(cmd, check=True):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=check)


def build_image(commit: str = settings.JCG_BOUNDARY_COMMIT, tag: str = settings.JCG_BOUNDARY_IMAGE):
    ctx = settings.JCG_DOCKERFILE.parent
    run(["docker", "build", f"--tag={tag}",
         "--build-arg", f"UID={os.getuid()}", "--build-arg", f"GID={os.getgid()}",
         "--build-arg", f"JCG_COMMIT_ID={commit}",
         "-f", settings.JCG_DOCKERFILE, ctx])


def _container(kind: str, p: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", f"cgrizz_{kind}_{p}")[:120]


def _docker(name, image, mounts, args):
    run(["docker", "rm", "-f", name], check=False)
    cmd = ["docker", "run", "--rm", "--name", name]
    for src, dst, ro in mounts:
        cmd += ["--mount", f"type=bind,source={src},target={dst}" + (",readonly" if ro else "")]
    return run(cmd + [image] + args, check=False).returncode


class Runner:
    def __init__(self, bench: Benchmark, image=settings.JCG_BOUNDARY_IMAGE,
                 static_timeout=settings.STATIC_TIMEOUT, dynamic_timeout=settings.DYNAMIC_TIMEOUT,
                 memory=settings.JVM_MEMORY, retry_failed=False):
        self.b, self.image, self.memory = bench, image, memory
        self.static_timeout, self.dynamic_timeout = static_timeout, dynamic_timeout
        self.retry_failed = retry_failed
        self.missed_file = bench.root / "missed_projects.txt"
        self.missed = set()
        if self.missed_file.exists():
            self.missed = {l.strip() for l in self.missed_file.read_text().splitlines() if "," in l}

    # ── bookkeeping ──
    def _record(self, p, step):
        entry = f"{p},{step}"
        if entry not in self.missed:
            self.missed.add(entry)
            with open(self.missed_file, "a") as f:
                f.write(entry + "\n")

    def _failed_before(self, p, steps):
        return not self.retry_failed and any(f"{p},{s}" in self.missed for s in steps)

    @staticmethod
    def _ok(f: Path):
        return f.exists() and f.stat().st_size > 0

    # ── paths ──
    def dyn_cg(self, p):
        return self.b.program_dir(p) / "dyncg" / p / "Dynamic" / "Dynamic" / "cg.json"

    def static_cg(self, p, tool, algo):
        return self.b.program_dir(p) / "staticcg" / p / tool / algo / "cg.json"

    def _evaluation(self, p, out_dir, adapter, algo, timeout):
        self.b.prepare(p)
        out_dir.mkdir(parents=True, exist_ok=True)
        mounts = [(self.b.jar_dir(p), "/repo", True),
                  (self.b.jcg_conf(p), f"/jcg-conf/{p}.conf", True),
                  (out_dir, "/out", False)]
        return _docker(_container(adapter, p), self.image, mounts,
                       [timeout, self.memory, "runMain", "Evaluation", "--input", "/jcg-conf/",
                        "--output", "/out", "--adapter", adapter, "--algorithm-prefix", algo,
                        "--project-prefix", p, "--debug"])

    # ── steps ──
    def dynamic(self, p):
        f = self.dyn_cg(p)
        if self._ok(f):
            return True
        if self._failed_before(p, ["dynamic"]):
            return False
        self._evaluation(p, self.b.program_dir(p) / "dyncg", "Dynamic", "Dynamic", self.dynamic_timeout)
        if not self._ok(f):
            self._record(p, "dynamic")
        return self._ok(f)

    def static(self, p, tool, algo):
        f = self.static_cg(p, tool, algo)
        if self._ok(f):
            return True
        step = f"static-{tool}-{algo}"
        if self._failed_before(p, [step]):
            return False
        self._evaluation(p, self.b.program_dir(p) / "staticcg", tool, algo, self.static_timeout)
        if not self._ok(f):
            self._record(p, step)
        return self._ok(f)

    def boundary(self, p, tool, algo):
        out = self.b.boundaries_file(p, tool, algo)
        if out.exists():
            return True
        step = f"boundary-{tool}-{algo}"
        if self._failed_before(p, [step]):
            return False
        if not (self.dynamic(p) and self.static(p, tool, algo)):
            return False
        out.parent.mkdir(parents=True, exist_ok=True)
        mounts = [(self.dyn_cg(p).parent, "/dynamiccg", True),
                  (self.static_cg(p, tool, algo).parent, "/staticcg", True),
                  (out.parent, "/output", False)]
        _docker(_container(f"boundary_{tool}", p), self.image, mounts,
                [self.static_timeout, self.memory, "runMain", "CompareCGs",
                 "--input1", "/staticcg/cg.json", "--input2", "/dynamiccg/cg.json",
                 "--mainClass", self.b.main_class(p), "--output", "/output",
                 "--showPrecisionRecall", "all", "--showBoundaries", "--nonStrict"])
        if not out.exists():
            self._record(p, step)
        return out.exists()
