#!/bin/sh
set -e

python manage.py migrate --noinput

# Apaga usuários e riscos e recria os dados fictícios. Nunca ligue em produção.
if [ "$SEED_DEMO" = "true" ]; then
    python manage.py seed_apresentacao
fi

exec "$@"
