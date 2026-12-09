# syntax=docker/dockerfile:1
#
# Пример: Python-сервис на secured-runtime/python (без шелла, пользователь app 10001).
# Зависимости ставятся в venv на стадии сборки (там есть pip и apk), в итоговом образе только venv и код.
ARG BASE=ghcr.io/302-digital/secured-runtime/python:3.12
ARG BUILDER=ghcr.io/302-digital/secured-runtime/root-build:3.23

FROM ${BUILDER} AS build
USER 0:0
RUN apk add --no-cache python3 py3-pip && python3 -m venv --without-pip /venv
# для приложения с зависимостями: COPY requirements.txt . && RUN pip --python /venv/bin/python install --no-cache-dir -r requirements.txt
COPY app.py /app/app.py
USER 10001:10001

FROM ${BASE}
COPY --from=build /venv /venv
COPY --from=build /app /app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["/venv/bin/python", "/app/app.py", "-healthcheck"]
ENTRYPOINT ["/venv/bin/python", "/app/app.py"]
