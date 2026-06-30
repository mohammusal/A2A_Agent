FROM python:3.13-alpine3.23
COPY --from=ghcr.io/astral-sh/uv:0.10.4 /uv /bin/
WORKDIR /app
ADD . .
RUN HOME=/tmp uv sync --no-cache --locked --link-mode copy
ENV PRODUCTION_MODE=true
CMD ["/app/.venv/bin/server"]
