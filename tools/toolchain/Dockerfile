# Entorno de construccion de Claqueta. Aisla el compilador de Rattle, que nadie ha auditado.
# Con 22.04 y sus bibliotecas de C++ dentro, whisper-cli sirve tambien en distribuciones mas viejas.
FROM ubuntu:22.04 AS whisper
ARG WHISPER_COMMIT=96ec4d9823e9d0211944172da35f9f29134af990
RUN apt-get update && apt-get install -y --no-install-recommends build-essential ca-certificates cmake git
RUN git init -q /src && cd /src && git fetch -q --depth 1 https://github.com/ggml-org/whisper.cpp.git "${WHISPER_COMMIT}" \
    && git checkout -q FETCH_HEAD
# Sin GGML_NATIVE, el programa sirve en cualquier procesador con AVX2 y no solo en el que lo compilo.
RUN cmake -S /src -B /build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DWHISPER_BUILD_TESTS=OFF \
      -DWHISPER_BUILD_SERVER=OFF -DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON -DGGML_BMI2=ON \
      -DGGML_OPENMP=OFF -DCMAKE_EXE_LINKER_FLAGS='-static-libgcc -static-libstdc++' \
    && cmake --build /build -j 4 --target whisper-cli && strip /build/bin/whisper-cli \
    && cp /src/LICENSE /build/bin/whisper-LICENSE

FROM ubuntu:24.04

ARG UID=1000
ARG GID=1000
ARG BAZELISK_VERSION=v1.31.0
ARG BAZELISK_SHA256=37c6c243a5a0d2cb6a16a74012c108c47ae9eb5c0455251881e66e7f393a4ce1

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential ca-certificates cmake curl espeak-ng ffmpeg fonts-inter git jq \
      python3 time xz-utils zip unzip zstd \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /usr/local/bin/bazel \
      "https://github.com/bazelbuild/bazelisk/releases/download/${BAZELISK_VERSION}/bazelisk-linux-amd64" \
    && echo "${BAZELISK_SHA256}  /usr/local/bin/bazel" | sha256sum -c - \
    && chmod 0755 /usr/local/bin/bazel

COPY --from=whisper /build/bin/whisper-cli /usr/local/bin/whisper-cli
COPY --from=whisper /build/bin/whisper-LICENSE /usr/local/share/whisper-LICENSE

RUN (getent group "${GID}" && groupdel "$(getent group "${GID}" | cut -d: -f1)") || true
RUN (getent passwd "${UID}" && userdel -r "$(getent passwd "${UID}" | cut -d: -f1)") || true
RUN groupadd -f -g "${GID}" dev && useradd -m -u "${UID}" -g "${GID}" -s /bin/bash dev

USER dev
WORKDIR /work
