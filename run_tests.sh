#!/bin/sh
# Necesita el contenedor oracle-xe y la imagen unifuturo-test (ver el plan).
cd "$(dirname "$0")" && docker run --rm -v "$PWD":/app node:20-slim node /app/tests/test_form.js && docker run --rm --network host -v "$PWD":/app -w /app -e PYTHONDONTWRITEBYTECODE=1 unifuturo-test python -m unittest discover -s tests "$@"
