"""Fill the workspace CGRizz reads: tools/, programs/, input_data/ (all relative to the repo root)."""
import importlib.util
import os
import shutil
import subprocess
from pathlib import Path

from . import benchmarks, configs, settings
from .callgraphs import run


def _git(*args, cwd=None, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True)


def clone_at(repo: str, commit: str, dst: Path):
    """Clone repo into dst and check out commit; leave an existing checkout at that commit alone."""
    if (dst / ".git").exists():
        head = _git("rev-parse", "HEAD", cwd=dst).stdout.strip()
        dirty = _git("status", "--porcelain", "--untracked-files=no", cwd=dst).stdout.strip()
        if head == commit and not dirty:
            print(f"ok    {dst} @ {commit[:10]}")
            return
        raise SystemExit(f"{dst} is at {head[:10]}{' with local changes' if dirty else ''}, expected {commit[:10]}. "
                         f"CGRizz copies this tree for every annotation, so it must be pristine: "
                         f"move it away and re-run setup.")
    if dst.exists():
        raise SystemExit(f"{dst} exists but is not a git checkout; move it away and re-run setup")
    dst.parent.mkdir(parents=True, exist_ok=True)
    print(f"clone {repo} @ {commit[:10]} -> {dst}")
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")   # fail instead of asking for credentials
    if subprocess.run(["git", "clone", "--quiet", repo, str(dst)], env=env).returncode != 0:
        raise SystemExit(f"could not clone {repo}. If the repository is private or was moved, "
                         f"use the archived inputs instead: python replicate.py download --inputs")
    if _git("checkout", "--quiet", commit, cwd=dst, check=False).returncode != 0:
        raise SystemExit(f"{repo} has no commit {commit}; the pinned version is in replication/settings.py")


def setup_tools():
    for name, (repo, commit) in settings.SA_TOOLS.items():
        clone_at(repo, commit, settings.TOOLS / name)


def install_programs(config_files, overwrite=False):
    """Copy every program and boundaries file the configs reference from data/benchmarks/."""
    analyses = configs.load(config_files)
    done, missing = set(), []
    for a in analyses:
        bench = benchmarks.get(configs.bench_of(a))
        p = a["program_name"]
        b_src = bench.boundaries_file(p, a["sa_tool_name"], a["sa_algorithm"])
        b_dst = settings.CGRIZZ / a["boundaries_file"]
        prog_dst = settings.CGRIZZ / a["target_program"]
        jar_dst = settings.CGRIZZ / a["program_jar_path"]

        if (bench.name, p) not in done:
            done.add((bench.name, p))
            if jar_dst.exists() and not overwrite:
                pass
            elif not bench.program_dir(p).is_dir():
                missing.append(f"program {bench.name}/{p}")
            else:
                bench.install(p, prog_dst)
                print(f"program  {bench.name}/{p}")

        if b_dst.exists() and not overwrite:
            continue
        if not b_src.exists():
            missing.append(f"boundaries {bench.name}/{p}/{a['sa_tool_name']}/{a['sa_algorithm']}")
            continue
        b_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(b_src, b_dst)
    if missing:
        print(f"\n{len(missing)} item(s) not found under {settings.BENCHMARKS}:")
        for m in missing[:20]:
            print("  -", m)
        print("Run `replicate.py download` (and `replicate.py callgraphs` for boundaries), "
              "or `replicate.py download --inputs` for the archived paper inputs.")
    return not missing


def build_images():
    """Pre-build the two images CGRizz uses (otherwise built on first use)."""
    jcg = settings.CGRIZZ / "jcg"
    for tag, dockerfile in [("jcg_image_test_case", "Dockerfile"), ("jcg_image_annotation", "TC.Dockerfile")]:
        run(["docker", "build", f"--tag={tag}", "--build-arg", f"UID={os.getuid()}",
             "--build-arg", f"GID={os.getgid()}", "-f", jcg / dockerfile, jcg])


def check_prerequisites() -> bool:
    ok = True
    for exe, why in [("docker", "JCG, test-case analysis and annotated tools run in containers"),
                     ("java", "agents compile and run test cases"),
                     ("mvn", "agents build test cases and instrumentation agents"),
                     ("git", "tools and benchmarks are cloned")]:
        found = shutil.which(exe)
        print(f"{'ok  ' if found else 'MISSING'} {exe:7s} {found or '- ' + why}")
        ok &= bool(found)
    sdk = importlib.util.find_spec("claude_agent_sdk") is not None
    print(f"{'ok  ' if sdk else 'MISSING'} claude-agent-sdk {'' if sdk else '- pip install -r CGRizz/requirements.txt'}")
    ok &= sdk
    if shutil.which("java"):
        v = subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()
        print(f"     java: {v[0] if v else '?'}")
    return ok
