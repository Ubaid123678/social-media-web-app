#!/bin/bash
# ─── Pulse Social Media App ───────────────────────────
# Start both backend (Django) and frontend (HTTP server)

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

echo ""
echo "  ██████╗ ██╗   ██╗██╗     ███████╗███████╗"
echo "  ██╔══██╗██║   ██║██║     ██╔════╝██╔════╝"
echo "  ██████╔╝██║   ██║██║     ███████╗█████╗  "
echo "  ██╔═══╝ ██║   ██║██║     ╚════██║██╔══╝  "
echo "  ██║     ╚██████╔╝███████╗███████║███████╗"
echo "  ╚═╝      ╚═════╝ ╚══════╝╚══════╝╚══════╝"
echo ""
echo "  Starting Pulse Social Media Platform..."
echo ""

# Kill any existing servers on those ports
fuser -k 8000/tcp 2>/dev/null
fuser -k 3000/tcp 2>/dev/null

# Start Django backend
echo "  [1/2] Starting Django backend on http://localhost:8001 ..."
cd "$BACKEND_DIR"
python3 manage.py runserver 8001 &
BACKEND_PID=$!

# Give Django a moment to start
sleep 2

# Start frontend server
echo "  [2/2] Starting frontend on http://localhost:3001 ..."
cd "$FRONTEND_DIR"
python3 -m http.server 3001 &
FRONTEND_PID=$!

echo ""
echo "  ✅ App is running!"
echo "  ────────────────────────────────────"
echo "  🌐 Frontend:  http://localhost:3001"
echo "  🔌 Backend:   http://localhost:8001/api/"
echo "  🔑 Demo login: alice / pass1234"
echo "  ────────────────────────────────────"
echo "  Press Ctrl+C to stop all servers."
echo ""

# Wait and clean up on exit
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo 'Servers stopped.'" INT TERM
wait
