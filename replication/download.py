"""Fetch benchmarks, the archived paper inputs and the archived paper results."""
import hashlib
import json
import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path

from . import settings
from .workspace import clone_at


def _fetch(url: str, dst: Path, md5: str = None):
    if dst.exists() and (md5 is None or _md5(dst) == md5):
        print(f"ok    {dst} (already downloaded)")
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".part")
    print(f"get   {url}\n   -> {dst}")
    with urllib.request.urlopen(url) as r, open(tmp, "wb") as f:
        total, done, step = int(r.headers.get("Content-Length") or 0), 0, 1 << 20
        while chunk := r.read(step):
            f.write(chunk)
            done += len(chunk)
            if total and done % (256 * step) < step:
                print(f"      {done / total:6.1%} of {total / 2**30:.2f} GiB", flush=True)
    if md5 and _md5(tmp) != md5:
        raise SystemExit(f"checksum mismatch for {url} (expected md5 {md5}); delete {tmp} and retry")
    tmp.rename(dst)
    return dst


def _md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_extract_tar(archive: Path, dst: Path):
    dst = dst.resolve()
    with tarfile.open(archive) as t:
        for m in t.getmembers():
            target = (dst / m.name).resolve()
            if not str(target).startswith(str(dst)) or m.issym() or m.islnk():
                raise SystemExit(f"refusing to extract {m.name!r} from {archive}")
        t.extractall(dst)


def cats():
    clone_at(settings.CATS_REPO, settings.CATS_COMMIT, settings.BENCHMARKS / "cats")


def xcorpus():
    clone_at(settings.XCORPUS_REPO, settings.XCORPUS_COMMIT, settings.BENCHMARKS / "xcorpus")


def njr():
    root = settings.BENCHMARKS / "njr"
    if (root / "june2020_dataset").is_dir():
        print(f"ok    {root / 'june2020_dataset'}")
        return
    z = _fetch(settings.NJR_URL, settings.DATA / "downloads" / "njr-1_dataset.zip", settings.NJR_MD5)
    print(f"unzip {z} -> {root}")
    root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z) as f:
        for name in f.namelist():
            if name.startswith("/") or ".." in Path(name).parts:
                raise SystemExit(f"refusing to extract {name!r}")
        f.extractall(root)


BENCHMARK_FETCHERS = {"cats": cats, "njr": njr, "xcorpus": xcorpus}


def _record_files() -> dict:
    """name -> (download url, md5) for the files of the Zenodo record."""
    if not settings.ZENODO_RECORD:
        raise SystemExit("The Zenodo record is not set yet: set ZENODO_RECORD in replication/settings.py "
                         "or export CGRIZZ_ZENODO_RECORD=<record id>.")
    api = f"https://zenodo.org/api/records/{settings.ZENODO_RECORD}"
    with urllib.request.urlopen(api) as r:
        files = json.load(r)["files"]
    return {f["key"]: (f["links"]["self"], f["checksum"].split(":", 1)[-1]) for f in files}


def _get_and_extract(name: str, url: str, md5: str, dst: Path):
    a = _fetch(url, settings.DATA / "downloads" / name, md5)
    print(f"untar {a} -> {dst}")
    dst.mkdir(parents=True, exist_ok=True)
    _safe_extract_tar(a, dst)


def inputs():
    """programs/ and input_data/ exactly as the paper runs used them (into the repo root)."""
    files = _record_files()
    if settings.INPUTS_ARCHIVE not in files:
        raise SystemExit(f"{settings.INPUTS_ARCHIVE} is not in Zenodo record {settings.ZENODO_RECORD}")
    _get_and_extract(settings.INPUTS_ARCHIVE, *files[settings.INPUTS_ARCHIVE], settings.REPO)


def results(only=None):
    """Every other archive of the record (results_<tool>_<bench>, rebuttal, ...) into data/paper_results.
    only: archive name prefixes to fetch, e.g. ["results_"] for just the RQ tables."""
    for name, (url, md5) in sorted(_record_files().items()):
        if name == settings.INPUTS_ARCHIVE or not name.endswith(".tar.gz"):
            continue
        if only and not any(name.startswith(o) for o in only):
            continue
        _get_and_extract(name, url, md5, settings.RESULTS)
