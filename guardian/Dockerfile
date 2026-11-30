# O Supervisor passa BUILD_ARCH (amd64, aarch64) no build.
ARG BUILD_ARCH=amd64
FROM ghcr.io/home-assistant/${BUILD_ARCH}-base-python:3.12-alpine3.20

LABEL org.opencontainers.image.title="Home Assistant Guardian" \
      org.opencontainers.image.description="Documenta e audita uma instalação do Home Assistant" \
      org.opencontainers.image.source="https://github.com/alexpmr/Home-Assistant-Guardian"

COPY requirements.txt /tmp/requirements.txt
# build-base só é necessário se não houver wheel pronta para a arquitetura
RUN apk add --no-cache --virtual .build-deps build-base \
    && pip3 install --no-cache-dir -r /tmp/requirements.txt \
    && apk del .build-deps \
    && rm /tmp/requirements.txt

COPY rootfs /
RUN chmod a+x /run.sh

WORKDIR /app
CMD [ "/run.sh" ]
