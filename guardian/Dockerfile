ARG BUILD_FROM
FROM ${BUILD_FROM}

COPY requirements.txt /tmp/requirements.txt
# build-base só é necessário se não houver wheel pronta para a arquitetura (ex.: armv7)
RUN apk add --no-cache --virtual .build-deps build-base \
    && pip3 install --no-cache-dir -r /tmp/requirements.txt \
    && apk del .build-deps \
    && rm /tmp/requirements.txt

COPY rootfs /
RUN chmod a+x /run.sh

WORKDIR /app
CMD [ "/run.sh" ]
