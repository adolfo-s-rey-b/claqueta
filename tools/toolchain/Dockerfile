# Entorno de construccion de Claqueta. Aisla el compilador de Rattle, que nadie ha auditado.
FROM ubuntu:24.04

ARG UID=1000
ARG GID=1000
ARG BAZELISK_VERSION=v1.31.0
ARG BAZELISK_SHA256=37c6c243a5a0d2cb6a16a74012c108c47ae9eb5c0455251881e66e7f393a4ce1

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential ca-certificates cmake curl ffmpeg fonts-inter git jq \
      python3 time xz-utils zip unzip zstd \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /usr/local/bin/bazel \
      "https://github.com/bazelbuild/bazelisk/releases/download/${BAZELISK_VERSION}/bazelisk-linux-amd64" \
    && echo "${BAZELISK_SHA256}  /usr/local/bin/bazel" | sha256sum -c - \
    && chmod 0755 /usr/local/bin/bazel

RUN (getent group "${GID}" && groupdel "$(getent group "${GID}" | cut -d: -f1)") || true
RUN (getent passwd "${UID}" && userdel -r "$(getent passwd "${UID}" | cut -d: -f1)") || true
RUN groupadd -f -g "${GID}" dev && useradd -m -u "${UID}" -g "${GID}" -s /bin/bash dev

USER dev
WORKDIR /work
