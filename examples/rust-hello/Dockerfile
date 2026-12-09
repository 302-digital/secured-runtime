# syntax=docker/dockerfile:1
#
# Пример: Rust-сервис на secured-runtime/static (без шелла, пользователь app 10001).
ARG BASE=ghcr.io/302-digital/secured-runtime/static:3.23

FROM rust:1-alpine3.23@sha256:b9b9d6f45c5f82e9e4fa064028381e9fda9092f38dd880f90d5471355b4711ee AS build
WORKDIR /src
COPY Cargo.toml Cargo.lock ./
COPY src ./src
# musl-цель по умолчанию линкуется статически
RUN cargo build --release --locked && cp target/release/rust-hello /app

FROM ${BASE}
COPY --from=build /app /app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["/app", "-healthcheck"]
ENTRYPOINT ["/app"]
