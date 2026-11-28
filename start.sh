#!/usr/bin/env bash
set -e

# Resolve script directory (works from TrustShield-Ai/ or parent)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

if [ ! -d "$BACKEND_DIR" ] || [ ! -d "$FRONTEND_DIR" ]; then
  echo "❌ Error: backend/ or frontend/ directory not found in $SCRIPT_DIR"
  exit 1
fi

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "🛑 Shutting down TrustShield AI..."
  if [ -n "$FRONTEND_PID" ] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
    kill "$FRONTEND_PID" 2>/dev/null || true
  fi
  if [ -n "$BACKEND_PID" ] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    kill "$BACKEND_PID" 2>/dev/null || true
  fi
  wait 2>/dev/null || true
  echo "✅ TrustShield AI stopped cleanly."
  exit 0
}

trap cleanup SIGINT SIGTERM

echo "🛡️  Starting TrustShield AI..."

# 1. Backend setup & launch
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
  echo "📦 Creating Python virtual environment..."
  python3 -m venv venv
fi

# shellcheck disable=SC1091
source venv/bin/activate

echo "📦 Installing backend dependencies..."
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
  echo "🔑 Creating .env from .env.example with auto-generated JWT_SECRET_KEY..."
  cp .env.example .env
  GENERATED_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
  if [[ "$OSTYPE" == "darwin"* ]]; then
    sed -i '' "s|^JWT_SECRET_KEY=.*|JWT_SECRET_KEY=${GENERATED_SECRET}|" .env
  else
    sed -i "s|^JWT_SECRET_KEY=.*|JWT_SECRET_KEY=${GENERATED_SECRET}|" .env
  fi
fi

echo "🚀 Starting FastAPI backend on http://localhost:8000 ..."
uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 2. Frontend setup & launch
cd "$FRONTEND_DIR"

if [ ! -d "node_modules" ]; then
  echo "📦 Installing frontend dependencies..."
  npm install
fi

echo "🌐 Starting Vite frontend on http://localhost:5173 ..."
npm run dev -- --host 0.0.0.0 --port 5173 &
FRONTEND_PID=$!

echo ""
echo "========================================================="
echo "🛡️  TrustShield AI is running!"
echo "   Web App:   http://localhost:5173"
echo "   API Docs:  http://localhost:8000/docs"
echo "   Press Ctrl+C to stop both servers."
echo "========================================================="
echo ""

wait
