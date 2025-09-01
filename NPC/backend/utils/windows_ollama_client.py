"""
Windows-compatible Ollama client using urllib instead of requests
"""

import urllib.request
import urllib.parse
import json
import time
from typing import Optional

class WindowsOllamaClient:
    """
    Windows-compatible Ollama client that avoids [Errno 22] socket issues
    """
    
    def __init__(self, base_url: str = "http://localhost:11434", default_model: str = "gemma2:9b-instruct-q4_K_M"):
        self.base_url = base_url.rstrip('/')
        self.generate_endpoint = f"{self.base_url}/api/generate"
        self.default_model = default_model
        # Don't print anything to avoid Windows encoding issues
        # print("*** WINDOWS OLLAMA CLIENT INITIALIZED ***")
    
    def is_server_available(self) -> bool:
        """Check if Ollama server is running"""
        try:
            with urllib.request.urlopen(f"{self.base_url}/api/version", timeout=5) as response:
                return response.status == 200
        except:
            return False
    
    def generate_response(self, prompt: str, system_prompt: str = "", max_tokens: int = 300, temperature: float = 0.8) -> Optional[str]:
        """Generate response using urllib instead of requests"""
        
        if not self.is_server_available():
            print("ERROR: Ollama server not available")
            return None
        
        # Clean prompts aggressively for Windows
        full_prompt = prompt
        if system_prompt:
            # Remove ALL non-ASCII characters
            clean_system = ''.join(c for c in system_prompt if ord(c) < 128)
            clean_prompt = ''.join(c for c in prompt if ord(c) < 128)
            full_prompt = f"{clean_system}\n\nHuman: {clean_prompt}\n\nAssistant:"
        else:
            full_prompt = ''.join(c for c in prompt if ord(c) < 128)
        
        payload = {
            "model": self.default_model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
                "stop": ["Human:", "User:"]
            }
        }
        
        try:
            # Removed print statements to avoid encoding issues in FastAPI
            pass
            
            # Convert to JSON and encode as bytes
            json_data = json.dumps(payload, ensure_ascii=True).encode('utf-8')
            
            # Create request with urllib
            req = urllib.request.Request(
                self.generate_endpoint,
                data=json_data,
                headers={
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                }
            )
            
            # Send request with timeout
            with urllib.request.urlopen(req, timeout=60) as response:
                if response.status != 200:
                    print(f"HTTP Error: {response.status}")
                    return None
                
                # Read and decode response
                response_data = response.read().decode('utf-8')
                result = json.loads(response_data)
                
                generated_text = result.get("response", "").strip()
                if not generated_text:
                    # Removed print to avoid encoding issues in FastAPI
                    return None
                
                # Clean response
                cleaned = self._clean_response(generated_text)
                # Removed print to avoid encoding issues in FastAPI
                return cleaned
                
        except Exception as e:
            # Removed print to avoid encoding issues in FastAPI
            return None
    
    def _clean_response(self, text: str) -> str:
        """Clean generated response"""
        if not text:
            return ""
        
        cleaned = text.strip()
        
        # Remove prompt leakage
        if "Human:" in cleaned:
            cleaned = cleaned.split("Human:")[0].strip()
        if "Assistant:" in cleaned:
            cleaned = cleaned.split("Assistant:")[-1].strip()
        
        # Clean whitespace
        import re
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
        cleaned = re.sub(r' +', ' ', cleaned)
        
        return cleaned
    
    def chat_with_npc(self, npc_system_prompt: str, user_message: str) -> Optional[str]:
        """Convenience method for NPC chat"""
        return self.generate_response(
            prompt=user_message,
            system_prompt=npc_system_prompt,
            max_tokens=300,
            temperature=0.8
        )
    
    def warmup_model(self, model: str = None) -> bool:
        """Warmup model for faster response"""
        try:
            # Removed print to avoid encoding issues in FastAPI
            pass
            response = self.generate_response(
                prompt="Dimmi solo 'Pronto' in una parola.",
                max_tokens=5,
                temperature=0.1
            )
            return response is not None and len(response.strip()) > 0
        except Exception as e:
            # Removed print to avoid encoding issues in FastAPI
            return False
    
    def get_server_info(self) -> dict:
        """Get Ollama server information - Windows compatible"""
        try:
            server_available = self.is_server_available()
            
            return {
                "server_available": server_available,
                "base_url": self.base_url,
                "default_model": self.default_model,
                "available_models": [self.default_model] if server_available else [],
                "client_type": "WindowsOllamaClient"
            }
        except Exception as e:
            return {
                "server_available": False,
                "error": f"Windows Ollama client error: {str(e)}",
                "base_url": self.base_url,
                "client_type": "WindowsOllamaClient"
            }