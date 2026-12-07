"""Where each benchmark keeps its programs, and how JCG and CGRizz see them.

Every benchmark is reduced to the same few questions:
  program_dir(p)  directory that receives staticcg/, dyncg/ and boundary/
  jar_dir(p)      directory mounted as /repo in the JCG container
  jcg_conf(p)     JCG project file (created on demand)
  main_class(p)   entry point
  source_dir(p)   Java sources the agents read (None if the benchmark has none)
  install(p, dst) copy what CGRizz needs into programs/<bench>/<p>/ and return
                  the program_jar_path that goes into the pipeline config
"""
import json
import shutil
from pathlib import Path

from . import settings


def _write_conf(path: Path, name: str, main: str, jars: list):
    conf = {
        "name": name,
        "target": f"/repo/{jars[0]}",
        "java": 8,
        "main": main,
        "jvm_args": ["-Djava.library.path=/repo/"],
        "cp": [{"path": f"/repo/{j}"} for j in jars],
    }
    path.write_text(json.dumps(conf, indent=4))


def _copy_tree(src: Path, dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


class Benchmark:
    name = ""

    def __init__(self, root: Path = None):
        self.root = root or settings.BENCHMARKS / self.name

    def available(self) -> bool:
        return self.programs_root().is_dir()

    def programs_root(self) -> Path:
        raise NotImplementedError

    def programs(self) -> list:
        return sorted(p.name for p in self.programs_root().iterdir() if p.is_dir())

    def program_dir(self, p: str) -> Path:
        return self.programs_root() / p

    def boundaries_file(self, p: str, tool: str, algo: str) -> Path:
        return self.program_dir(p) / "boundary" / tool / algo / "boundaries.json"

    def jcg_conf(self, p: str) -> Path:
        return self.program_dir(p) / "jcg.conf"

    def main_class(self, p: str) -> str:
        return json.loads(self.jcg_conf(p).read_text())["main"]


class Cats(Benchmark):
    """UTD-FAST-Lab/CATS-Microbenchmark: programs/<P>/{<P>.jar, jcg.conf} (committed),
    sources in benchmarks/<category>/<P>/src."""
    name = "cats"

    def programs_root(self):
        return self.root / "programs"

    def jar_dir(self, p):
        return self.program_dir(p)

    def prepare(self, p):
        if not self.jcg_conf(p).exists():
            raise FileNotFoundError(f"{self.jcg_conf(p)} missing (it is part of the CATS repository)")

    def source_dir(self, p):
        hits = sorted(self.root.glob(f"benchmarks/**/{p}/src"))
        return hits[0] if hits else None

    def install(self, p, dst):
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.program_dir(p) / f"{p}.jar", dst / f"{p}.jar")
        if self.source_dir(p):
            _copy_tree(self.source_dir(p), dst / "src")
        return f"{p}.jar"


class Njr(Benchmark):
    """NJR-1 (Zenodo 8015477): june2020_dataset/<P>/{jarfile/<P>.jar, src/, info/mainclassname}."""
    name = "njr"

    def programs_root(self):
        return self.root / "june2020_dataset"

    def jar_dir(self, p):
        return self.program_dir(p) / "jarfile"

    def main_class(self, p):
        return (self.program_dir(p) / "info" / "mainclassname").read_text().strip()

    def prepare(self, p):
        _write_conf(self.jcg_conf(p), p, self.main_class(p), [f"{p}.jar"])

    def source_dir(self, p):
        s = self.program_dir(p) / "src"
        return s if s.is_dir() else None

    def install(self, p, dst):
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.jar_dir(p) / f"{p}.jar", dst / f"{p}.jar")
        if self.source_dir(p):
            _copy_tree(self.source_dir(p), dst / "src")
        return f"{p}.jar"


class XCorpus(Benchmark):
    """UTD-FAST-Lab/xcorpus_recall_benchmark: projects/<P>/super.jar with the generated
    JUnit entry point EntryPoint_builtinTest; junit/hamcrest jars in tools/.
    Sources, if present, are taken from projects/<P>/src."""
    name = "xcorpus"
    MAIN = "EntryPoint_builtinTest"
    LIBS = ["hamcrest-core-1.3.jar", "junit-4.12.jar"]

    def programs_root(self):
        return self.root / "projects"

    def programs(self):
        return [p for p in super().programs() if p != "test"]  # scratch project, not part of XCorpus

    def jar_dir(self, p):
        return self.program_dir(p) / "temp"

    def main_class(self, p):
        return self.MAIN

    def prepare(self, p):
        temp = self.jar_dir(p)
        temp.mkdir(exist_ok=True)
        shutil.copy2(self.program_dir(p) / "super.jar", temp / "super.jar")
        for lib in self.LIBS:
            shutil.copy2(self.root / "tools" / lib, temp / lib)
        _write_conf(self.jcg_conf(p), p, self.MAIN, ["super.jar"] + self.LIBS)

    def source_dir(self, p):
        s = self.program_dir(p) / "src"
        return s if s.is_dir() else None

    def install(self, p, dst):
        dst.mkdir(parents=True, exist_ok=True)
        if not self.jar_dir(p).is_dir():
            self.prepare(p)
        shutil.copy2(self.program_dir(p) / "super.jar", dst / "super.jar")
        _copy_tree(self.jar_dir(p), dst / "temp")
        if self.source_dir(p):
            _copy_tree(self.source_dir(p), dst / "src")
        return "temp"


class Local(Benchmark):
    """Your own programs: data/benchmarks/<name>/<P>/ with
         jcg.conf   JCG project file; jars are referenced as /repo/<file>.jar
         *.jar      the program and its dependencies (mounted as /repo)
         src/       Java sources (optional, but the agents reason much better with them)
    """
    JAR_DIR = "jars"

    def __init__(self, name: str, root: Path = None):
        self.name = name
        super().__init__(root)

    def programs_root(self):
        return self.root

    def jar_dir(self, p):
        return self.program_dir(p)

    def prepare(self, p):
        if not self.jcg_conf(p).exists():
            raise FileNotFoundError(f"{self.jcg_conf(p)} missing: write one (see README, 'Your own programs')")

    def source_dir(self, p):
        s = self.program_dir(p) / "src"
        return s if s.is_dir() else None

    def install(self, p, dst):
        jars = dst / self.JAR_DIR
        jars.mkdir(parents=True, exist_ok=True)
        for j in self.program_dir(p).glob("*.jar"):
            shutil.copy2(j, jars / j.name)
        if self.source_dir(p):
            _copy_tree(self.source_dir(p), dst / "src")
        return self.JAR_DIR


BENCHMARKS = {b.name: b for b in (Cats, Njr, XCorpus)}


def get(name: str, root: Path = None) -> Benchmark:
    """One of the paper's benchmarks, or any directory data/benchmarks/<name>/ of your own programs."""
    if name in BENCHMARKS:
        return BENCHMARKS[name](root)
    local = Local(name, root)
    if not local.root.is_dir():
        raise SystemExit(f"unknown benchmark {name!r}: use {', '.join(BENCHMARKS)}, "
                         f"or put your programs under {local.root}/<program>/")
    return local
