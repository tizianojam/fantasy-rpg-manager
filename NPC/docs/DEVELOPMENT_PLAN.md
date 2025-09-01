# Piano di Sviluppo NPC RPG Manager

## STEP 1: ✅ COMPLETATO - Struttura Progetto 
**Data completamento**: Oggi  
**Obiettivo**: Creare struttura completa delle cartelle e file base

### Deliverable realizzati:
- [x] Struttura cartelle organizzata (`backend/`, `frontend/`, `database/`, `docs/`, `tests/`)
- [x] File `requirements.txt` con tutte le dipendenze necessarie
- [x] README.md completo con documentazione architetturale
- [x] File `__init__.py` per package Python
- [x] HTML base con struttura a tab (`frontend/index.html`)
- [x] CSS base con tema RPG (`frontend/static/css/main.css`)
- [x] JavaScript base per tab switching (`frontend/static/js/main.js`)

### Note per sviluppatore:
- Tutti i file contengono commenti dettagliati per i prossimi step
- Struttura pronta per sviluppo modulare
- Theme scuro in stile RPG già implementato

---

## STEP 2: 🔄 PROSSIMO - Database Schema SQLite
**Obiettivo**: Implementare schema database con tabelle NPCs e parametri RPG

### File da creare:
- `backend/models/database.py` - Configurazione SQLAlchemy + schema
- `backend/models/npc.py` - Modello NPC con validazioni
- `database/init_db.py` - Script inizializzazione database
- `database/sample_data.py` - Dati di esempio

### Schema tabella `npcs`:
```sql
CREATE TABLE npcs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    mestiere VARCHAR(50) NOT NULL,
    livello INTEGER DEFAULT 1,
    -- Stats principali (1-20)
    forza INTEGER CHECK(forza >= 1 AND forza <= 20),
    intelligenza INTEGER CHECK(intelligenza >= 1 AND intelligenza <= 20),
    agilita INTEGER CHECK(agilita >= 1 AND agilita <= 20), 
    carisma INTEGER CHECK(carisma >= 1 AND carisma <= 20),
    -- Personalità (1-10)
    aggressivita INTEGER CHECK(aggressivita >= 1 AND aggressivita <= 10),
    onesta INTEGER CHECK(onesta >= 1 AND onesta <= 10),
    curiosita INTEGER CHECK(curiosita >= 1 AND curiosita <= 10),
    coraggio INTEGER CHECK(coraggio >= 1 AND coraggio <= 10),
    -- Informazioni aggiuntive
    background TEXT,
    fazione VARCHAR(100),
    location VARCHAR(100),
    system_prompt TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Validazioni da implementare:
- Range stats: 1-20 per forza, intelligenza, agilità, carisma
- Range personalità: 1-10 per aggressività, onestà, curiosità, coraggio
- Nome univoco per NPC
- Mestiere da lista predefinita

### Note tecniche:
- Usare SQLAlchemy ORM per type safety
- Implementare `__str__` e `__repr__` per debug
- Aggiungere indici per ricerche veloci su nome e mestiere
- System prompt generato automaticamente in base ai parametri

---

## STEP 3: Ollama Integration
**Obiettivo**: Estrarre e adattare codice Ollama da NEWS.py

### Codice da estrarre da NEWS.py:
```python
# Metodo riassumi_con_ollama (linea ~XXX)
def riassumi_con_ollama(self, testo, max_words):
    prompt = f"riassumi in italiano in massimo {max_words} parole..."
    url = "http://localhost:11434/api/generate"
    headers = {"Content-Type": "application/json"}
    data = {
        "model": "llama2",  # o modello preferito
        "prompt": prompt,
        "stream": False
    }
    response = requests.post(url, json=data, headers=headers)
```

### File da creare:
- `backend/utils/ollama_client.py` - Client Ollama riutilizzabile
- `backend/utils/prompt_generator.py` - Generatore system prompt da stats NPC

### System Prompt Template:
```
"Sei un {mestiere} di nome {nome}, livello {livello}. 
Le tue statistiche sono: Forza {forza}/20, Intelligenza {intelligenza}/20, Agilità {agilita}/20, Carisma {carisma}/20.
La tua personalità: Aggressività {aggressivita}/10, Onestà {onesta}/10, Curiosità {curiosita}/10, Coraggio {coraggio}/10.

Background: {background}
Fazione: {fazione}
Location: {location}

Rispondi SEMPRE rimanendo in character. Usa il tuo background e le tue stats per determinare le risposte. 
Rispondi in italiano in modo immersivo e coerente con il tuo personaggio."
```

---

## STEP 4: NPC Model e Prompt Generation
**Obiettivo**: Classe NPC con generazione automatica system prompt

### File da completare:
- `backend/models/npc.py` - Classe completa con metodi

### Metodi principali:
- `generate_system_prompt()` - Crea prompt da parametri
- `validate_stats()` - Controlla range valori
- `to_dict()` - Serializzazione per API
- `from_dict()` - Deserializzazione
- `calculate_power_level()` - Calcolo livello potenza totale

---

## STEP 5: FastAPI Backend
**Obiettivo**: Server API con endpoints CRUD

### Endpoints da implementare:
- `GET /api/npcs` - Lista tutti NPCs
- `POST /api/npcs` - Crea nuovo NPC
- `GET /api/npcs/{id}` - Dettagli NPC specifico
- `PUT /api/npcs/{id}` - Aggiorna NPC
- `DELETE /api/npcs/{id}` - Elimina NPC
- `POST /api/npcs/{id}/chat` - Chat con NPC (Ollama)
- `GET /api/health` - Health check

### File da creare:
- `backend/main.py` - Entry point FastAPI
- `backend/api/npcs.py` - Endpoints NPCs
- `backend/api/chat.py` - Endpoints chat

---

## STEP 6: Frontend Forms
**Obiettivo**: Form creazione/modifica NPCs

### Componenti da implementare:
- Form con sliders per stats (1-20)
- Form con sliders per personalità (1-10)
- Dropdown per mestiere predefinito
- Textarea per background
- Preview system prompt in tempo reale

---

## STEP 7: Chat Interface
**Obiettivo**: Interfaccia chat con NPCs

### Funzionalità:
- Selezione NPC attivo
- Input messaggio utente
- Display conversazione
- Indicatore "typing" durante generazione
- Cronologia chat (opzionale)

---

## STEP 8: Styling Avanzato
**Obiettivo**: UI/UX professionale

### Miglioramenti:
- Card design per NPCs
- Animazioni smooth
- Responsive design
- Dark/light theme toggle
- Stats visualization (barre progress)

---

## STEP 9: Testing e Sample Data
**Obiettivo**: NPCs di esempio e test automatici

### Deliverable:
- 5-10 NPCs pre-creati
- Test unitari per tutti i componenti
- Test integrazione Ollama

---

## STEP 10: Documentazione Finale
**Obiettivo**: Guide utente e deploy

### Documenti:
- Guida installazione
- Guida utilizzo
- API documentation
- Troubleshooting