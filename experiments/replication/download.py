"""Fetch the benchmarks and the paper's results."""
import hashlib
import json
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


def _safe_extract_zip(archive: Path, dst: Path):
    with zipfile.ZipFile(archive) as f:
        for name in f.namelist():
            if name.startswith("/") or ".." in Path(name).parts:
                raise SystemExit(f"refusing to extract {name!r} from {archive}")
        dst.mkdir(parents=True, exist_ok=True)
        f.extractall(dst)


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
    _safe_extract_zip(z, root)


BENCHMARK_FETCHERS = {"cats": cats, "njr": njr, "xcorpus": xcorpus}


def _record_files() -> dict:
    """name -> (download url, md5) for the files of the Zenodo record."""
    if not settings.ZENODO_RECORD:
        raise SystemExit("The Zenodo record is not set yet: set ZENODO_RECORD in replication/settings.py "
                         "or export CGRIZZ_ZENODO_RECORD=<record id>.")
    # versions/latest accepts the concept record id (all versions) or the id of one version
    api = f"https://zenodo.org/api/records/{settings.ZENODO_RECORD}/versions/latest"
    with urllib.request.urlopen(api) as r:
        files = json.load(r)["files"]
    return {f["key"]: (f["links"]["self"], f["checksum"].split(":", 1)[-1]) for f in files}


def results():
    """The paper's results (cgrizz_results.zip from the Zenodo record) into data/paper_results."""
    files = _record_files()
    if settings.RESULTS_ARCHIVE not in files:
        raise SystemExit(f"{settings.RESULTS_ARCHIVE} is not in Zenodo record {settings.ZENODO_RECORD}")
    if (settings.RESULTS / "tools").is_dir() and any(settings.RESULTS.glob("results_*_*")):
        print(f"ok    {settings.RESULTS}")
        return
    url, md5 = files[settings.RESULTS_ARCHIVE]
    z = _fetch(url, settings.DATA / "downloads" / settings.RESULTS_ARCHIVE, md5)
    tmp = settings.RESULTS.parent / (settings.RESULTS.name + ".unzip")
    print(f"unzip {z} -> {settings.RESULTS}")
    _safe_extract_zip(z, tmp)
    settings.RESULTS.parent.mkdir(parents=True, exist_ok=True)
    (tmp / settings.RESULTS_ARCHIVE_ROOT).rename(settings.RESULTS)
    tmp.rmdir()
