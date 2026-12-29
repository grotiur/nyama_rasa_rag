#!/bin/sh
set -e
rasa run actions --port 5056 &
rasa run --enable-api --cors "*" --port 5007 &
exec python scripts/webchat_proxy.py
