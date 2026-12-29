FROM python:3.10-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python -c "from pathlib import Path; p = Path('scripts/start.sh'); p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n').replace(b'\r', b'\n'))"
RUN python scripts/build_index.py && rasa train --quiet

EXPOSE 5006 5056
CMD ["sh", "scripts/start.sh"]
