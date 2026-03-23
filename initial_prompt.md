# Prompt Iniziale del Progetto – Simulazione Multi-Agente per Rischio Reputazionale Assicurativo

## Panoramica del Progetto

Stiamo costruendo un sistema di simulazione basato su [MiroFish](https://github.com/666ghj/MiroFish) per modellare l'evoluzione delle crisi reputazionali nel settore assicurativo. Il caso pilota simula la scoperta pubblica che una compagnia assicurativa applica prezzi RC Auto differenziati in base al dispositivo dell'utente o al numero di preventivi precedentemente richiesti.

## Obiettivo

Distribuire e configurare MiroFish localmente, quindi costruire uno scenario di simulazione specifico per il dominio che modella come i seguenti agenti si comportano e interagiscono nel tempo dopo la diffusione della notizia:

* **Clienti** (giovani tech-savvy, profili familiari, anziani meno digitalizzati)
* **Giornalisti** (stampa generalista, stampa finanziaria, blog tecnologici)
* **Portavoce aziendale**
* **Competitor** (2-3 compagnie assicurative)
* **Regolatore IVASS**
* **Avvocato associazione consumatori** (Codacons, Altroconsumo)
* **Influencer/blogger assicurativo**

## Cosa Implementare

### 1. Setup dell'Infrastruttura

* Clonare il repository MiroFish e configurare l'ambiente Docker
* Configurare le variabili d'ambiente per l'API LLM (compatibile OpenAI) e Zep Cloud
* Verificare che frontend (porta 3000) e backend (porta 5001) si avviino correttamente

### 2. Documento Seed

Creare un documento seed realistico e dettagliato in italiano che descrive:

* **Il fatto scatenante**: un tech blogger pubblica un'analisi comparativa con screenshot che mostrano che AssicuraX quota premi RC Auto più alti agli utenti che hanno fatto più di 2 preventivi in 30 giorni, e prezzi diversi su iOS vs Android
* **Il contesto del mercato assicurativo italiano**: IVASS come regolatore, principali associazioni consumatori, piattaforme di comparazione chiave (Facile.it, Segugio.it)
* **I principali canali di distribuzione**: Twitter/X, Reddit r/italy, giornali online, aggregatori di comparazione
* **I profili degli agenti** elencati sopra, con personalità realistiche, motivazioni e tendenze comportamentali

### 3. Scenari di Simulazione

Configurare e eseguire quattro varianti di simulazione distinte, ciascuna differente solo nella strategia di risposta dell'azienda:

| Scenario | Risposta dell'Azienda |
|----------|----------------------|
| A | Nessuna comunicazione ufficiale (silenzio) |
| B | Scuse pubbliche + rimborso immediato della differenza di prezzo entro 24h |
| C | Spiegazione tecnica ("è personalizzazione, non discriminazione") |
| D | Pressione legale contro chi diffonde la notizia |

Ogni simulazione dovrebbe eseguire un massimo di 40 round come raccomandato dalla documentazione MiroFish.

### 4. Output e Confronto

Per ogni scenario, estrarre e strutturare quanto segue dal report generato:

* Stima del churn dei clienti in 30 giorni
* Se la crisi si intensifica verso un'indagine IVASS
* Comportamento dei competitor
* Traiettoria del danno reputazionale complessivo (in miglioramento / stabile / in peggioramento)

Costruire una vista comparativa semplice (anche una pagina HTML statica o tabella markdown) che metta i quattro scenari affiancati in modo che stakeholder non tecnici possano leggerla.

## Vincoli e Note

* Il progetto usa licenza AGPL-3.0: usare solo internamente, non esporre come prodotto commerciale
* Mantenere bassi i costi di simulazione: iniziare con run sotto 40 round, usare un LLM cost-efficient (es. qwen-plus o claude-haiku)
* Tutto il contenuto seed e i report di output dovrebbero essere in italiano
* Documentare ogni scelta di configurazione in modo che un delivery manager senza background tecnico possa capire cosa è stato fatto e perché

## Definizione di Done

* MiroFish funziona localmente via Docker
* Tutti e quattro gli scenari vengono eseguiti senza errori
* Un report comparativo è disponibile e leggibile da stakeholder non tecnici
* Le istruzioni di setup e esecuzione sono documentate in un README in italiano
