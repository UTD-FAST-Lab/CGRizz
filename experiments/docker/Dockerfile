# CGRizz runner: the host-side environment CGRizz and the experiments need.
# CGRizz starts its JCG containers through the host's Docker (socket mounted by run.sh),
# so this image only holds the CLI tools, not a Docker daemon.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl git gnupg maven python3 python3-pip python-is-python3 unzip \
    && rm -rf /var/lib/apt/lists/*

# Docker CLI and buildx plugin (no daemon)
RUN install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu jammy stable" \
       > /etc/apt/sources.list.d/docker.list \
    && apt-get update && apt-get install -y --no-install-recommends docker-ce-cli docker-buildx-plugin \
    && rm -rf /var/lib/apt/lists/*

# Java 8 as in the paper's runs (Temurin 8u342); the agents' instructions refer to this path
RUN curl -fsSL https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u342-b07/OpenJDK8U-jdk_x64_linux_hotspot_8u342b07.tar.gz \
       | tar -xz -C /opt \
    && test -x /opt/jdk8u342-b07/bin/java
ENV JAVA_HOME=/opt/jdk8u342-b07
ENV PATH=/opt/jdk8u342-b07/bin:$PATH

# Python packages: CGRizz/requirements.txt (claude-agent-sdk, which bundles the Claude Code CLI)
# and experiments/requirements.txt (the paper scripts). Keep in sync with those files.
RUN pip3 install --no-cache-dir claude-agent-sdk==0.1.77 \
        "numpy>=1.24" "scikit-learn>=1.3" "matplotlib>=3.7"

# run.sh runs the container as the host user; give any user a writable home and temp dir.
# (TMPDIR off /tmp: the Claude CLI keeps its files in $TMPDIR/claude-<uid>/, and /tmp may hold
# root-owned mount points if the repository is under /tmp.)
RUN mkdir -p /home/cgrizz/tmp && chmod 1777 /home/cgrizz /home/cgrizz/tmp
ENV HOME=/home/cgrizz
ENV TMPDIR=/home/cgrizz/tmp

CMD ["bash"]
