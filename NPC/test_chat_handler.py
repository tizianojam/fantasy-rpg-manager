"""
Test del chat handler direttamente
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.utils.chat_handler import NPCChatHandler

def test_chat_handler():
    """Test del chat handler direttamente"""
    
    handler = NPCChatHandler()
    
    try:
        print("Testing chat handler...")
        
        # Start conversation first
        start_result = handler.start_conversation(17)  # Pietro
        print(f"Start conversation: {start_result['success']}")
        
        if not start_result['success']:
            print(f"Error starting: {start_result.get('error')}")
            return False
        
        # Send message
        result = handler.send_message(17, "Ciao, chi sei?", save_history=False)
        print(f"Send message: {result['success']}")
        
        if result['success']:
            print(f"Response: {result['conversation']['npc_response'][:100]}...")
            return True
        else:
            print(f"Error: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_chat_handler()
    print("RESULT:", "SUCCESS" if success else "FAILED")