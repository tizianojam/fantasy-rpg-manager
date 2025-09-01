"""
Chat API Endpoints for NPC Conversations
STEP 4: Complete chat functionality with Ollama integration
"""

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from backend.utils.chat_handler import get_chat_handler
from backend.utils.tts_handler import TTSHandler
import io

chat_router = APIRouter()

# Pydantic models for request/response validation
class ChatMessageModel(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="User message to NPC")
    save_history: bool = Field(default=True, description="Whether to save conversation to history")

class ChatStartModel(BaseModel):
    npc_id: int = Field(..., description="Database ID of the NPC to chat with")

# Initialize TTS handler
tts_handler = TTSHandler()

# Chat Management Endpoints

@chat_router.post("/chat/start", response_model=Dict[str, Any])
async def start_conversation(start_data: ChatStartModel) -> Dict[str, Any]:
    """
    Initialize a conversation with an NPC
    
    Args:
        start_data: Conversation start parameters
        
    Returns:
        NPC information and conversation setup status
    """
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.start_conversation(start_data.npc_id)
        
        if not result["success"]:
            status_code = 404 if "not found" in result["error"].lower() else 503
            raise HTTPException(status_code=status_code, detail=result["error"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting conversation: {str(e)}")

@chat_router.post("/chat/{npc_id}/simple")
async def simple_chat_test(npc_id: int):
    """Simple test endpoint without Pydantic model"""
    return {"test": "ok", "npc_id": npc_id}

@chat_router.post("/chat/{npc_id}/message", response_model=Dict[str, Any])
async def send_message_to_npc(npc_id: int, message_data: ChatMessageModel) -> Dict[str, Any]:
    """
    Send a message to an NPC and get AI-generated response
    
    Args:
        npc_id: Database ID of the NPC
        message_data: User message and options
        
    Returns:
        NPC response with conversation metadata
    """
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.send_message(
            npc_id=npc_id,
            user_message=message_data.message,
            save_history=message_data.save_history
        )
        
        if not result["success"]:
            if "not found" in result["error"].lower():
                status_code = 404
            elif "too long" in result["error"].lower() or "empty" in result["error"].lower():
                status_code = 400
            elif "failed to generate" in result["error"].lower():
                status_code = 503
            else:
                status_code = 500
            
            raise HTTPException(status_code=status_code, detail=result["error"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@chat_router.get("/chat/{npc_id}/history", response_model=Dict[str, Any])
async def get_conversation_history(
    npc_id: int,
    limit: int = Query(default=10, ge=1, le=50, description="Maximum number of messages to return")
) -> Dict[str, Any]:
    """
    Get conversation history with an NPC
    
    Args:
        npc_id: Database ID of the NPC
        limit: Maximum number of messages to return (newest first)
        
    Returns:
        Conversation history with NPC information
    """
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.get_conversation_history(npc_id, limit)
        
        if not result["success"]:
            status_code = 404 if "not found" in result["error"].lower() else 500
            raise HTTPException(status_code=status_code, detail=result["error"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@chat_router.delete("/chat/{npc_id}/history", response_model=Dict[str, Any])
async def clear_conversation_history(npc_id: int) -> Dict[str, Any]:
    """
    Clear conversation history for an NPC
    
    Args:
        npc_id: Database ID of the NPC
        
    Returns:
        Deletion confirmation with count
    """
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.clear_conversation_history(npc_id)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return {
            "message": f"Cleared {result['deleted_messages']} messages for NPC {npc_id}",
            "deleted_messages": result["deleted_messages"],
            "npc_id": npc_id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing history: {str(e)}")

# Batch conversation endpoints

@chat_router.post("/chat/batch-message", response_model=Dict[str, Any])
async def send_batch_messages(
    batch_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Send the same message to multiple NPCs (useful for testing)
    
    Args:
        batch_data: Dictionary with npc_ids list and message
        
    Returns:
        Results from all NPCs
    """
    npc_ids = batch_data.get("npc_ids", [])
    message = batch_data.get("message", "")
    save_history = batch_data.get("save_history", True)
    
    if not npc_ids:
        raise HTTPException(status_code=400, detail="npc_ids list is required")
    
    if not message or len(message.strip()) == 0:
        raise HTTPException(status_code=400, detail="message is required")
    
    if len(npc_ids) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 NPCs per batch request")
    
    try:
        chat_handler = get_chat_handler()
        results = []
        
        for npc_id in npc_ids:
            result = chat_handler.send_message(
                npc_id=npc_id,
                user_message=message.strip(),
                save_history=save_history
            )
            results.append({
                "npc_id": npc_id,
                "success": result["success"],
                "response": result.get("conversation", {}).get("npc_response") if result["success"] else None,
                "error": result.get("error") if not result["success"] else None
            })
        
        successful_chats = sum(1 for r in results if r["success"])
        
        return {
            "message": f"Batch message sent to {len(npc_ids)} NPCs",
            "user_message": message,
            "results": results,
            "successful_chats": successful_chats,
            "failed_chats": len(npc_ids) - successful_chats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in batch messaging: {str(e)}")

# Ollama integration status and debugging

@chat_router.post("/chat/warmup", response_model=Dict[str, Any])
async def warmup_ollama_model() -> Dict[str, Any]:
    """
    Effettua warmup del modello Ollama per velocizzare la prima risposta
    
    Questo endpoint dovrebbe essere chiamato quando l'utente clicca su "Avvia Chat"
    per pre-caricare il modello in memoria e ridurre la latenza della prima risposta.
    
    Returns:
        Dictionary con stato del warmup e informazioni sul risultato
    """
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.warmup_model()
        
        if not result["success"]:
            raise HTTPException(status_code=503, detail=result.get("error", "Warmup fallito"))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore interno durante warmup: {str(e)}")

@chat_router.get("/chat/status", response_model=Dict[str, Any])
async def get_chat_status() -> Dict[str, Any]:
    """
    Get status of chat system including Ollama connectivity
    
    Returns:
        Chat system status and Ollama information
    """
    try:
        chat_handler = get_chat_handler()
        ollama_status = chat_handler.get_ollama_status()
        
        return {
            "chat_system": "operational",
            "ollama": ollama_status,
            "features": {
                "individual_chat": True,
                "batch_messaging": True,
                "conversation_history": True,
                "system_prompts": True
            }
        }
    except Exception as e:
        return {
            "chat_system": "error",
            "error": str(e),
            "ollama": {
                "server_available": False,
                "error": "Status check failed"
            }
        }

@chat_router.get("/chat/models", response_model=Dict[str, Any])
async def get_available_models() -> Dict[str, Any]:
    """
    Get list of available Ollama models for chat
    
    Returns:
        Available models information
    """
    try:
        chat_handler = get_chat_handler()
        ollama_status = chat_handler.get_ollama_status()
        
        if not ollama_status.get("server_available", False):
            raise HTTPException(
                status_code=503, 
                detail="Ollama server not available"
            )
        
        return {
            "available_models": ollama_status.get("available_models", []),
            "default_model": ollama_status.get("default_model", "unknown"),
            "server_url": ollama_status.get("base_url", "unknown")
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving models: {str(e)}")

# Advanced chat features

@chat_router.post("/chat/{npc_id}/speak", response_class=StreamingResponse)
async def generate_npc_speech(
    npc_id: int,
    speech_data: Dict[str, Any]
) -> StreamingResponse:
    """
    Generate speech audio for NPC response
    
    Args:
        npc_id: Database ID of the NPC
        speech_data: Dictionary with 'text' to convert to speech
        
    Returns:
        MP3 audio stream of NPC speaking
    """
    text = speech_data.get("text", "")
    speed = speech_data.get("speed", 1.15)
    use_cache = speech_data.get("cache", True)
    
    if not text or len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text is required for speech generation")
    
    try:
        # Get NPC info for cache key
        chat_handler = get_chat_handler()
        npc_info = chat_handler.get_npc_info(npc_id)
        
        if not npc_info:
            raise HTTPException(status_code=404, detail=f"NPC {npc_id} not found")
        
        npc_name = npc_info.get("nome", f"npc_{npc_id}")
        
        # Generate speech
        audio_data = tts_handler.text_to_speech(
            text=text.strip(),
            npc_name=npc_name,
            speed=speed,
            cache=use_cache
        )
        
        # Return audio stream
        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename={npc_name}_speech.mp3",
                "Cache-Control": "public, max-age=3600" if use_cache else "no-cache"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating speech: {str(e)}")

@chat_router.delete("/chat/tts-cache", response_model=Dict[str, Any])
async def clear_tts_cache(npc_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Clear TTS audio cache
    
    Args:
        npc_name: Optional NPC name to clear specific cache
        
    Returns:
        Cache clear status
    """
    try:
        deleted_files = tts_handler.clear_cache(npc_name)
        
        return {
            "message": f"TTS cache cleared successfully",
            "deleted_files": deleted_files,
            "npc_filter": npc_name if npc_name else "all"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing cache: {str(e)}")

@chat_router.get("/chat/tts-status", response_model=Dict[str, Any])
async def get_tts_status() -> Dict[str, Any]:
    """
    Get TTS system status
    
    Returns:
        TTS system status and cache info
    """
    try:
        cache_size = tts_handler.get_cache_size()
        cache_size_mb = cache_size / (1024 * 1024)
        
        return {
            "tts_system": "operational",
            "cache_size_bytes": cache_size,
            "cache_size_mb": round(cache_size_mb, 2),
            "supported_languages": ["it"],
            "default_speed": 1.15,
            "features": {
                "caching": True,
                "speed_adjustment": True,
                "segmentation": True,
                "preprocessing": True
            }
        }
    except Exception as e:
        return {
            "tts_system": "error",
            "error": str(e)
        }

@chat_router.post("/chat/{npc_id}/quick-test", response_model=Dict[str, Any])
async def quick_chat_test(npc_id: int) -> Dict[str, Any]:
    """
    Quick test conversation with an NPC using a predefined message
    Useful for testing NPC responses without saving to history
    
    Args:
        npc_id: Database ID of the NPC
        
    Returns:
        Test conversation result
    """
    test_message = "Ciao! Come stai oggi? Parlami di te."
    
    try:
        chat_handler = get_chat_handler()
        result = chat_handler.send_message(
            npc_id=npc_id,
            user_message=test_message,
            save_history=False  # Don't save test conversations
        )
        
        if not result["success"]:
            status_code = 404 if "not found" in result["error"].lower() else 503
            raise HTTPException(status_code=status_code, detail=result["error"])
        
        return {
            "test_type": "quick_chat_test",
            "test_message": test_message,
            "npc": result["npc"],
            "response": result["conversation"]["npc_response"],
            "response_time": result["conversation"]["response_time_seconds"],
            "note": "This conversation was not saved to history"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in quick test: {str(e)}")

# STEP 4 CHAT API ENDPOINTS NOTES:
#
# ✅ Core chat functionality implemented:
# - POST /api/chat/start - Initialize conversation with NPC
# - POST /api/chat/{id}/message - Send message and get AI response
# - GET /api/chat/{id}/history - Retrieve conversation history
# - DELETE /api/chat/{id}/history - Clear conversation history
#
# ✅ Advanced features:
# - POST /api/chat/batch-message - Send same message to multiple NPCs
# - GET /api/chat/status - System status including Ollama connectivity
# - GET /api/chat/models - Available Ollama models
# - POST /api/chat/{id}/quick-test - Quick test without saving history
#
# ✅ Integration and validation:
# - Pydantic models for request validation
# - Message length limits (1-1000 characters)
# - Batch limits (max 10 NPCs)
# - Comprehensive error handling with appropriate HTTP codes
# - Optional history saving for privacy/testing
#
# ✅ Error handling matrix:
# - 400: Bad request (invalid message, too long, etc.)
# - 404: NPC not found
# - 503: Ollama server unavailable
# - 500: Internal server errors
#
# Ready for frontend integration:
# - All endpoints return structured JSON responses
# - Response time tracking for performance monitoring
# - Detailed error messages for debugging
# - Conversation metadata for UI display
#
# Complete API is now ready for STEP 5 frontend development!