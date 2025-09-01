"""
FastAPI Backend Server for NPC RPG Manager
STEP 4: Complete REST API with NPC management and chat endpoints
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from pathlib import Path

# Import configuration and models
from backend.config import SERVER_HOST, SERVER_PORT, DEBUG_MODE, FRONTEND_DIR
from backend.models.database import create_tables
from backend.api.npcs import npc_router
from backend.api.chat import chat_router
from backend.api.health import health_router
from backend.api.locations import router as locations_router

# Initialize FastAPI app
app = FastAPI(
    title="NPC RPG Manager API",
    description="REST API for managing RPG NPCs with AI chat integration via Ollama",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# API Routes
app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(npc_router, prefix="/api", tags=["NPCs"])
app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(locations_router, tags=["Locations"])

# Static files (CSS, JS, images)
static_path = FRONTEND_DIR / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Texture files
texture_path = Path(__file__).parent.parent.parent / "Texture"
if texture_path.exists():
    app.mount("/Texture", StaticFiles(directory=str(texture_path)), name="textures")

# Map serving
@app.get("/map", response_class=HTMLResponse)
async def serve_map():
    """Serve the textured world map"""
    map_path = Path(__file__).parent.parent.parent / "fantasy_world_map_textured.html"
    if map_path.exists():
        return HTMLResponse(content=map_path.read_text(encoding='utf-8'))
    raise HTTPException(status_code=404, detail="Map not found")

# Debug system serving
@app.get("/debug", response_class=HTMLResponse)
async def serve_debug():
    """Serve the texture debug system"""
    debug_path = Path(__file__).parent.parent.parent / "debug_texture_system.html"
    if debug_path.exists():
        return HTMLResponse(content=debug_path.read_text(encoding='utf-8'))
    raise HTTPException(status_code=404, detail="Debug system not found")

# Frontend HTML serving
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main frontend HTML page"""
    frontend_html = FRONTEND_DIR / "index.html"
    if frontend_html.exists():
        with open(frontend_html, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    else:
        return HTMLResponse(
            content="<h1>NPC RPG Manager</h1><p>Frontend not found. Please ensure frontend/index.html exists.</p>",
            status_code=404
        )

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize database and perform startup tasks"""
    print("Starting NPC RPG Manager API Server...")
    
    # Ensure database tables exist
    try:
        create_tables()
        print("SUCCESS: Database tables initialized")
    except Exception as e:
        print(f"ERROR: Database initialization error: {e}")
    
    print(f"Server starting on http://{SERVER_HOST}:{SERVER_PORT}")
    print(f"API documentation available at http://{SERVER_HOST}:{SERVER_PORT}/api/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup tasks on server shutdown"""
    print("Shutting down NPC RPG Manager API Server...")

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return {
        "error": "Not Found",
        "message": f"The requested resource '{request.url.path}' was not found",
        "status_code": 404
    }

@app.exception_handler(500)
async def server_error_handler(request, exc):
    """Handle 500 errors"""
    return {
        "error": "Internal Server Error", 
        "message": "An unexpected error occurred",
        "status_code": 500
    }

# Development server runner
def run_development_server():
    """Run the development server"""
    # IMPORTANT: Auto-reload disabled due to [Errno 22] conflict with Ollama on Windows
    # For development with auto-reload, use: uvicorn backend.main:app --reload --host localhost --port 8000
    uvicorn.run(
        "backend.main:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=False,  # Keep disabled to avoid [Errno 22] with Ollama
        log_level="info" if DEBUG_MODE else "warning"
    )

if __name__ == "__main__":
    run_development_server()

# STEP 4 MAIN SERVER NOTES:
#
# ✅ FastAPI server setup complete:
# - API documentation at /api/docs (Swagger UI)
# - CORS enabled for frontend integration  
# - Static file serving for CSS/JS
# - Frontend HTML serving at root /
# - Proper error handling with structured responses
#
# ✅ Router integration:
# - /api/health - Server status and Ollama connectivity
# - /api/npcs - CRUD operations for NPC management
# - /api/chat - Chat functionality with Ollama integration
#
# ✅ Development features:
# - Auto-reload on code changes
# - Database auto-initialization on startup
# - Detailed logging for debugging
# - Hot-reload for frontend changes
#
# Usage:
# > python backend/main.py
# > Open http://localhost:8000 for frontend
# > Open http://localhost:8000/api/docs for API docs
#
# Next files to create:
# - backend/api/npcs.py - NPC CRUD endpoints
# - backend/api/chat.py - Chat endpoints
# - backend/api/health.py - Health check endpoints