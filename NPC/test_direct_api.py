"""
Test diretto dell'API senza FastAPI
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.utils.chat_handler import NPCChatHandler

def test_direct_api():
    """Test diretto dell'handler senza passare per FastAPI"""
    
    handler = NPCChatHandler()
    
    try:
        print("=== TEST DIRETTO API SENZA FASTAPI ===")
        
        # Test start conversation
        print("1. Testing start conversation...")
        start_result = handler.start_conversation(17)  # Pietro
        print(f"Start result: {start_result['success']}")
        
        if not start_result['success']:
            print(f"Start failed: {start_result['error']}")
            return False
        
        # Test send message
        print("2. Testing send message...")
        message_result = handler.send_message(17, "ciao pietro", save_history=False)
        print(f"Message result: {message_result['success']}")
        
        if message_result['success']:
            print(f"Response: {message_result['conversation']['npc_response'][:100]}...")
            return True
        else:
            print(f"Message failed: {message_result['error']}")
            return False
            
    except Exception as e:
        print(f"Direct API test exception: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_direct_api()
    print(f"\nDIRECT API TEST: {'SUCCESS' if success else 'FAILED'}")