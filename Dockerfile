FROM --platform=$BUILDPLATFORM python:3.12-slim-bookworm AS ntgcalls

ARG TARGETARCH
COPY packaging/ /build/
RUN python /build/image_licenses.py fetch "$TARGETARCH"

FROM python:3.12-slim-bookworm AS application

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends tini ca-certificates libopus0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN --mount=type=bind,from=ntgcalls,source=/out,target=/wheels \
    pip install --no-cache-dir -r requirements.txt /wheels/ntgcalls-*.whl ntgcalls==3.0.2

COPY licenses/*.txt ./licenses/
COPY --from=ntgcalls /out/ntgcalls-3.0.2-source.tar.gz ./licenses/
COPY packaging/image_licenses.py ./packaging/

COPY pyproject.toml README.md LICENSE THIRD_PARTY_NOTICES.md ./
COPY sipgram ./sipgram
RUN pip install --no-cache-dir --no-deps . && pip check && python packaging/image_licenses.py inventory

RUN useradd -m -u 1000 sipgram && mkdir -p /app/config /app/sessions && chown -R sipgram:sipgram /app
USER sipgram
VOLUME ["/app/config", "/app/sessions"]

HEALTHCHECK --interval=60s --timeout=10s --start-period=60s --retries=3 \
    CMD sipgram -c /app/config/config.yaml status || exit 1

ENTRYPOINT ["/usr/bin/tini", "--", "sipgram", "-c", "/app/config/config.yaml"]
CMD ["run"]

FROM scratch AS inventory
COPY --from=application /app/licenses/debian-packages.tsv /debian-packages.tsv
COPY --from=application /app/licenses/python-packages.tsv /python-packages.tsv

FROM application AS final
