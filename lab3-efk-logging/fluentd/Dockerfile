FROM fluent/fluentd:v1.16-debian-1

USER root

RUN gem uninstall -aIx elasticsearch elasticsearch-transport elasticsearch-api || true

RUN gem install elasticsearch -v 7.17.0 --no-document \
 && gem install fluent-plugin-elasticsearch -v 5.0.3 --no-document

USER fluent

COPY fluent.conf /fluentd/etc/fluent.conf

EXPOSE 24224 24224/udp
CMD ["fluentd", "-c", "/fluentd/etc/fluent.conf"]
