# syntax=docker/dockerfile:1
#
# secured-runtime/nginx-static: nginx для статики, без root, порт 8080.
# Пример дочернего образа: FROM root-build, apk add, sr-harden последним шагом.
# Образ не требует root: пишет только в /tmp (при readOnlyRootFilesystem нужен emptyDir).
ARG ROOT_BUILD=ghcr.io/302-digital/secured-runtime/root-build:3.23
FROM ${ROOT_BUILD}

LABEL org.opencontainers.image.source="https://github.com/302-digital/secured-runtime" \
      org.opencontainers.image.title="secured-runtime nginx-static" \
      org.opencontainers.image.description="nginx for static content, non-root, port 8080" \
      org.opencontainers.image.licenses="Apache-2.0"

USER 0:0
RUN set -eu; \
    apk add --no-cache nginx; \
    install -d -o 10001 -g 10001 -m 0755 /usr/share/nginx/html; \
    rm -rf /etc/nginx/http.d /etc/nginx/conf.d /etc/nginx/modules

COPY nginx.conf /etc/nginx/nginx.conf
COPY --chown=10001:10001 html/ /usr/share/nginx/html/

RUN /usr/local/sbin/sr-harden

USER 10001:10001
EXPOSE 8080
STOPSIGNAL SIGQUIT
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/healthz"]

# -e /dev/stderr: nginx открывает встроенный error_log до чтения конфига, без флага от не-root падает.
ENTRYPOINT ["nginx", "-e", "/dev/stderr", "-g", "daemon off;"]
