"""
Health Check API Endpoints
STEP 4: Server status and Ollama connectivity endpoints
"""

from fastapi import APIRouter
from typing import Dict, Any
from backend.utils.ollama_client import get_ollama_client
from backend.models.database import get_database_session

health_router = APIRouter()

@health_router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check for the API server
    
    Returns:
        Dictionary with server status information
    """
    return {
        "status": "healthy",
        "service": "NPC RPG Manager API",
        "version": "1.0.0"
    }

@health_router.get("/health/detailed")
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check including database and Ollama connectivity
    
    Returns:
        Dictionary with comprehensive system status
    """
    health_status = {
        "api_server": "healthy",
        "service": "NPC RPG Manager API",
        "version": "1.0.0"
    }
    
    # Check database connectivity
    try:
        session = get_database_session()
        # Try a simple query
        session.execute("SELECT 1")
        session.close()
        health_status["database"] = {
            "status": "connected",
            "type": "SQLite"
        }
    except Exception as e:
        health_status["database"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Check Ollama connectivity
    try:
        ollama_client = get_ollama_client()
        ollama_info = ollama_client.get_server_info()
        health_status["ollama"] = ollama_info
    except Exception as e:
        health_status["ollama"] = {
            "server_available": False,
            "error": str(e)
        }
    
    # Determine overall health
    database_ok = health_status["database"]["status"] == "connected"
    ollama_ok = health_status.get("ollama", {}).get("server_available", False)
    
    health_status["overall_status"] = "healthy" if database_ok and ollama_ok else "degraded"
    
    if not database_ok:
        health_status["warnings"] = health_status.get("warnings", [])
        health_status["warnings"].append("Database connection failed")
    
    if not ollama_ok:
        health_status["warnings"] = health_status.get("warnings", [])  
        health_status["warnings"].append("Ollama server not available")
    
    return health_status

@health_router.get("/health/ollama")
async def ollama_health_check() -> Dict[str, Any]:
    """
    Specific health check for Ollama integration
    
    Returns:
        Dictionary with Ollama server status and available models
    """
    try:
        ollama_client = get_ollama_client()
        return ollama_client.get_server_info()
    except Exception as e:
        return {
            "server_available": False,
            "error": f"Ollama health check failed: {str(e)}"
        }