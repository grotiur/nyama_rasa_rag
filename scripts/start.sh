#!/bin/sh
set -e
rasa run actions --port 5056 &
rasa run --enable-api --cors "*" --port 5006
# exec python scripts/webchéat_proxy.py
