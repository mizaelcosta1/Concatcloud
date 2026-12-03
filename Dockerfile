FROM node:22-bookworm-slim AS gateway
RUN npm install -g supergateway@4.4.0
FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl python3 caddy xvfb xauth mesa-vulkan-drivers libgl1-mesa-dri ffmpeg fonts-dejavu-core fonts-liberation tini && rm -rf /var/lib/apt/lists/*
RUN curl -fL --retry 3 https://github.com/jub0t/Concat/releases/download/v0.2.13/Concat-0.2.13-linux-x86_64.deb -o /tmp/concat.deb && echo 'bf5204f000cdfa2a389a1c28a3c70ad4a1482b439280f36e5621ac319578dc87  /tmp/concat.deb' | sha256sum -c - && apt-get update && apt-get install -y /tmp/concat.deb && rm -f /tmp/concat.deb && rm -rf /var/lib/apt/lists/*
COPY --from=gateway /usr/local/ /usr/local/
RUN useradd -m -u 10001 studio && mkdir -p /app /data && chown studio:studio /data
COPY start.sh media.py Caddyfile /app/
RUN chmod 755 /app/start.sh
ENV PORT=8080 DATA_ROOT=/data
EXPOSE 8080
ENTRYPOINT ["/usr/bin/tini","--","/app/start.sh"]
