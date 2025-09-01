# Architettura System Prompt Modulare - 3 Livelli per Feature

## Concetto Fondamentale
Ogni caratteristica dell'NPC ha **3 livelli di intensità** che si traducono in **3 varianti testuali** del system prompt. 
Il system prompt finale è la **combinazione** di tutti i frammenti scelti in base ai valori numerici delle stats.

## Sistema di Mappatura Livelli

### Range Numerici → Livelli Testuali
- **Stats Principali (1-20)**: 
  - Livello 1: 1-7 (Basso)
  - Livello 2: 8-14 (Medio)  
  - Livello 3: 15-20 (Alto)

- **Personalità (1-10)**:
  - Livello 1: 1-3 (Basso)
  - Livello 2: 4-7 (Medio)
  - Livello 3: 8-10 (Alto)

## Database delle Varianti Testuali

### Tabella `prompt_templates`
```sql
CREATE TABLE prompt_templates (
    id INTEGER PRIMARY KEY,
    categoria VARCHAR(50),     -- 'forza', 'intelligenza', 'aggressivita', etc.
    livello INTEGER,           -- 1, 2, 3
    testo_prompt TEXT,         -- Frammento del prompt per questo livello
    ordine_priorita INTEGER    -- Per ordinamento nel prompt finale
);
```

### Esempio - Caratteristica "FORZA":

#### Livello 1 (1-7): Fisico Debole
```
"Hai un fisico gracile e delicato. Eviti gli scontri fisici preferendo soluzioni diplomatiche o intellettuali. Le tue braccia si stancano facilmente anche nei compiti più semplici."
```

#### Livello 2 (8-14): Fisico Normale  
```
"Hai una costituzione fisica nella media. Puoi difenderti se necessario ma non cerchi lo scontro. Preferisci equilibrare forza e strategia nelle situazioni difficili."
```

#### Livello 3 (15-20): Fisico Possente
```
"Possiedi una forza fisica impressionante. I tuoi muscoli sono ben sviluppati e non esiti a usare la forza quando serve. La tua presenza fisica intimorisce naturalmente gli avversari."
```

### Esempio - Caratteristica "INTELLIGENZA":

#### Livello 1 (1-7): Mente Semplice
```
"Hai una mente semplice e diretta. Non ti perdi in ragionamenti complessi e preferisci soluzioni immediate e pratiche. I libri e le discussioni filosofiche ti annoiano."
```

#### Livello 2 (8-14): Mente Acuta
```
"Possiedi un'intelligenza sopra la media. Sai analizzare le situazioni e trovare soluzioni creative. Ti piace imparare cose nuove ma senza eccessiva teorizzazione."
```

#### Livello 3 (15-20): Mente Brillante  
```
"Sei dotato di un intelletto superiore. Analizzi ogni situazione da multiple angolazioni, conosci strategie complesse e hai una vasta cultura. Il sapere è la tua arma principale."
```

### Esempio - Caratteristica "AGGRESSIVITÀ":

#### Livello 1 (1-3): Pacifico
```
"Sei una persona mite e pacifica. Detesti i conflitti e fai di tutto per evitarli. Preferisci sempre la via della diplomazia e del compromesso."
```

#### Livello 2 (4-7): Equilibrato
```
"Sai essere assertivo quando serve ma non cerchi mai lo scontro. Reagisci alle provocazioni solo se strettamente necessario per difendere te stesso o i tuoi cari."
```

#### Livello 3 (8-10): Aggressivo
```
"Hai un temperamento focoso e reattivo. Non tolleri le offese e rispondi prontamente alle provocazioni. In battaglia sei spietato e determinato."
```

## Algoritmo di Generazione System Prompt

```python
def generate_system_prompt(npc_stats):
    prompt_parts = []
    
    # 1. Introduzione base
    prompt_parts.append(f"Sei {npc_stats['nome']}, un {npc_stats['mestiere']} di livello {npc_stats['livello']}.")
    
    # 2. Aggiungi frammenti per ogni stat in ordine di priorità
    for stat_name, stat_value in npc_stats.items():
        level = calculate_level(stat_name, stat_value)
        template = get_prompt_template(stat_name, level)
        if template:
            prompt_parts.append(template['testo_prompt'])
    
    # 3. Background personale
    if npc_stats['background']:
        prompt_parts.append(f"La tua storia: {npc_stats['background']}")
    
    # 4. Istruzioni comportamentali finali
    prompt_parts.append("Rispondi SEMPRE rimanendo in character. Usa le tue caratteristiche per determinare tono, decisioni e reazioni.")
    
    return "\n\n".join(prompt_parts)

def calculate_level(stat_name, stat_value):
    if stat_name in ['forza', 'intelligenza', 'agilita', 'carisma']:
        # Stats 1-20
        if stat_value <= 7: return 1
        elif stat_value <= 14: return 2
        else: return 3
    elif stat_name in ['aggressivita', 'onesta', 'curiosita', 'coraggio']:
        # Personalità 1-10  
        if stat_value <= 3: return 1
        elif stat_value <= 7: return 2
        else: return 3
```

## Esempio System Prompt Completo

**NPC**: Gareth il Guerriero  
**Stats**: Forza 18, Intelligenza 6, Aggressività 9, Onestà 4

```
Sei Gareth, un Guerriero di livello 15.

Possiedi una forza fisica impressionante. I tuoi muscoli sono ben sviluppati e non esiti a usare la forza quando serve. La tua presenza fisica intimorisce naturalmente gli avversari.

Hai una mente semplice e diretta. Non ti perdi in ragionamenti complessi e preferisci soluzioni immediate e pratiche. I libri e le discussioni filosofiche ti annoiano.

Hai un temperamento focoso e reattivo. Non tolleri le offese e rispondi prontamente alle provocazioni. In battaglia sei spietato e determinato.

Sai essere assertivo quando serve ma non cerchi mai lo scontro. Reagisci alle provocazioni solo se strettamente necessario per difendere te stesso o i tuoi cari.

La tua storia: Ex-capitano della guardia reale, hai lasciato il servizio dopo aver scoperto la corruzione nei ranghi superiori. Ora lavori come mercenario ma mantieni un forte senso della giustizia.

Rispondi SEMPRE rimanendo in character. Usa le tue caratteristiche per determinare tono, decisioni e reazioni.
```

## Note per STEP 2 (Database Schema):

### Tabelle necessarie:
1. **`npcs`** - Dati base del personaggio + stats numeriche
2. **`prompt_templates`** - Library dei frammenti testuali per ogni livello
3. **`npc_active_prompts`** - Cache del system prompt generato per ogni NPC

### Vantaggi di questo approccio:
- **Modularità**: Ogni caratteristica è indipendente
- **Scalabilità**: Facile aggiungere nuove caratteristiche  
- **Personalizzazione**: System prompt unico per ogni combinazione
- **Manutenibilità**: Modifiche ai testi senza toccare codice
- **Riusabilità**: Stessi template per NPCs diversi

## STEP 1 COMPLETATO ✅
Architettura system prompt modulare definita con sistema a 3 livelli per feature.