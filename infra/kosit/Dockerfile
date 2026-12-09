# syntax=docker/dockerfile:1.7
# KoSIT validator daemon with the XRechnung configuration (plan 198 E0b): POST / returns 200 accept, 406 reject, 422 unreadable, with the report.
FROM busybox:1.37@sha256:a7dbc319b1438115a207e11930dc4bb3e643dcb3ec0bdd694bb36cd8fad289ec AS config
ADD --checksum=sha256:2530cd107c414511c5d0462ec10f886910395abfca820db82e83d70bf01221a8 \
  https://github.com/itplr-kosit/validator-configuration-xrechnung/releases/download/v2026-08-31/xrechnung-3.0.2-validator-configuration-2026-08-31.zip /tmp/config.zip
RUN mkdir /config && unzip -q /tmp/config.zip -d /config

FROM eclipse-temurin:21-jre-noble@sha256:d8c4be3c3bfbb003cf84ce7ad32dd73533cee8f21bd8a0a1f9a38eaddcdfd443
ADD --checksum=sha256:799e64befca97d4080e03608c80b85dd5a5ecc5f4ae4f35d1116ec2855b9a7c9 \
  https://github.com/itplr-kosit/validator/releases/download/v1.6.3/validator-1.6.3-standalone.jar /opt/kosit/validator.jar
COPY --from=config /config /opt/kosit/config
RUN chmod 0444 /opt/kosit/validator.jar
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=30s --retries=5 \
  CMD ["curl", "-f", "http://localhost:8080/server/health"]
CMD ["java", "-jar", "/opt/kosit/validator.jar", "-s", "/opt/kosit/config/scenarios.xml", "-r", "/opt/kosit/config", "-D", "-G", "-H", "0.0.0.0", "-P", "8080"]
