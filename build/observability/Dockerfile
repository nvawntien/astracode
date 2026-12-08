FROM grafana/grafana@sha256:81556409ba48b2b922e0adb69a2511337d8ba7578f11962eefa6149a2d815101
ARG SOURCE_DATE_EPOCH=0
COPY --chown=472:0 plugin/ /var/lib/grafana/plugins/
