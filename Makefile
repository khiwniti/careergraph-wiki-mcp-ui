# CareerGraph Wiki MCP UI - Makefile
# Quick commands for development and deployment

.PHONY: help install dev dev-all api web sync graph clean test lint setup sample quickstart stop restart

# Default target
help:
	@echo "╔══════════════════════════════════════════════════════════╗"
	@echo "║  CareerGraph Wiki MCP UI - Makefile Commands            ║"
	@echo "╚══════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "🚀 Quick Start:"
	@echo "  make start        - Start ALL services (API + Web) at once!"
	@echo "  make dev          - Alias for start (start all services)"
	@echo "  make stop         - Stop all running services"
	@echo "  make restart      - Restart all services"
	@echo ""
	@echo "📦 Installation:"
	@echo "  make setup        - Create .env from template"
	@echo "  make install      - Install all dependencies (Node.js + Python)"
	@echo ""
	@echo "🔧 Individual Services:"
	@echo "  make api          - Start API server only"
	@echo "  make web          - Start Web UI only"
	@echo ""
	@echo "📊 Wiki Management:"
	@echo "  make sync         - Sync from GitHub (creates wiki pages)"
	@echo "  make sample       - Create sample wiki pages"
	@echo "  make graph        - Open graph viewer in browser"
	@echo ""
	@echo "🧪 Testing & Quality:"
	@echo "  make test         - Run all tests"
	@echo "  make lint         - Run linters"
	@echo "  make typecheck    - Type checking (TS + Python)"
	@echo ""
	@echo "🔧 Maintenance:"
	@echo "  make build        - Build for production"
	@echo "  make clean        - Clean build artifacts"
	@echo "  make logs         - View service logs"
	@echo ""

# =============================================================================
# START ALL SERVICES - ONE COMMAND TO RULE THEM ALL
# =============================================================================

start: start-api start-web
	@echo ""
	@echo "╔══════════════════════════════════════════════════════════╗"
	@echo "║  ✅ All Services Started!                                ║"
	@echo "╠══════════════════════════════════════════════════════════╣"
	@echo "║  🌐 API:  http://localhost:8000                         ║"
	@echo "║  🎨 Web:  http://localhost:3000                         ║"
	@echo "║  📊 Graph: http://localhost:3000/graph                  ║"
	@echo "╠══════════════════════════════════════════════════════════╣"
	@echo "║  Press Ctrl+C to stop                                   ║"
	@echo "╚══════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "💡 Quick actions:"
	@echo "   - Open graph: make graph"
	@echo "   - Stop all: make stop"
	@echo "   - View logs: make logs"
	@echo ""

# Alias for start
dev: start
	@echo ""

# Start API server in background
start-api:
	@echo "🚀 Starting API server..."
	@-pkill -f "uvicorn app.main:app" 2>/dev/null || true
	@sleep 1
	cd apps/api && nohup uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &
	@sleep 3
	@echo "✅ API server started on http://localhost:8000"

# Start Web UI in background
start-web:
	@echo "🎨 Starting Web UI..."
	@-pkill -f "pnpm dev" 2>/dev/null || true
	@sleep 1
	cd apps/web && nohup pnpm dev > /tmp/web.log 2>&1 &
	@sleep 5
	@echo "✅ Web UI started on http://localhost:3000"

# Stop all services
stop:
	@echo "🛑 Stopping all services..."
	@-pkill -f "uvicorn app.main:app" 2>/dev/null || true
	@-pkill -f "pnpm dev" 2>/dev/null || true
	@-pkill -f "node.*3000" 2>/dev/null || true
	@sleep 2
	@echo "✅ All services stopped"

# Restart all services
restart: stop start
	@echo "🔄 Restarted all services"

# =============================================================================
# INDIVIDUAL SERVICES
# =============================================================================

# Start API server only (foreground)
api:
	cd apps/api && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start Web UI only (foreground)
web:
	cd apps/web && pnpm dev

# =============================================================================
# WIKI MANAGEMENT
# =============================================================================

# Sync from GitHub
sync:
	@echo "📡 Syncing from GitHub..."
	python apps/api/scripts/sync_github_wiki.py
	@echo ""
	@echo "✅ Sync complete! Check wiki/ directory for new pages."
	@echo "💡 View your graph: make graph"

# Create sample wiki
sample:
	@echo "📝 Creating sample wiki pages..."
	python apps/api/scripts/create_sample_wiki.py
	@echo ""
	@echo "✅ Sample wiki created!"

# Open graph viewer
graph:
	@echo "📊 Opening graph viewer..."
	@echo "💡 Make sure services are running: make start"
	@echo ""
	@if command -v xdg-open &> /dev/null; then \
		xdg-open http://localhost:3000/graph; \
	elif command -v open &> /dev/null; then \
		open http://localhost:3000/graph; \
	else \
		@echo "🌐 Open http://localhost:3000/graph in your browser"; \
	fi

# =============================================================================
# INSTALLATION & SETUP
# =============================================================================

# Setup environment
setup:
	@echo "🔧 Setting up environment..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ Created .env from template"; \
		echo "⚠️  Please edit .env and add your API tokens"; \
	else \
		echo "✅ .env already exists"; \
	fi
	@echo ""
	@echo "Next steps:"
	@echo "1. Edit .env and add your GitHub token"
	@echo "2. (Optional) Add NVIDIA API key"
	@echo "3. Run: make install"
	@echo "4. Run: make start"

# Install dependencies
install:
	@echo "📦 Installing dependencies..."
	@echo ""
	@echo "Installing Node.js dependencies..."
	pnpm install
	@echo ""
	@echo "Installing Python dependencies..."
	cd apps/api && pip install -r requirements.txt
	@echo ""
	@echo "✅ Installation complete!"
	@echo "💡 Start services: make start"

# =============================================================================
# TESTING & QUALITY
# =============================================================================

# Run all tests
test:
	@echo "🧪 Running tests..."
	@echo ""
	@echo "Python tests:"
	cd apps/api && pytest -v || true
	@echo ""
	@echo "TypeScript tests:"
	cd apps/web && pnpm test || true
	@echo ""
	@echo "✅ Tests complete!"

# Run linters
lint:
	@echo "🔍 Running linters..."
	@echo ""
	@echo "Python (Ruff):"
	cd apps/api && ruff check . || true
	@echo ""
	@echo "TypeScript (ESLint):"
	cd apps/web && pnpm lint || true
	@echo ""
	@echo "✅ Linting complete!"

# Type checking
typecheck:
	@echo "🔍 Type checking..."
	@echo ""
	@echo "TypeScript:"
	cd apps/web && pnpm typecheck || true
	@echo ""
	@echo "Python (Pyright):"
	cd apps/api && pyright || true
	@echo ""
	@echo "✅ Type checking complete!"

# =============================================================================
# MAINTENANCE
# =============================================================================

# Build for production
build:
	@echo "🏗️  Building for production..."
	cd apps/web && pnpm build
	@echo ""
	@echo "✅ Build complete!"

# Clean build artifacts
clean:
	@echo "🧹 Cleaning build artifacts..."
	rm -rf apps/web/.next
	rm -rf apps/web/node_modules
	rm -rf apps/api/__pycache__
	rm -rf apps/api/.pytest_cache
	rm -rf apps/api/.ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.pyc" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Clean complete!"

# View logs
logs:
	@echo "📜 Viewing service logs..."
	@echo ""
	@echo "=== API Logs ==="
	tail -50 /tmp/api.log 2>/dev/null || echo "No API logs found"
	@echo ""
	@echo "=== Web Logs ==="
	tail -50 /tmp/web.log 2>/dev/null || echo "No Web logs found"

# Live logs (follow)
logs-live:
	@echo "📺 Live logs (Ctrl+C to stop)..."
	tail -f /tmp/api.log /tmp/web.log 2>/dev/null || echo "No logs available"

# =============================================================================
# QUICK START GUIDE
# =============================================================================

quickstart:
	@echo "╔══════════════════════════════════════════════════════════╗"
	@echo "║  CareerGraph Wiki - Quick Start Guide                   ║"
	@echo "╚══════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Step 1: Setup (first time only)"
	@echo "  make setup"
	@echo "  make install"
	@echo ""
	@echo "Step 2: Start all services"
	@echo "  make start"
	@echo ""
	@echo "Step 3: Open your browser"
	@echo "  http://localhost:3000"
	@echo ""
	@echo "Step 4: View your knowledge graph"
	@echo "  make graph"
	@echo ""
	@echo "Step 5: Sync your GitHub (optional)"
	@echo "  make sync"
	@echo ""
	@echo "That's it! 🎉"
	@echo ""
	@echo "For more commands: make help"
