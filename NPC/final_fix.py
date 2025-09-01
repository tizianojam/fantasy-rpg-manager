"""
Fix finale per rimuovere TUTTI i caratteri non-ASCII
"""

import sqlite3

def final_fix():
    """Rimozione finale di tutti i caratteri non-ASCII dal database"""
    
    conn = sqlite3.connect('database/npcs_v2.db')
    cursor = conn.cursor()
    
    # Fix system prompts direttamente nel database
    cursor.execute("SELECT id, system_prompt FROM npcs WHERE system_prompt IS NOT NULL")
    prompts = cursor.fetchall()
    
    print(f"Fixing {len(prompts)} system prompts...")
    
    for npc_id, system_prompt in prompts:
        if system_prompt:
            # Rimozione AGGRESSIVA di tutti i caratteri non-ASCII
            fixed = ''.join(c for c in system_prompt if ord(c) < 128)
            
            if fixed != system_prompt:
                cursor.execute("UPDATE npcs SET system_prompt = ? WHERE id = ?", (fixed, npc_id))
                print(f"  Fixed NPC {npc_id}")
    
    # Fix anche tutti i campi di testo
    text_fields = ['nome', 'background', 'fazione', 'location', 'plot']
    
    for field in text_fields:
        cursor.execute(f"SELECT id, {field} FROM npcs WHERE {field} IS NOT NULL")
        records = cursor.fetchall()
        
        for npc_id, text in records:
            if text:
                fixed = ''.join(c for c in text if ord(c) < 128)
                if fixed != text:
                    cursor.execute(f"UPDATE npcs SET {field} = ? WHERE id = ?", (fixed, npc_id))
    
    # Fix prompt templates
    cursor.execute("SELECT id, testo_prompt, descrizione FROM prompt_templates")
    templates = cursor.fetchall()
    
    for template_id, testo, desc in templates:
        fixed_testo = ''.join(c for c in testo if ord(c) < 128) if testo else None
        fixed_desc = ''.join(c for c in desc if ord(c) < 128) if desc else None
        
        if (fixed_testo != testo) or (fixed_desc != desc):
            cursor.execute("UPDATE prompt_templates SET testo_prompt = ?, descrizione = ? WHERE id = ?", 
                         (fixed_testo, fixed_desc, template_id))
    
    conn.commit()
    conn.close()
    
    print("✅ Database completely cleaned of non-ASCII characters")

if __name__ == "__main__":
    final_fix()