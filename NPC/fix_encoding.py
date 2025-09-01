"""
Fix encoding issues in NPC system prompts
"""

import sqlite3
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from backend.models.npc import NPC

def fix_encoding():
    """
    Regenerate all system prompts to fix encoding issues
    """
    print("Fixing encoding issues in system prompts...")
    
    # Get all NPCs
    conn = sqlite3.connect('database/npcs_v2.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM npcs")
    npcs = cursor.fetchall()
    conn.close()
    
    fixed_count = 0
    error_count = 0
    
    for npc_id, nome in npcs:
        try:
            # Load NPC using the ORM
            npc = NPC.load_by_id(npc_id)
            if npc:
                # Regenerate system prompt (this will clean encoding)
                npc.generate_system_prompt()
                
                # Save with regenerated prompt
                if npc.save():
                    print(f"✓ Fixed: {nome}")
                    fixed_count += 1
                else:
                    print(f"✗ Failed to save: {nome}")
                    error_count += 1
            else:
                print(f"✗ Could not load: {nome}")
                error_count += 1
                
        except Exception as e:
            print(f"✗ Error with {nome}: {str(e)}")
            error_count += 1
    
    print(f"\n=== RESULTS ===")
    print(f"Fixed: {fixed_count} NPCs")
    print(f"Errors: {error_count} NPCs")
    print(f"Total: {len(npcs)} NPCs")
    
    return fixed_count > 0

if __name__ == "__main__":
    success = fix_encoding()
    sys.exit(0 if success else 1)