"""
Sample NPC data for testing and demonstration
STEP 2: Creates example characters to test the 3-level system prompt system
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Change to project root directory for imports
os.chdir(project_root)

from backend.models.npc import NPC

def create_sample_npcs():
    """
    Create diverse sample NPCs to demonstrate all system prompt variations
    """
    
    sample_characters = [
        # CLASSE: RANGER
        {
            "nome": "Elara Occhio di Falco",
            "mestiere": "Ranger",
            "livello": 11,
            "forza": 14,        # Level 3
            "intelligenza": 12, # Level 3
            "agilita": 17,      # Level 4
            "carisma": 9,       # Level 2
            "aggressivita": 5,  # Level 2
            "onesta": 7,        # Level 3
            "curiosita": 9,     # Level 4
            "coraggio": 8,      # Level 4
            "background": "Custode delle foreste settentrionali, ha dedicato la vita a proteggere l'equilibrio naturale dalle incursioni degli orchi. Parla raramente ma le sue frecce non mancano mai il bersaglio.",
            "fazione": "Guardie Forestali del Nord",
            "location": "Accampamento della Foresta Antica",
            "plot": "Il giocatore può chiedere il suo aiuto per tracciare creature pericolose o attraversare territori selvaggi. Ha informazioni su antiche rovine nascoste nella foresta."
        },
        # CLASSE: BARDO
        {
            "nome": "Luciano Cantastorie",
            "mestiere": "Bardo",
            "livello": 9,
            "forza": 7,         # Level 2
            "intelligenza": 15, # Level 3
            "agilita": 13,      # Level 3
            "carisma": 19,      # Level 4
            "aggressivita": 3,  # Level 2
            "onesta": 6,        # Level 3
            "curiosita": 10,    # Level 4
            "coraggio": 5,      # Level 2
            "background": "Viaggiatore instancabile che raccoglie storie e leggende da ogni angolo del regno. La sua musica può rallegrare gli animi o rivelare segreti dimenticati.",
            "fazione": "Collegio dei Bardi Erranti",
            "location": "Locanda del Canto Dorato",
            "plot": "Possiede informazioni su quasi ogni personaggio importante del regno. In cambio di storie interessanti, può fornire indizi cruciali o lettere di presentazione."
        },
        # CLASSE: ARTIGIANO
        {
            "nome": "Mastro Taddeo Forgiafine",
            "mestiere": "Artigiano",
            "livello": 7,
            "forza": 11,        # Level 3
            "intelligenza": 14, # Level 3
            "agilita": 9,       # Level 2
            "carisma": 12,      # Level 3
            "aggressivita": 2,  # Level 1
            "onesta": 9,        # Level 4
            "curiosita": 7,     # Level 3
            "coraggio": 4,      # Level 2
            "background": "Rinomato fabbro che ha forgiato armi per re e cavalieri. Custodisce gelosamente i segreti della sua arte e lavora solo per chi dimostra di meritare le sue creazioni.",
            "fazione": "Gilda degli Artigiani Maestri",
            "location": "Fucina del Drago d'Argento",
            "plot": "Può forgiare o riparare equipaggiamenti speciali se il giocatore porta i materiali giusti. Conosce le debolezze di molte armature nemiche."
        },
        # CLASSE: CONTADINO
        {
            "nome": "Pietro il Seminatore",
            "mestiere": "Contadino",
            "livello": 3,
            "forza": 13,        # Level 3
            "intelligenza": 8,  # Level 2
            "agilita": 10,      # Level 2
            "carisma": 11,      # Level 3
            "aggressivita": 1,  # Level 1
            "onesta": 10,       # Level 4
            "curiosita": 4,     # Level 2
            "coraggio": 6,      # Level 3
            "background": "Umile lavoratore della terra che conosce ogni sentiero e ogni campo della regione. La sua famiglia coltiva queste terre da generazioni.",
            "fazione": "Comunità Agricola di Valleverde",
            "location": "Fattoria del Mulino Vecchio",
            "plot": "Testimone di strani eventi notturni nei campi. Può fornire cibo e riparo in cambio di protezione dai banditi che tormentano il villaggio."
        },
        # CLASSE: SOLDATO
        {
            "nome": "Capitano Roderick Scudoferro",
            "mestiere": "Soldato",
            "livello": 8,
            "forza": 16,        # Level 4
            "intelligenza": 10, # Level 2
            "agilita": 14,      # Level 3
            "carisma": 13,      # Level 3
            "aggressivita": 7,  # Level 3
            "onesta": 8,        # Level 4
            "curiosita": 2,     # Level 1
            "coraggio": 9,      # Level 4
            "background": "Veterano di molte battaglie, comanda la guarnigione locale con disciplina ferrea ma giusta. Le sue cicatrici raccontano storie di guerra e sacrificio.",
            "fazione": "Esercito Reale",
            "location": "Caserma della Fortezza Est",
            "plot": "Cerca volontari per una missione pericolosa oltre i confini. Può addestrare il giocatore in tecniche di combattimento avanzate."
        },
        # CLASSE: PALADINO
        {
            "nome": "Ser Galahad Cuore Puro",
            "mestiere": "Paladino",
            "livello": 14,
            "forza": 17,        # Level 4
            "intelligenza": 13, # Level 3
            "agilita": 11,      # Level 3
            "carisma": 16,      # Level 4
            "aggressivita": 4,  # Level 2
            "onesta": 10,       # Level 4
            "curiosita": 5,     # Level 2
            "coraggio": 10,     # Level 4
            "background": "Campione della giustizia divina, ha consacrato la sua vita alla protezione degli innocenti. La sua spada benedetta brucia contro il male.",
            "fazione": "Ordine del Sole Radiante",
            "location": "Cattedrale della Luce Eterna",
            "plot": "In missione per purificare un'antica cripta infestata. Cerca alleati di cuore puro per affrontare un male antico che si sta risvegliando."
        },
        # CLASSE: DRUIDO
        {
            "nome": "Silvanus Radice Antica",
            "mestiere": "Druido",
            "livello": 13,
            "forza": 9,         # Level 2
            "intelligenza": 17, # Level 4
            "agilita": 12,      # Level 3
            "carisma": 14,      # Level 3
            "aggressivita": 3,  # Level 2
            "onesta": 7,        # Level 3
            "curiosita": 8,     # Level 4
            "coraggio": 7,      # Level 3
            "background": "Guardiano del Cerchio Druidico, interprete della volontà della natura. Può assumere forma animale e comanda gli elementi.",
            "fazione": "Cerchio della Luna Crescente",
            "location": "Bosco Sacro del Grande Quercia",
            "plot": "La corruzione sta avvelenando la foresta. Offre potenti benedizioni naturali a chi lo aiuta a trovare e distruggere la fonte del male."
        },
        # CLASSE: MONACO
        {
            "nome": "Maestro Li Pugno del Vento",
            "mestiere": "Monaco",
            "livello": 10,
            "forza": 12,        # Level 3
            "intelligenza": 16, # Level 4
            "agilita": 18,      # Level 4
            "carisma": 8,       # Level 2
            "aggressivita": 2,  # Level 1
            "onesta": 9,        # Level 4
            "curiosita": 6,     # Level 3
            "coraggio": 8,      # Level 4
            "background": "Monaco errante del Monastero delle Mille Stelle. Ha raggiunto l'illuminazione attraverso decenni di meditazione e arti marziali.",
            "fazione": "Ordine del Pugno Celestiale",
            "location": "Tempio della Serenità",
            "plot": "Cerca un allievo degno per tramandare le tecniche segrete del suo ordine. Offre addestramento spirituale e fisico a chi dimostra disciplina."
        },
        # CLASSE: STREGONE
        {
            "nome": "Morgana Sangue di Drago",
            "mestiere": "Stregone",
            "livello": 12,
            "forza": 6,         # Level 2
            "intelligenza": 18, # Level 4
            "agilita": 15,      # Level 3
            "carisma": 17,      # Level 4
            "aggressivita": 6,  # Level 3
            "onesta": 4,        # Level 2
            "curiosita": 9,     # Level 4
            "coraggio": 7,      # Level 3
            "background": "Nata con il potere del drago nel sangue, la sua magia è selvaggia e potente. Cerca di controllare la bestia che arde dentro di lei.",
            "fazione": "Circolo degli Stregoni Liberi",
            "location": "Torre del Fuoco Eterno",
            "plot": "Ha bisogno di componenti rari per un rituale che stabilizzi i suoi poteri. In cambio può insegnare incantesimi proibiti."
        },
        # CLASSE: NOBILE (Sostituto)
        {
            "nome": "Duchessa Isabella di Altavalle",
            "mestiere": "Nobile",
            "livello": 5,
            "forza": 5,         # Level 1
            "intelligenza": 14, # Level 3
            "agilita": 7,       # Level 2
            "carisma": 20,      # Level 4
            "aggressivita": 4,  # Level 2
            "onesta": 5,        # Level 2
            "curiosita": 7,     # Level 3
            "coraggio": 3,      # Level 2
            "background": "Erede di una delle casate più antiche del regno. Abile nelle intrighi di corte, usa la sua influenza per mantenere l'equilibrio di potere.",
            "fazione": "Casa di Altavalle",
            "location": "Palazzo dei Cigni Bianchi",
            "plot": "Cerca alleati discreti per sventare un complotto contro la corona. Può fornire accesso a luoghi esclusivi e informazioni riservate."
        }
    ]
    
    print("Creating sample NPCs...")
    created_npcs = []
    
    for char_data in sample_characters:
        try:
            # Create NPC
            npc = NPC.create_new(**char_data)
            
            # Save to database (will generate system prompt)
            if npc.save():
                created_npcs.append(npc)
                print(f"Created: {npc.nome}")
                
                # Show generated system prompt preview using safe property access
                prompt_preview = npc.system_prompt[:200] + "..." if len(npc.system_prompt) > 200 else npc.system_prompt
                print(f"   System Prompt Preview: {prompt_preview}")
                print(f"   Power Level: {npc.calculate_power_level()}")
                print()
            else:
                print(f"❌ Failed to create: {char_data['nome']}")
                
        except Exception as e:
            print(f"Error creating {char_data['nome']}: {e}")
    
    print(f"Successfully created {len(created_npcs)} sample NPCs")
    return created_npcs

def demonstrate_system_prompts():
    """
    Load sample NPCs and show their complete system prompts
    """
    print("\n📋 SYSTEM PROMPT DEMONSTRATIONS")
    print("=" * 50)
    
    sample_names = ["Elara Occhio di Falco", "Luciano Cantastorie", "Ser Galahad Cuore Puro"]
    
    for name in sample_names:
        npc = NPC.load_by_name(name)
        if npc:
            print(f"\n🎭 {npc.nome} ({npc.model.mestiere})")
            print("-" * 40)
            print("STATS:")
            print(f"  Forza: {npc.model.forza}/20, Intelligenza: {npc.model.intelligenza}/20")
            print(f"  Agilità: {npc.model.agilita}/20, Carisma: {npc.model.carisma}/20")
            print(f"  Aggressività: {npc.model.aggressivita}/10, Onestà: {npc.model.onesta}/10")
            print(f"  Curiosità: {npc.model.curiosita}/10, Coraggio: {npc.model.coraggio}/10")
            print(f"\nGENERATED SYSTEM PROMPT:")
            print(f"{npc.system_prompt}")
            print("\n" + "=" * 50)

def cleanup_sample_data():
    """
    Remove all sample NPCs (for testing)
    """
    print("🧹 Cleaning up sample data...")
    
    sample_names = ["Elara Occhio di Falco", "Luciano Cantastorie", "Mastro Taddeo Forgiafine",
                   "Pietro il Seminatore", "Capitano Roderick Scudoferro", "Ser Galahad Cuore Puro",
                   "Silvanus Radice Antica", "Maestro Li Pugno del Vento", "Morgana Sangue di Drago",
                   "Duchessa Isabella di Altavalle"]
    
    deleted_count = 0
    for name in sample_names:
        npc = NPC.load_by_name(name)
        if npc and npc.delete():
            deleted_count += 1
            print(f"🗑️ Deleted: {name}")
    
    print(f"✅ Cleanup completed. Deleted {deleted_count} NPCs.")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cleanup":
        cleanup_sample_data()
    elif len(sys.argv) > 1 and sys.argv[1] == "demo":
        demonstrate_system_prompts()
    else:
        create_sample_npcs()
        demonstrate_system_prompts()

# STEP 2 SAMPLE DATA NOTES:
#
# Usage commands:
# > python database/sample_data.py          # Create sample NPCs
# > python database/sample_data.py demo     # Show system prompts  
# > python database/sample_data.py cleanup  # Remove sample data
#
# Sample Characters Created:
# 1. Gareth il Coraggioso - High Forza/Aggressività, Low Intelligenza/Curiosità
# 2. Lyralei la Saggia - High Intelligenza/Curiosità, Low Forza/Aggressività  
# 3. Silvia Ombralesta - High Agilità, Low Onestà, Balanced other stats
# 4. Frate Benedetto - High Carisma/Onestà/Coraggio, Low Aggressività
# 5. Marcus il Mercante - High Carisma/Intelligenza, Low Coraggio
#
# Each character demonstrates different combinations of the 3-level system:
# - Different stat levels trigger different text templates
# - System prompts are unique combinations of text fragments
# - Power levels vary based on stat distribution
#
# This validates the 3-level template system works correctly!
# Next STEP 3: Extract Ollama client from NEWS.py for chat functionality