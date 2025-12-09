FROM fluent/fluentd:v1.16-debian-1

USER root

# 1. Вбиваємо всі наявні elasticsearch-геми (на всяк випадок)
RUN gem uninstall -aIx elasticsearch elasticsearch-transport elasticsearch-api || true

# 2. Ставимо стабільну зв'язку під Elasticsearch 7
RUN gem install elasticsearch -v 7.17.0 --no-document \
 && gem install fluent-plugin-elasticsearch -v 5.0.3 --no-document

USER fluent

# 3. Підсовуємо наш конфіг
COPY fluent.conf /fluentd/etc/fluent.conf

EXPOSE 24224 24224/udp
CMD ["fluentd", "-c", "/fluentd/etc/fluent.conf"]
