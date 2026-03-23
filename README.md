# Simulazione Crisi Reputazionale AssicuraX

Simulazione multi-agente per l'analisi del rischio reputazionale nel settore assicurativo, basata su [MiroFish](https://github.com/666ghj/MiroFish).

## Cosa Simula Questo Progetto

Un tech blogger scopre e pubblica prove che la compagnia assicurativa **AssicuraX** applica prezzi RC Auto differenziati in base a:
- **Dispositivo dell'utente** (iOS costa fino al 20% in più di Android)
- **Numero di preventivi richiesti** (più preventivi = prezzo più alto)

La simulazione modella come **11 agenti diversi** (clienti, giornalisti, competitor, regolatore, avvocati, influencer) reagiscono e interagiscono nei 30 giorni successivi, in **4 scenari** con diverse strategie di risposta aziendale.

## I 4 Scenari

| Scenario | Strategia | Descrizione |
|----------|-----------|-------------|
| **A** | Silenzio | Nessuna comunicazione ufficiale |
| **B** | Scuse + Rimborso | Scuse pubbliche entro 24h + rimborso automatico |
| **C** | Spiegazione Tecnica | "È personalizzazione, non discriminazione" |
| **D** | Pressione Legale | Diffide e minacce legali contro chi diffonde la notizia |

## Struttura del Progetto

```
fup/
├── README.md                  ← Questo file
├── initial_prompt.md          ← Prompt iniziale completo del progetto
├── docker-compose.yml         ← Configurazione Docker per MiroFish
├── .env.example               ← Template variabili d'ambiente (da copiare in .env)
├── .gitignore                 ← File esclusi dal versionamento
├── scenarios/
│   ├── seed_document_base.md  ← Documento seed in italiano (il "mondo" della simulazione)
│   ├── scenario_a/config.json ← Configurazione Scenario A (silenzio)
│   ├── scenario_b/config.json ← Configurazione Scenario B (scuse + rimborso)
│   ├── scenario_c/config.json ← Configurazione Scenario C (spiegazione tecnica)
│   └── scenario_d/config.json ← Configurazione Scenario D (pressione legale)
├── scripts/
│   ├── run_simulation.sh      ← Script per avviare le simulazioni
│   └── generate_comparison.py ← Generatore del report comparativo HTML
└── output/
    └── confronto_scenari.html ← Report comparativo (template, da aggiornare dopo le simulazioni)
```

## Guida all'Installazione

### Prerequisiti

| Strumento | Dove Trovarlo | A Cosa Serve |
|-----------|---------------|--------------|
| Docker | [docker.com](https://www.docker.com/) | Eseguire MiroFish senza installare nulla |
| Chiave API LLM | Vedi sotto | Il "cervello" degli agenti simulati |
| Chiave Zep Cloud | [getzep.com](https://www.getzep.com/) | Memoria degli agenti (piano gratuito sufficiente) |

### Scelta del Modello LLM

| Modello | Costo per Scenario | Note |
|---------|-------------------|------|
| `qwen-plus` (Alibaba) | ~$2-4 | **Raccomandato** – miglior rapporto qualità/prezzo |
| `claude-haiku-4-5-20251001` (Anthropic) | ~$1-2 | Veloce ed economico |
| `gpt-4o-mini` (OpenAI) | ~$2-5 | Alternativa se hai già un account OpenAI |

**Costo totale stimato per 4 scenari**: $8-16 con qwen-plus

### Passo 1 – Configurare le Variabili d'Ambiente

```bash
# Copia il template
cp .env.example .env

# Modifica il file con le tue chiavi API
nano .env   # oppure qualsiasi editor di testo
```

Compila questi campi nel file `.env`:
- `LLM_API_KEY`: la tua chiave API del modello scelto
- `LLM_BASE_URL`: l'endpoint dell'API (precompilato per qwen-plus)
- `LLM_MODEL_NAME`: il nome del modello (precompilato per qwen-plus)
- `ZEP_API_KEY`: la tua chiave Zep Cloud

### Passo 2 – Avviare MiroFish

```bash
# Avvia il container Docker
docker compose up -d

# Verifica che sia in esecuzione
docker compose ps

# Verifica i log (opzionale)
docker compose logs -f
```

Attendi circa 30-60 secondi, poi verifica che i servizi rispondano:
- **Frontend**: apri [http://localhost:3000](http://localhost:3000) nel browser
- **Backend**: apri [http://localhost:5001](http://localhost:5001) nel browser

### Passo 3 – Eseguire le Simulazioni

#### Opzione A: Script Automatico (consigliato)

```bash
# Esegui tutti e 4 gli scenari in sequenza
./scripts/run_simulation.sh

# Oppure esegui un singolo scenario
./scripts/run_simulation.sh scenario_b
```

#### Opzione B: Tramite Interfaccia Web (manuale)

1. Apri [http://localhost:3000](http://localhost:3000)
2. Carica il file `scenarios/scenario_X/seed_combined.md` (dove X = a, b, c, d)
3. Nella descrizione dell'obiettivo di simulazione, inserisci gli obiettivi di predizione dal file `config.json` dello scenario
4. Imposta il numero massimo di round a **40**
5. Avvia la simulazione
6. Ripeti per ogni scenario

### Passo 4 – Generare il Report Comparativo

```bash
# Genera il report HTML confrontando i 4 scenari
python3 scripts/generate_comparison.py
```

Il report viene salvato in `output/confronto_scenari.html`. Aprilo nel browser per visualizzarlo.

## Come Leggere i Risultati

Per ogni scenario, il report mostra:

| Metrica | Cosa Significa |
|---------|---------------|
| **Churn clienti (30gg)** | Percentuale stimata di clienti che lasceranno AssicuraX entro 30 giorni |
| **Indagine IVASS** | Probabilità che il regolatore avvii un procedimento formale |
| **Comportamento competitor** | Quanto aggressivamente i concorrenti sfruttano la crisi |
| **Traiettoria reputazione** | Come evolve il danno nel tempo: in miglioramento, stabile, o in peggioramento |

## Scelte Tecniche e Perché

| Scelta | Motivazione |
|--------|-------------|
| **MiroFish come motore** | Framework open source per simulazioni multi-agente con memoria, report automatici e interfaccia web |
| **Docker** | Elimina problemi di compatibilità: funziona uguale su qualsiasi computer |
| **40 round max** | Raccomandato dalla documentazione MiroFish per bilanciare qualità e costi |
| **qwen-plus come modello** | Miglior rapporto qualità/prezzo per simulazioni in italiano |
| **Zep Cloud per la memoria** | Permette agli agenti di "ricordare" le interazioni precedenti, rendendo la simulazione realistica |
| **Documento seed unico + appendici** | Un solo documento base per coerenza, con l'appendice che cambia per ogni scenario |

## Fermare l'Ambiente

```bash
# Ferma MiroFish
docker compose down

# Ferma e rimuovi anche i volumi (cancella i dati)
docker compose down -v
```

## Evoluzione Futura: Eliminare le Dipendenze Cloud

Attualmente il progetto dipende da **Zep Cloud** (memoria agenti) e da un **provider LLM esterno**. Entrambe le dipendenze possono essere eliminate in futuro:

| Dipendenza | Alternativa Self-Hosted | Note |
|------------|------------------------|------|
| **Zep Cloud** | [MiroFish-Offline](https://github.com/nikmcfly/MiroFish-Offline) (Neo4j + Ollama) | Fork di MiroFish completamente offline, già testato |
| **Zep Cloud** | [Mem0 Graph Memory](https://docs.mem0.ai/) | Drop-in replacement con documentazione ufficiale MiroFish |
| **LLM esterno** | Ollama / vLLM / endpoint aziendale | MiroFish supporta qualsiasi endpoint compatibile OpenAI |

**MiroFish-Offline** è la soluzione più completa: sostituisce Zep con Neo4j Community Edition e il provider LLM con Ollama, permettendo di eseguire l'intera simulazione senza connessione a servizi esterni.

## Note Importanti

- **Licenza**: MiroFish usa licenza AGPL-3.0. Questo progetto è **solo per uso interno**. Non esporre come prodotto commerciale.
- **Costi**: Ogni simulazione consuma crediti API. Monitorare l'utilizzo sulla dashboard del provider LLM scelto.
- **Risultati**: I dati generati sono stime basate su modelli AI. Non sono previsioni definitive ma strumenti di supporto decisionale.
- **Lingua**: Tutto il contenuto (seed, report, interfaccia agenti) è in italiano.
