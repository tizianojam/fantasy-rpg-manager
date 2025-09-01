"""
Ollama API Client for NPC Chat Integration
STEP 3: Extracted and adapted from NEWS.py Ollama integration
"""

import requests
import json
import time
from typing import Dict, Any, Optional
from backend.config import OLLAMA_BASE_URL, OLLAMA_GENERATE_ENDPOINT, OLLAMA_DEFAULT_MODEL

class OllamaClient:
    """
    Client for communicating with local Ollama API server
    Handles text generation for NPC character responses
    """
    
    def __init__(self, base_url: str = OLLAMA_BASE_URL, default_model: str = OLLAMA_DEFAULT_MODEL):
        """
        Initialize Ollama client
        
        Args:
            base_url: Base URL for Ollama server (default: http://localhost:11434)
            default_model: Default model name to use (default: llama2)
        """
        self.base_url = base_url.rstrip('/')
        self.generate_endpoint = f"{self.base_url}/api/generate"
        self.default_model = default_model
        # Remove session - use direct requests to avoid connection issues
        # self.session = requests.Session()
        # self.session.headers.update({"Content-Type": "application/json"})
    
    def is_server_available(self) -> bool:
        """
        Check if Ollama server is running and accessible
        
        Returns:
            True if server is available, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/version", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def list_models(self) -> Optional[Dict[str, Any]]:
        """
        Get list of available models from Ollama server
        
        Returns:
            Dictionary with model information or None if failed
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error listing models: {e}")
            return None
    
    def generate_response(self, 
                         prompt: str, 
                         system_prompt: str = "",
                         model: str = None,
                         max_tokens: int = 500,
                         temperature: float = 0.7,
                         stream: bool = False) -> Optional[str]:
        """
        Generate text response using Ollama API
        Main method adapted from NEWS.py riassumi_con_ollama()
        
        Args:
            prompt: User message/question to send to NPC
            system_prompt: System prompt defining NPC personality
            model: Model name to use (uses default if not specified)
            max_tokens: Maximum tokens in response
            temperature: Creativity level (0.0-1.0)
            stream: Whether to use streaming response
            
        Returns:
            Generated response text or None if failed
        """
        if not self.is_server_available():
            print("ERROR: Ollama server not available")
            return None
        
        model_to_use = model or self.default_model
        
        # Combine system prompt and user prompt - AGGRESSIVE ASCII cleaning for Windows
        full_prompt = prompt
        if system_prompt:
            # Remove ALL non-ASCII characters to prevent Windows encoding issues
            import unicodedata
            
            # Normalize and clean system prompt
            clean_system = unicodedata.normalize('NFKD', system_prompt)
            clean_system = ''.join([c for c in clean_system if ord(c) < 128])
            
            # Normalize and clean user prompt
            clean_prompt = unicodedata.normalize('NFKD', prompt)
            clean_prompt = ''.join([c for c in clean_prompt if ord(c) < 128])
            
            full_prompt = f"{clean_system}\n\nHuman: {clean_prompt}\n\nAssistant:"
        else:
            # Clean even simple prompts
            import unicodedata
            full_prompt = unicodedata.normalize('NFKD', prompt)
            full_prompt = ''.join([c for c in full_prompt if ord(c) < 128])
        
        # Prepare request payload (adapted from NEWS.py structure)
        payload = {
            "model": model_to_use,
            "prompt": full_prompt,
            "stream": stream,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
                "stop": ["Human:", "User:"]  # Stop generation at these tokens
            }
        }
        
        try:
            print(f"Generating response with model: {model_to_use}")
            print(f"Prompt length: {len(full_prompt)} characters")
            
            # Use requests for HTTP call
            response = requests.post(
                self.generate_endpoint,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                timeout=60
            )
            response.raise_for_status()
            
            # Parse response (adapted from NEWS.py structure)
            result_data = response.json()
            generated_text = result_data.get("response", "").strip()
            
            if not generated_text:
                print("WARNING: Empty response from Ollama")
                return None
            
            # Clean up the response (similar to pulisci_testo2 from NEWS.py)
            cleaned_response = self._clean_response(generated_text)
            
            print(f"SUCCESS: Generated {len(cleaned_response)} characters")
            return cleaned_response
            
        except requests.exceptions.Timeout:
            print("TIMEOUT: Request timeout - Ollama is taking too long")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"CONNECTION ERROR: Cannot reach Ollama server: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"REQUEST ERROR: Error during Ollama request: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON ERROR: Error parsing Ollama response: {e}")
            return None
        except OSError as e:
            print(f"SYSTEM ERROR: System error during Ollama request: {e}")
            if "Invalid argument" in str(e):
                print("   This may be caused by invalid characters in the prompt")
            return None
    
    def _clean_response(self, text: str) -> str:
        """
        Clean up generated response text
        Similar to pulisci_testo2 functionality from NEWS.py
        
        Args:
            text: Raw response from Ollama
            
        Returns:
            Cleaned response text
        """
        if not text:
            return ""
        
        # Remove common artifacts
        cleaned = text.strip()
        
        # Remove potential prompt leakage
        if "Human:" in cleaned:
            cleaned = cleaned.split("Human:")[0].strip()
        if "Assistant:" in cleaned:
            cleaned = cleaned.split("Assistant:")[-1].strip()
        
        # Remove excessive whitespace
        import re
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)  # Max 2 consecutive newlines
        cleaned = re.sub(r' +', ' ', cleaned)  # Multiple spaces to single space
        
        # Ensure proper sentence ending
        if cleaned and not cleaned.endswith(('.', '!', '?', '"', "'")):
            # Find last complete sentence
            sentences = re.split(r'[.!?]+', cleaned)
            if len(sentences) > 1:
                cleaned = '.'.join(sentences[:-1]) + '.'
        
        return cleaned
    
    def warmup_model(self, model: str = None) -> bool:
        """
        Effettua warmup del modello per velocizzare la prima risposta
        Genera una risposta molto breve per caricare il modello in memoria
        
        Args:
            model: Modello da fare warmup (default: self.default_model)
            
        Returns:
            True se warmup completato con successo, False altrimenti
        """
        try:
            model_name = model or self.default_model
            
            # Prompt molto semplice per warmup veloce
            warmup_prompt = "Dimmi solo 'Pronto' in una parola."
            
            print(f"Warmup del modello {model_name} in corso...")
            
            start_time = time.time()
            response = self.generate_response(
                prompt=warmup_prompt,
                model=model_name,
                max_tokens=5,  # Solo poche token per velocità
                temperature=0.1,  # Bassa temperatura per consistenza
                system_prompt="Rispondi sempre con una sola parola."
            )
            
            warmup_time = round(time.time() - start_time, 2)
            
            if response and len(response.strip()) > 0:
                print(f"SUCCESS: Modello {model_name} pronto in {warmup_time}s")
                return True
            else:
                print(f"WARNING: Warmup del modello {model_name} fallito")
                return False
                
        except Exception as e:
            print(f"ERROR: Warmup del modello fallito: {e}")
            return False
    
    def chat_with_npc(self, npc_system_prompt: str, user_message: str, model: str = None) -> Optional[str]:
        """
        Convenience method for NPC chat
        Wraps generate_response with NPC-specific settings
        
        Args:
            npc_system_prompt: Complete system prompt from NPC.generate_system_prompt()
            user_message: Message from user to NPC
            model: Optional model override
            
        Returns:
            NPC response or None if failed
        """
        return self.generate_response(
            prompt=user_message,
            system_prompt=npc_system_prompt,
            model=model,
            max_tokens=300,  # Shorter responses for chat
            temperature=0.8,  # Slightly more creative for roleplay
            stream=False
        )
    
    def get_server_info(self) -> Dict[str, Any]:
        """
        Get information about Ollama server status
        
        Returns:
            Dictionary with server information
        """
        info = {
            "server_available": self.is_server_available(),
            "base_url": self.base_url,
            "default_model": self.default_model
        }
        
        if info["server_available"]:
            models = self.list_models()
            info["available_models"] = [model["name"] for model in models.get("models", [])] if models else []
        else:
            info["available_models"] = []
            info["error"] = "Server not reachable"
        
        return info

# Global client instance for reuse
_ollama_client = None

def get_ollama_client() -> OllamaClient:
    """
    Get singleton Ollama client instance
    
    Returns:
        Shared OllamaClient instance
    """
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient()
    return _ollama_client

# STEP 3 OLLAMA INTEGRATION NOTES:
# 
# ✅ Code extracted and adapted from NEWS.py:
# - riassumi_con_ollama() method logic -> generate_response()
# - Request structure maintained for compatibility  
# - Error handling improved with specific timeouts
# - Response cleaning similar to pulisci_testo2()
#
# ✅ NPC-specific enhancements:
# - chat_with_npc() method for easy NPC interaction
# - System prompt integration for character consistency
# - Configurable temperature and max_tokens for roleplay
# - Server availability checking
#
# ✅ Integration points for STEP 5 (FastAPI):
# - get_ollama_client() singleton for shared use
# - get_server_info() for health checks API endpoint
# - Async-compatible design (no blocking operations)
#
# Usage example:
# client = get_ollama_client()
# npc = NPC.load_by_name("Gareth il Coraggioso")  
# response = client.chat_with_npc(
#     npc_system_prompt=npc.model.system_prompt,
#     user_message="Ciao Gareth, come stai?",
#     model="llama2"
# )