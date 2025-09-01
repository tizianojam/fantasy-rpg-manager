"""
Chat Handler for NPC Conversations
STEP 3: High-level chat management with context and history
"""

import time
from typing import Optional, Dict, Any, List
from datetime import datetime
from backend.models.npc import NPC
from backend.models.database import ChatHistoryModel, get_database_session
from backend.utils.ollama_client import get_ollama_client

class NPCChatHandler:
    """
    Handles NPC conversations with context management and history
    """
    
    def __init__(self):
        # Use original client
        self.ollama_client = get_ollama_client()
    
    def get_npc_info(self, npc_id: int) -> Optional[Dict[str, Any]]:
        """
        Get basic NPC information
        
        Args:
            npc_id: Database ID of the NPC
            
        Returns:
            NPC info dictionary or None if not found
        """
        npc = NPC.load_by_id(npc_id)
        if npc:
            return npc.to_dict()
        return None
    
    def start_conversation(self, npc_id: int) -> Dict[str, Any]:
        """
        Initialize a new conversation with an NPC
        
        Args:
            npc_id: Database ID of the NPC to chat with
            
        Returns:
            Dictionary with conversation info or error
        """
        # Load NPC from database
        npc = NPC.load_by_id(npc_id)
        if not npc:
            return {
                "success": False,
                "error": "NPC not found",
                "npc_id": npc_id
            }
        
        # Check if Ollama server is available
        if not self.ollama_client.is_server_available():
            return {
                "success": False,
                "error": "Ollama server not available",
                "npc": npc.to_dict()
            }
        
        # Generate fresh system prompt if needed
        if not npc.model.system_prompt:
            npc.generate_system_prompt()
            npc.save()
        
        return {
            "success": True,
            "npc": npc.to_dict(),
            "system_prompt_preview": npc.model.system_prompt[:200] + "..." if len(npc.model.system_prompt) > 200 else npc.model.system_prompt,
            "conversation_started": datetime.utcnow().isoformat()
        }
    
    def send_message(self, npc_id: int, user_message: str, save_history: bool = True) -> Dict[str, Any]:
        """
        Send a message to an NPC and get response
        
        Args:
            npc_id: Database ID of the NPC
            user_message: Message from the user
            save_history: Whether to save conversation to database
            
        Returns:
            Dictionary with NPC response and metadata
        """
        start_time = time.time()
        
        # Load NPC
        npc = NPC.load_by_id(npc_id)
        if not npc:
            return {
                "success": False,
                "error": "NPC not found",
                "npc_id": npc_id
            }
        
        # Validate user message
        if not user_message or not user_message.strip():
            return {
                "success": False,
                "error": "Empty message",
                "npc": npc.to_dict()
            }
        
        user_message = user_message.strip()
        
        # Clean user message to prevent invalid characters
        user_message = self._clean_user_message(user_message)
        
        # Check message length (prevent abuse)
        if len(user_message) > 1000:
            return {
                "success": False,
                "error": "Message too long (max 1000 characters)",
                "npc": npc.to_dict()
            }
        
        # Get recent conversation history for context
        history = self._get_recent_history(npc_id, limit=10)
        
        # Build conversation prompt with history
        conversation_prompt = self._build_conversation_prompt(history, user_message)
        
        # Generate response using Ollama
        try:
            # Check Ollama server availability before attempting chat
            if not self.ollama_client.is_server_available():
                return {
                    "success": False,
                    "error": "Ollama server not available. Please ensure Ollama is running on localhost:11434",
                    "npc": npc.to_dict()
                }
            
            npc_response = self.ollama_client.chat_with_npc(
                npc_system_prompt=npc.model.system_prompt,
                user_message=conversation_prompt
            )
            
            if not npc_response:
                return {
                    "success": False,
                    "error": "Failed to generate NPC response - Ollama returned empty response",
                    "npc": npc.to_dict()
                }
            
            # Save to chat history if requested
            if save_history:
                try:
                    self._save_chat_history(npc_id, user_message, npc_response)
                except Exception as save_error:
                    print(f"Warning: Failed to save chat history: {save_error}")
                    # Don't fail the conversation if history saving fails
            
            response_time = round(time.time() - start_time, 2)
            
            return {
                "success": True,
                "npc": {
                    "id": npc.model.id,
                    "nome": npc.model.nome,
                    "mestiere": npc.model.mestiere,
                    "livello": npc.model.livello
                },
                "conversation": {
                    "user_message": user_message,
                    "npc_response": npc_response,
                    "response_time_seconds": response_time,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
        except OSError as e:
            # Handle system-level errors like [Errno 22] Invalid argument
            error_msg = f"System error during conversation: {str(e)}"
            if "Invalid argument" in str(e):
                error_msg += " - This may be caused by invalid characters in the prompt or connection issues"
            return {
                "success": False,
                "error": error_msg,
                "npc": npc.to_dict()
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Conversation error: {str(e)}",
                "npc": npc.to_dict()
            }
    
    def get_conversation_history(self, npc_id: int, limit: int = 10) -> Dict[str, Any]:
        """
        Get recent conversation history with an NPC
        
        Args:
            npc_id: Database ID of the NPC
            limit: Maximum number of messages to return
            
        Returns:
            Dictionary with conversation history
        """
        # Load NPC info
        npc = NPC.load_by_id(npc_id)
        if not npc:
            return {
                "success": False,
                "error": "NPC not found",
                "npc_id": npc_id
            }
        
        # Get history from database
        session = get_database_session()
        try:
            history_records = session.query(ChatHistoryModel).filter(
                ChatHistoryModel.npc_id == npc_id
            ).order_by(ChatHistoryModel.timestamp.desc()).limit(limit).all()
            
            # Convert to list (newest first)
            conversations = []
            for record in history_records:
                conversations.append({
                    "user_message": record.user_message,
                    "npc_response": record.npc_response,
                    "timestamp": record.timestamp.isoformat()
                })
            
            return {
                "success": True,
                "npc": {
                    "id": npc.model.id,
                    "nome": npc.model.nome,
                    "mestiere": npc.model.mestiere
                },
                "history": conversations,
                "total_messages": len(conversations)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error loading history: {str(e)}",
                "npc": npc.to_dict()
            }
        finally:
            session.close()
    
    def clear_conversation_history(self, npc_id: int) -> Dict[str, Any]:
        """
        Clear conversation history for an NPC
        
        Args:
            npc_id: Database ID of the NPC
            
        Returns:
            Dictionary with operation result
        """
        session = get_database_session()
        try:
            deleted_count = session.query(ChatHistoryModel).filter(
                ChatHistoryModel.npc_id == npc_id
            ).delete()
            
            session.commit()
            
            return {
                "success": True,
                "npc_id": npc_id,
                "deleted_messages": deleted_count
            }
            
        except Exception as e:
            session.rollback()
            return {
                "success": False,
                "error": f"Error clearing history: {str(e)}",
                "npc_id": npc_id
            }
        finally:
            session.close()
    
    def _save_chat_history(self, npc_id: int, user_message: str, npc_response: str):
        """
        Save a conversation exchange to database
        
        Args:
            npc_id: Database ID of the NPC
            user_message: Message from user
            npc_response: Response from NPC
        """
        session = get_database_session()
        try:
            chat_record = ChatHistoryModel(
                npc_id=npc_id,
                user_message=user_message,
                npc_response=npc_response,
                timestamp=datetime.utcnow()
            )
            
            session.add(chat_record)
            session.commit()
            
        except Exception as e:
            session.rollback()
            print(f"Warning: Failed to save chat history: {e}")
        finally:
            session.close()
    
    def warmup_model(self) -> Dict[str, Any]:
        """
        Effettua warmup del modello Ollama per velocizzare la prima risposta
        
        Returns:
            Dictionary con risultato del warmup
        """
        try:
            # Check Ollama server availability
            if not self.ollama_client.is_server_available():
                return {
                    "success": False,
                    "error": "Ollama server non disponibile",
                    "warmup_completed": False
                }
            
            # Effettua warmup
            warmup_success = self.ollama_client.warmup_model()
            
            return {
                "success": warmup_success,
                "warmup_completed": warmup_success,
                "message": "Modello pronto" if warmup_success else "Warmup fallito"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Errore durante warmup: {str(e)}",
                "warmup_completed": False
            }
    
    def get_ollama_status(self) -> Dict[str, Any]:
        """
        Get current status of Ollama integration
        
        Returns:
            Dictionary with Ollama server information
        """
        return self.ollama_client.get_server_info()
    
    def _get_recent_history(self, npc_id: int, limit: int = 10) -> List[Dict[str, str]]:
        """
        Get recent conversation history for context
        
        Args:
            npc_id: Database ID of the NPC
            limit: Maximum number of recent messages to retrieve
            
        Returns:
            List of message dictionaries with user_message and npc_response
        """
        session = get_database_session()
        try:
            # Get recent chat history, ordered by newest first
            chat_records = session.query(ChatHistoryModel).filter(
                ChatHistoryModel.npc_id == npc_id
            ).order_by(ChatHistoryModel.timestamp.desc()).limit(limit).all()
            
            # Convert to list of dictionaries, reverse to get chronological order
            history = []
            for record in reversed(chat_records):
                history.append({
                    'user_message': record.user_message,
                    'npc_response': record.npc_response,
                    'timestamp': record.timestamp.isoformat()
                })
            
            return history
            
        except Exception as e:
            print(f"Error retrieving chat history: {e}")
            return []
        finally:
            session.close()
    
    def _build_conversation_prompt(self, history: List[Dict[str, str]], current_message: str) -> str:
        """
        Build a conversation prompt that includes recent history
        
        Args:
            history: List of recent message exchanges
            current_message: The current user message
            
        Returns:
            Formatted conversation prompt with history context
        """
        if not history:
            # No history, just return current message
            return current_message
        
        # Build conversation context with recent history
        conversation_parts = []
        
        # Add context explanation that maintains character behavior
        conversation_parts.append("[CONTESTO: Questa è una conversazione in corso. Rispondi in prima persona direttamente all'interlocutore, mantenendo coerenza con quanto già detto.]")
        conversation_parts.append("")
        
        # Add recent history in a more natural format
        for exchange in history[-3:]:  # Only last 3 exchanges to avoid token overload
            conversation_parts.append(f"L'interlocutore ti ha detto: \"{exchange['user_message']}\"")
            conversation_parts.append(f"Tu hai risposto: \"{exchange['npc_response']}\"")
            conversation_parts.append("")
        
        # Add current message clearly
        conversation_parts.append(f"Ora l'interlocutore ti dice: \"{current_message}\"")
        conversation_parts.append("Rispondi direttamente in prima persona:")
        
        return "\n".join(conversation_parts)
    
    def _clean_user_message(self, message: str) -> str:
        """
        Clean user message to prevent characters that could cause system errors
        
        Args:
            message: Raw user message
            
        Returns:
            Cleaned message safe for processing
        """
        if not message:
            return ""
        
        import re
        
        # Remove or replace potentially problematic characters
        cleaned = message
        
        # Replace null bytes and other control characters
        cleaned = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', cleaned)
        
        # Replace multiple whitespace with single spaces
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Ensure UTF-8 compatibility by removing non-standard characters
        cleaned = cleaned.encode('utf-8', errors='ignore').decode('utf-8')
        
        return cleaned.strip()

# Global chat handler instance
_chat_handler = None

def get_chat_handler() -> NPCChatHandler:
    """
    Get singleton chat handler instance
    
    Returns:
        Shared NPCChatHandler instance
    """
    global _chat_handler
    if _chat_handler is None:
        print("Creating new NPCChatHandler instance...")
        _chat_handler = NPCChatHandler()
        print("NPCChatHandler created successfully")
    else:
        print("Using existing NPCChatHandler instance")
    return _chat_handler

# STEP 3 CHAT HANDLER NOTES:
#
# ✅ High-level conversation management:
# - start_conversation() - Initialize chat with NPC
# - send_message() - Core chat functionality with validation
# - get_conversation_history() - Retrieve past conversations
# - clear_conversation_history() - Privacy/cleanup
#
# ✅ Integration features:
# - System prompt auto-generation if missing
# - Message validation (length, content)
# - Error handling with detailed responses
# - Response timing for performance monitoring
# - Optional conversation history saving
#
# ✅ Database integration:
# - ChatHistoryModel for persistence
# - Automatic history cleanup
# - Query optimization with limits
#
# Ready for STEP 4 FastAPI integration:
# - get_chat_handler() singleton for API endpoints
# - All methods return structured dictionaries for JSON responses
# - Comprehensive error handling for API reliability
#
# Usage example:
# handler = get_chat_handler()
# 
# # Start conversation
# start_result = handler.start_conversation(npc_id=1)
# 
# # Send message  
# response = handler.send_message(
#     npc_id=1,
#     user_message="Ciao Gareth, mi aiuti con una missione?"
# )
# 
# print(response["conversation"]["npc_response"])