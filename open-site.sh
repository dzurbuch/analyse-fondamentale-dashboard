#!/bin/bash
# Lance le serveur et ouvre le dashboard dans le navigateur.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PORT=8420

# Tuer une instance précédente si elle tourne encore
lsof -ti :$PORT 2>/dev/null | xargs kill 2>/dev/null

python3 "$SCRIPT_DIR/server.py" &
SERVER_PID=$!

sleep 0.3
open "http://localhost:$PORT"

echo "Dashboard ouvert → http://localhost:$PORT"
echo "PID serveur : $SERVER_PID"
echo "Pour arrêter : kill $SERVER_PID"

wait $SERVER_PID
