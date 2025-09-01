"""
Fix encoding issues in prompt templates
"""

import sqlite3

def fix_templates():
    """
    Clean and fix encoding in prompt templates
    """
    conn = sqlite3.connect('database/npcs_v2.db')
    cursor = conn.cursor()
    
    # Get all templates
    cursor.execute("SELECT id, testo_prompt FROM prompt_templates")
    templates = cursor.fetchall()
    
    fixed_count = 0
    
    for template_id, text in templates:
        # Clean text - remove problematic characters
        cleaned = text
        
        # Common replacements for Italian text
        replacements = {
            'à': 'a\'',
            'è': 'e\'',
            'é': 'e\'',
            'ì': 'i\'',
            'ò': 'o\'',
            'ù': 'u\'',
            'È': 'E\'',
            'À': 'A\'',
            'Ò': 'O\'',
            'Ì': 'I\'',
            'Ù': 'U\'',
            '…': '...',
            '"': '"',
            '"': '"',
            ''': "'",
            ''': "'",
            '–': '-',
            '—': '-',
            '•': '*'
        }
        
        for old, new in replacements.items():
            cleaned = cleaned.replace(old, new)
        
        # Further cleaning - ensure ASCII compatibility where possible
        cleaned = cleaned.encode('ascii', errors='ignore').decode('ascii')
        
        # Update if changed
        if cleaned != text:
            cursor.execute("UPDATE prompt_templates SET testo_prompt = ? WHERE id = ?", (cleaned, template_id))
            fixed_count += 1
            print(f"Fixed template {template_id}")
    
    conn.commit()
    
    # Now regenerate all NPC prompts
    cursor.execute("SELECT id, nome FROM npcs")
    npcs = cursor.fetchall()
    
    print(f"\nFixed {fixed_count} templates")
    print(f"Now regenerating {len(npcs)} NPC prompts...")
    
    conn.close()
    
    # Use NPC class to regenerate prompts
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from backend.models.npc import NPC
    
    for npc_id, nome in npcs:
        try:
            npc = NPC.load_by_id(npc_id)
            if npc:
                npc.generate_system_prompt()
                npc.save()
                print(f"Regenerated: {nome}")
        except Exception as e:
            print(f"Error with {nome}: {e}")
    
    print("\nDone!")

if __name__ == "__main__":
    fix_templates()