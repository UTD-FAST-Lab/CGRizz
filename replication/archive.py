"""Build the two archives that go to Zenodo.

inputs:  programs/ + input_data/ for every program the given configs reference.
results: a results root (results_<tool>_<bench>/, rebuttal/, ...) where every copy of an
         SA tool (annotated_sa_tool/, merged full-warning tools, ...) is replaced by
         <dir>.diff, a unified diff against the pristine tool in tools/<tool> at the pinned
         commit. Those copies are ~1.3 GB each and differ from upstream in a few lines.
         `replicate.py restore-tools` turns the diffs back into directories.
"""
import io
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

from . import configs, settings

# files that identify the root of an SA tool checkout
TOOL_MARKERS = {
    "wala": ["com.ibm.wala.core", "build.gradle"],
    "opal": ["OPAL", "build.sbt"],
    "soot": ["src/main/java/soot", "pom.xml"],
}
BUILD_DIRS = ["target", "build", ".gradle", ".bsp", ".idea", ".git", ".metals", ".bloop"]


def tool_of(d: Path):
    for tool, marks in TOOL_MARKERS.items():
        if all((d / m).exists() for m in marks):
            return tool
    return None


def tool_diff(pristine: Path, copy: Path) -> bytes:
    cmd = ["diff", "-ruN"]
    for b in BUILD_DIRS:
        cmd += ["-x", b]
    cmd += [".", str(copy.resolve())]
    out = subprocess.run(cmd, cwd=pristine, capture_output=True)
    if out.returncode > 1:
        raise RuntimeError(f"diff failed for {copy}: {out.stderr.decode()[:500]}")
    # make the +++ paths relative so `patch -p1` applies inside a fresh copy
    return out.stdout.replace(str(copy.resolve()).encode() + b"/", b"./")


def package_inputs(config_files, out: Path):
    analyses = configs.load(config_files)
    paths = set()
    for a in analyses:
        paths.add((settings.CGRIZZ / a["target_program"]).resolve())
        paths.add((settings.CGRIZZ / a["boundaries_file"]).resolve())
    missing = [p for p in paths if not p.exists()]
    if missing:
        raise SystemExit(f"{len(missing)} referenced path(s) missing, e.g. {missing[0]}; run setup first")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w:gz") as t:
        for p in sorted(paths):
            t.add(p, arcname=str(p.relative_to(settings.REPO)))
    print(f"wrote {out} ({out.stat().st_size / 2**20:.1f} MiB, {len(analyses)} analyses)")


def package_results(src: Path, out: Path, include):
    """Tar src/<include...> into out, replacing SA tool copies by diffs."""
    pristine = {t: settings.TOOLS / t for t in TOOL_MARKERS}
    for t, p in pristine.items():
        if not p.is_dir():
            raise SystemExit(f"{p} missing: run `replicate.py setup --tools-only` first (diffs are taken against it)")
    out.parent.mkdir(parents=True, exist_ok=True)
    n_tools = 0
    with tarfile.open(out, "w:gz") as t:
        for top in include:
            root = src / top
            for dirpath, dirnames, filenames in os.walk(root):
                d = Path(dirpath)
                tool = tool_of(d)
                if tool:
                    data = tool_diff(pristine[tool], d)
                    info = tarfile.TarInfo(str(d.relative_to(src)) + f".{tool}.diff")
                    info.size = len(data)
                    t.addfile(info, io.BytesIO(data))
                    n_tools += 1
                    dirnames[:] = []
                    continue
                dirnames[:] = [x for x in dirnames if x not in BUILD_DIRS]
                # keep every directory, empty ones included: the RQ scripts count boundary dirs
                t.add(d, arcname=str(d.relative_to(src)), recursive=False)
                for f in filenames:
                    fp = d / f
                    if fp.is_symlink():
                        continue
                    t.add(fp, arcname=str(fp.relative_to(src)), recursive=False)
            print(f"added {top}", flush=True)
    print(f"wrote {out} ({out.stat().st_size / 2**30:.2f} GiB; {n_tools} tool copies stored as diffs)")


def restore_tools(root: Path):
    """Recreate every <dir>.<tool>.diff under root as a patched copy of tools/<tool>."""
    for diff in sorted(root.rglob("*.diff")):
        parts = diff.name.rsplit(".", 2)
        if len(parts) != 3 or parts[1] not in TOOL_MARKERS:
            continue
        dst = diff.with_name(parts[0])
        if dst.exists():
            continue
        shutil.copytree(settings.TOOLS / parts[1], dst, ignore=shutil.ignore_patterns(".git"))
        if diff.stat().st_size:
            subprocess.run(["patch", "-s", "-p1", "-i", str(diff.resolve())], cwd=dst, check=True)
        print(f"restored {dst}")
