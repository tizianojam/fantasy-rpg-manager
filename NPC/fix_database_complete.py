"""
Complete database fix - remove all non-ASCII characters
"""

import sqlite3
import re

def clean_text(text):
    """Remove all non-ASCII characters and clean text"""
    if not text:
        return text
    
    # Keep only ASCII printable characters and basic whitespace
    cleaned = ''.join(char if ord(char) < 128 else ' ' for char in text)
    
    # Clean up multiple spaces
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    return cleaned.strip()

def fix_database():
    """Fix all text fields in the database"""
    conn = sqlite3.connect('database/npcs_v2.db')
    cursor = conn.cursor()
    
    print("Fixing NPCs table...")
    # Fix NPCs
    cursor.execute("SELECT id, nome, background, fazione, location, plot, system_prompt FROM npcs")
    npcs = cursor.fetchall()
    
    for npc_id, nome, background, fazione, location, plot, system_prompt in npcs:
        cleaned_nome = clean_text(nome)
        cleaned_background = clean_text(background) if background else None
        cleaned_fazione = clean_text(fazione) if fazione else None
        cleaned_location = clean_text(location) if location else None
        cleaned_plot = clean_text(plot) if plot else None
        cleaned_prompt = clean_text(system_prompt) if system_prompt else None
        
        cursor.execute("""
            UPDATE npcs 
            SET nome = ?, background = ?, fazione = ?, location = ?, plot = ?, system_prompt = ?
            WHERE id = ?
        """, (cleaned_nome, cleaned_background, cleaned_fazione, cleaned_location, cleaned_plot, cleaned_prompt, npc_id))
        
        print(f"  Fixed NPC {npc_id}: {cleaned_nome}")
    
    print("\nFixing prompt templates...")
    # Fix prompt templates
    cursor.execute("SELECT id, testo_prompt, descrizione FROM prompt_templates")
    templates = cursor.fetchall()
    
    for template_id, testo, descrizione in templates:
        cleaned_testo = clean_text(testo)
        cleaned_desc = clean_text(descrizione) if descrizione else None
        
        cursor.execute("""
            UPDATE prompt_templates 
            SET testo_prompt = ?, descrizione = ?
            WHERE id = ?
        """, (cleaned_testo, cleaned_desc, template_id))
    
    print(f"  Fixed {len(templates)} templates")
    
    conn.commit()
    conn.close()
    
    print("\nNow regenerating all NPC prompts with clean data...")
    
    # Regenerate all prompts
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from backend.models.npc import NPC
    
    conn = sqlite3.connect('database/npcs_v2.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM npcs")
    npcs = cursor.fetchall()
    conn.close()
    
    for npc_id, nome in npcs:
        try:
            npc = NPC.load_by_id(npc_id)
            if npc:
                npc.generate_system_prompt()
                npc.save()
                print(f"  Regenerated: {nome}")
        except Exception as e:
            print(f"  Error with {nome}: {e}")
    
    print("\nDatabase completely fixed!")

if __name__ == "__main__":
    fix_database()