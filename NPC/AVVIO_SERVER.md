# 🚀 Avvio NPC RPG Manager

## ✅ PROBLEMA RISOLTO!

Il problema dell'errore `[Errno 22] Invalid argument` è stato **RISOLTO**. 
La causa era l'auto-reload di uvicorn che causava conflitti con le chiamate Ollama su Windows.

## 🎯 Come Avviare il Server

### Opzione 1: Script Batch (Raccomandato)
Doppio click su:
```
kill_and_start.bat
```

### Opzione 2: Script PowerShell (Più Robusto)
Tasto destro su `kill_and_start.ps1` → "Esegui con PowerShell"
Oppure da PowerShell:
```powershell
.\kill_and_start.ps1
```

### Opzione 3: Manuale
```bash
python launcher.py
```

## 🔧 Configurazione Corrente

- **Porta**: 8000 (http://localhost:8000)
- **Auto-reload**: DISABILITATO (per evitare [Errno 22])
- **Frontend**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs

## ⚡ Test Rapido

Una volta avviato il server, testa la chat:
```bash
curl -X POST "http://localhost:8000/api/chat/17/message" -H "Content-Type: application/json" -d "{\"message\":\"ciao pietro\"}"
```

## 📝 Note per Sviluppo

- Per sviluppo CON auto-reload (se necessario): `uvicorn backend.main:app --reload --host localhost --port 8000`
- IMPORTANTE: L'auto-reload può causare [Errno 22] con Ollama
- Il warmup è temporaneamente disabilitato nel frontend

## 🎉 Status

✅ **API Chat funzionante**
✅ **Errore [Errno 22] risolto** 
✅ **Database popolato con 18 NPCs**
✅ **Sistema completo operativo**