#!/bin/sh
# Necesita el contenedor oracle-xe, la imagen unifuturo-test y ORACLE_SYSTEM_PASSWORD
# exportada (por ejemplo: set -a; . ./.env; set +a).
cd "$(dirname "$0")" && docker run --rm -v "$PWD":/app node:20-slim node /app/tests/test_form.js && docker run --rm --network host -v "$PWD":/app -w /app -e PYTHONDONTWRITEBYTECODE=1 -e ORACLE_SYSTEM_PASSWORD -e ORACLE_HOST -e ORACLE_PORT -e ORACLE_SERVICE unifuturo-test python -m unittest discover -s tests "$@"
