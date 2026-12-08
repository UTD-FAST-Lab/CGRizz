# CGRizz runner image

A container with everything CGRizz and the experiments need on the host: Java 8 (Temurin
8u342, at the path the agents expect), Maven 3.6.3, Python 3.10 with `claude-agent-sdk`
(which bundles the Claude Code CLI) and the paper scripts' packages, and the Docker CLI.

CGRizz starts its JCG containers itself. The runner uses the host's Docker through its socket,
so those containers run next to it on the host, not inside it. Two consequences, both
handled by [run.sh](run.sh):

- The host resolves bind mounts, so the repository is mounted at the same absolute path as on
  the host.
- The container runs as your user (and the Docker socket's group), so the files it writes
  are yours.

## Build

```bash
docker build -t cgrizz experiments/docker
```

## Run

From anywhere in the repository:

```bash
experiments/docker/run.sh                                   # shell in the repository root
experiments/docker/run.sh python experiments/replicate.py check
```

The commands in the [main README](../../README.md) and the [experiments README](../README.md)
then work unchanged inside the container, e.g. the quick start's `docker` commands and
`cd CGRizz && python pipeline_orchestrator.py ...`.

`run.sh` also mounts:

| Host | Why |
|---|---|
| `/var/run/docker.sock` | to start the JCG containers |
| `~/.claude`, `~/.claude.json` (if present) | a Claude Code login; alternatively export `ANTHROPIC_API_KEY`, which is passed through |
| `~/.m2` | Maven cache for the test cases the agents build |
| `$CGRIZZ_DATA`, `$CGRIZZ_RESULTS` (if set) | data or results outside the repository |

Set `CGRIZZ_IMAGE` to use another image name.

## The JCG images

CGRizz runs two more images: `jcg_image_test_case` ([CGRizz/jcg/Dockerfile](../../CGRizz/jcg/Dockerfile))
and `jcg_image_annotation` ([CGRizz/jcg/TC.Dockerfile](../../CGRizz/jcg/TC.Dockerfile)). It
builds them on first use and reuses them afterwards (`CGRIZZ_REBUILD_IMAGES=1` forces a
rebuild). They run as the user they were built for, which must be you, because they write
into your folders. `run.sh` warns if it isn't. To build them for your user:

```bash
docker build -t jcg_image_test_case  --build-arg UID=$(id -u) --build-arg GID=$(id -g) CGRizz/jcg
docker build -t jcg_image_annotation --build-arg UID=$(id -u) --build-arg GID=$(id -g) -f CGRizz/jcg/TC.Dockerfile CGRizz/jcg
```

