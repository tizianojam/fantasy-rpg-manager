"""
Debug API endpoint per tracciare il problema
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.utils.chat_handler import get_chat_handler
import json

def debug_api_call():
    """Simula esattamente quello che fa l'API web"""
    
    # Simula i parametri che arrivano dall'API
    npc_id = 13  # Balrog
    message = "ciao"
    
    print(f"=== DEBUG API CALL ===")
    print(f"NPC ID: {npc_id}")
    print(f"Message: '{message}'")
    
    try:
        # Esattamente come nell'API
        chat_handler = get_chat_handler()
        
        print("Getting chat handler... OK")
        
        # Simula ChatMessageModel
        class MockMessageData:
            def __init__(self):
                self.message = message
                self.save_history = True
        
        message_data = MockMessageData()
        
        print(f"Calling send_message with message: '{message_data.message}'")
        
        # Chiamata identica all'API
        result = chat_handler.send_message(
            npc_id=npc_id,
            user_message=message_data.message,
            save_history=message_data.save_history
        )
        
        print(f"Result success: {result['success']}")
        
        if result["success"]:
            print("✅ SUCCESS!")
            print(f"Response: {result['conversation']['npc_response'][:100]}...")
            return True
        else:
            print(f"❌ FAILED: {result['error']}")
            return False
            
    except Exception as e:
        print(f"🔥 EXCEPTION: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = debug_api_call()
    print(f"\nFINAL RESULT: {'SUCCESS' if success else 'FAILED'}")