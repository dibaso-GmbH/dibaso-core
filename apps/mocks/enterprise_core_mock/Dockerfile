FROM python:3.14-slim AS builder

WORKDIR /app
COPY libs/dibaso_common libs/dibaso_common
COPY libs/dibaso_enterprise_core_contracts libs/dibaso_enterprise_core_contracts
COPY apps/mocks/enterprise_core_mock apps/mocks/enterprise_core_mock

RUN pip install --no-cache-dir \
    libs/dibaso_common \
    libs/dibaso_enterprise_core_contracts \
    apps/mocks/enterprise_core_mock

FROM python:3.14-slim AS runtime

COPY --from=builder /usr/local/lib/python3.14/site-packages /usr/local/lib/python3.14/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY apps/mocks/enterprise_core_mock/src /app/src

WORKDIR /app
EXPOSE 8055
CMD ["uvicorn", "enterprise_core_mock.main:app", "--host", "0.0.0.0", "--port", "8055"]
