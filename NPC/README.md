# NPC - RPG Character Manager with Ollama Integration

## Panoramica
Sistema per creare, gestire e conversare con personaggi NPCs (Non-Player Characters) per giochi di ruolo. 
Utilizza Ollama per generare risposte personalizzate basate sui parametri RPG del personaggio.

## Architettura del Progetto

```
NPC/
├── backend/                 # Backend Python (FastAPI)
│   ├── api/                # Endpoints REST API
│   ├── models/             # Modelli database e business logic
│   ├── utils/              # Utility e helper functions
│   └── main.py             # Entry point dell'applicazione
├── frontend/               # Frontend Web
│   ├── static/            # File statici (CSS, JS, immagini)
│   ├── templates/         # Template HTML (Jinja2)
│   └── index.html         # Pagina principale
├── database/              # Database SQLite
│   └── npcs.db           # Database dei personaggi
├── docs/                 # Documentazione
└── tests/                # Test automatici
```

## Funzionalità Principali

1. **Gestione Personaggi**: Creazione e modifica NPCs con parametri RPG
2. **Database Personaggi**: Archiviazione e ricerca personaggi
3. **Integrazione Ollama**: Chat AI personalizzata per ogni NPC
4. **Web Interface**: Interfaccia web responsive per tutte le operazioni

## Parametri RPG Supportati

### Stats Principali (1-20)
- **Forza**: Potenza fisica del personaggio
- **Intelligenza**: Capacità mentali e conoscenza
- **Agilità**: Destrezza e velocità
- **Carisma**: Capacità sociali e leadership

### Personalità (1-10)
- **Aggressività**: Tendenza al conflitto
- **Onestà**: Propensione alla sincerità
- **Curiosità**: Interesse verso il nuovo
- **Coraggio**: Resistenza alla paura

### Informazioni Aggiuntive
- **Mestiere/Classe**: Guerriero, Mago, Mercante, etc.
- **Livello**: Esperienza del personaggio (1-100)
- **Background**: Storia personale
- **Fazione**: Appartenenza a gruppi
- **Location**: Posizione geografica

## STEP COMPLETATI

### ✅ STEP 1: Struttura Progetto
- [x] Creazione cartelle principali
- [x] File requirements.txt con dipendenze
- [x] README.md con documentazione base
- [x] Struttura organizzata per step successivi

## PROSSIMI STEPS

### 📋 STEP 2: Database Schema (PROSSIMO)
**Obiettivo**: Creare schema SQLite con tabelle NPCs
**File da creare**:
- `backend/models/database.py` - Schema database
- `backend/models/npc.py` - Modello NPC con validazioni
- `database/init_db.py` - Inizializzazione database

**Note per lo sviluppatore**:
- Usare SQLAlchemy per ORM
- Implementare validazioni sui range stats (1-20, 1-10)
- Prevedere indici per ricerche veloci
- System prompt sarà generato automaticamente dai parametri

### 📋 STEP 3: Ollama Integration
**Obiettivo**: Adattare codice Ollama da NEWS.py
**Endpoint scoperto**: `http://localhost:11434/api/generate`
**Template system prompt**: 
```
"Sei un {mestiere} di nome {nome} con forza {forza}/20, intelligenza {intelligenza}/20, aggressività {aggressivita}/10. {background_story}. Rispondi sempre in character, in italiano."
```

## Installazione e Avvio

```bash
# Installa dipendenze
pip install -r requirements.txt

# Avvia server (STEP 5+)
cd backend
python main.py

# Accedi all'interfaccia
# http://localhost:8000
```

## Note Tecniche

- **Database**: SQLite per semplicità e portabilità
- **API**: REST con FastAPI per performance
- **Frontend**: HTML/JS vanilla per leggerezza  
- **AI**: Integrazione Ollama locale (porta 11434)
- **Compatibilità**: Python 3.9+ (compatibile con Tool Notiziari)