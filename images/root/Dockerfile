# syntax=docker/dockerfile:1
#
# secured-runtime/root: общий корень всех образов (Alpine).
#
# Две цели сборки с общими слоями:
#   build - корень с apk. Используется ТОЛЬКО как FROM в сборке дочерних образов.
#   root  - корень без apk, без setuid, от пользователя app (10001). Для прямого использования.
#
# Базовый образ закреплён по digest (обновляет Dependabot).
FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf AS build

LABEL org.opencontainers.image.source="https://github.com/302-digital/secured-runtime" \
      org.opencontainers.image.title="secured-runtime root" \
      org.opencontainers.image.description="Minimal non-root Alpine base (UID 10001)" \
      org.opencontainers.image.licenses="Apache-2.0"

# UID/GID 10001 зашиты числом: Pod Security "restricted" проверяет runAsNonRoot по числу.
RUN set -eu; \
    apk upgrade --no-cache; \
    apk add --no-cache ca-certificates tzdata; \
    addgroup -g 10001 app; \
    adduser -D -H -u 10001 -G app -h /home/app -s /sbin/nologin app; \
    install -d -o 10001 -g 10001 -m 0750 /home/app

COPY sr-harden.sh /usr/local/sbin/sr-harden
RUN chmod 0755 /usr/local/sbin/sr-harden

ENV HOME=/home/app

# Корень без пакетного менеджера: слой поверх build, общие слои сохраняются.
FROM build AS root
RUN /usr/local/sbin/sr-harden
USER 10001:10001
