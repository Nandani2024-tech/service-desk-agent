#!/bin/sh
# Start mock-tools (internal, default failure settings), wait for it, then Munshi on $PORT.
set -e
cd /srv/mock-tools && PORT=8081 python app.py &
for i in $(seq 1 100); do
  python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=2)" 2>/dev/null && break
  sleep 0.3
done
cd /srv
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-7860}" --proxy-headers --forwarded-allow-ips="*"
