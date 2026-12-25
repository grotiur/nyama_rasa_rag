#!/bin/sh
set -e
rasa run actions --port 5056 &
exec rasa run --enable-api --cors "*" --port 5006
