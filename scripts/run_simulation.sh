#!/usr/bin/env bash
###############################################################################
# Script di Esecuzione Simulazioni – MiroFish Insurance Crisis
#
# COSA FA:
#   Esegue le 4 simulazioni (scenari A-D) in sequenza, caricando il documento
#   seed e la configurazione di ogni scenario nell'istanza MiroFish locale.
#
# PREREQUISITI:
#   1. MiroFish deve essere in esecuzione (docker compose up -d)
#   2. Il file .env deve essere configurato con chiavi API valide
#   3. Le porte 3000 e 5001 devono essere raggiungibili
#
# USO:
#   ./scripts/run_simulation.sh              # Esegue tutti e 4 gli scenari
#   ./scripts/run_simulation.sh scenario_a   # Esegue solo lo scenario A
#
# NOTA SUI COSTI:
#   Ogni scenario con 40 round usa circa 200-400 chiamate API.
#   Con qwen-plus: ~$2-4 per scenario, ~$8-16 totale.
#   Con claude-haiku: ~$1-2 per scenario, ~$4-8 totale.
###############################################################################

set -euo pipefail

# Configurazione
BACKEND_URL="${MIROFISH_URL:-http://localhost:5001}"
SCENARIOS_DIR="$(cd "$(dirname "$0")/../scenarios" && pwd)"
OUTPUT_DIR="$(cd "$(dirname "$0")/../output" && pwd)"
SEED_DOC="$SCENARIOS_DIR/seed_document_base.md"

# Colori per output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info()  { echo -e "${BLUE}[INFO]${NC} $1"; }
log_ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERRORE]${NC} $1"; }

# --- Verifica che MiroFish sia in esecuzione ---
check_mirofish() {
    log_info "Verifica connessione a MiroFish ($BACKEND_URL)..."
    if curl -sf "$BACKEND_URL/" > /dev/null 2>&1; then
        log_ok "MiroFish backend raggiungibile"
    else
        log_error "MiroFish backend non raggiungibile su $BACKEND_URL"
        log_error "Assicurati di aver eseguito: docker compose up -d"
        exit 1
    fi
}

# --- Prepara il seed document combinato per uno scenario ---
prepare_seed() {
    local scenario_id="$1"
    local config_file="$SCENARIOS_DIR/$scenario_id/config.json"
    local combined_seed="$SCENARIOS_DIR/$scenario_id/seed_combined.md"

    if [ ! -f "$config_file" ]; then
        log_error "File di configurazione non trovato: $config_file"
        return 1
    fi

    # Combina il seed base con l'appendice dello scenario
    local appendix
    appendix=$(python3 -c "
import json, sys
with open('$config_file') as f:
    config = json.load(f)
print(config.get('seed_appendix', ''))
")

    cat "$SEED_DOC" > "$combined_seed"
    echo -e "\n\n---\n\n## Configurazione Scenario Specifico\n\n$appendix" >> "$combined_seed"

    log_ok "Seed combinato preparato: $combined_seed"
    echo "$combined_seed"
}

# --- Carica il seed document su MiroFish ---
upload_seed() {
    local scenario_id="$1"
    local seed_file="$2"

    log_info "Caricamento seed document per $scenario_id..."

    # Upload del file seed tramite l'API di MiroFish
    local response
    response=$(curl -sf -X POST "$BACKEND_URL/api/upload" \
        -F "file=@$seed_file" \
        -H "Accept: application/json" 2>&1) || {
        log_warn "Upload API non disponibile, tentativo con metodo alternativo..."
        # Copia direttamente nella cartella uploads come fallback
        cp "$seed_file" "$SCENARIOS_DIR/../backend/uploads/${scenario_id}_seed.md" 2>/dev/null || true
        return 0
    }

    log_ok "Seed caricato: $response"
}

# --- Avvia una simulazione ---
run_scenario() {
    local scenario_id="$1"
    local config_file="$SCENARIOS_DIR/$scenario_id/config.json"

    log_info "═══════════════════════════════════════════════════"
    log_info "Avvio simulazione: $scenario_id"
    log_info "═══════════════════════════════════════════════════"

    # Leggi parametri dal config
    local scenario_name max_rounds
    scenario_name=$(python3 -c "
import json
with open('$config_file') as f:
    print(json.load(f)['scenario_name'])
")
    max_rounds=$(python3 -c "
import json
with open('$config_file') as f:
    print(json.load(f)['max_rounds'])
")

    log_info "Nome: $scenario_name"
    log_info "Round massimi: $max_rounds"

    # Prepara e carica il seed
    local seed_file
    seed_file=$(prepare_seed "$scenario_id")
    upload_seed "$scenario_id" "$seed_file"

    # Leggi gli obiettivi di predizione
    local objectives
    objectives=$(python3 -c "
import json
with open('$config_file') as f:
    config = json.load(f)
for obj in config['prediction_objectives']:
    print(f'- {obj}')
")

    log_info "Obiettivi di predizione:"
    echo "$objectives"

    # Avvia la simulazione tramite API
    log_info "Avvio simulazione tramite API..."
    local sim_response
    sim_response=$(curl -sf -X POST "$BACKEND_URL/api/simulation/start" \
        -H "Content-Type: application/json" \
        -d "{
            \"seed_file\": \"${scenario_id}_seed.md\",
            \"max_rounds\": $max_rounds,
            \"scenario_id\": \"$scenario_id\",
            \"language\": \"it\"
        }" 2>&1) || {
        log_warn "API simulazione non raggiungibile."
        log_warn "Per avviare la simulazione manualmente:"
        log_warn "  1. Apri http://localhost:3000"
        log_warn "  2. Carica il file: $seed_file"
        log_warn "  3. Imposta 'round massimi' a $max_rounds"
        log_warn "  4. Nella descrizione dell'obiettivo, inserisci:"
        echo ""
        echo "$objectives"
        echo ""
        log_warn "  5. Avvia la simulazione"
        log_warn "  6. Salva il report in: $OUTPUT_DIR/${scenario_id}_report.md"
        return 0
    }

    log_ok "Simulazione avviata: $sim_response"

    # Attendi il completamento (polling)
    log_info "In attesa del completamento della simulazione..."
    local status="running"
    local attempts=0
    local max_attempts=240  # 240 × 15s = 60 minuti max

    while [ "$status" = "running" ] && [ $attempts -lt $max_attempts ]; do
        sleep 15
        attempts=$((attempts + 1))
        status=$(curl -sf "$BACKEND_URL/api/simulation/status" 2>/dev/null | \
            python3 -c "import json,sys; print(json.load(sys.stdin).get('status','unknown'))" 2>/dev/null || echo "running")

        if [ $((attempts % 4)) -eq 0 ]; then
            log_info "Simulazione in corso... ($(( attempts * 15 / 60 )) minuti trascorsi)"
        fi
    done

    if [ "$status" = "completed" ]; then
        log_ok "Simulazione $scenario_id completata!"
        # Scarica il report
        mkdir -p "$OUTPUT_DIR"
        curl -sf "$BACKEND_URL/api/simulation/report" > "$OUTPUT_DIR/${scenario_id}_report.json" 2>/dev/null || true
        log_ok "Report salvato in: $OUTPUT_DIR/${scenario_id}_report.json"
    else
        log_warn "Simulazione $scenario_id: stato=$status dopo $((attempts * 15 / 60)) minuti"
        log_warn "Verifica manualmente su http://localhost:3000"
    fi
}

# --- Genera il report comparativo ---
generate_comparison() {
    log_info "Generazione report comparativo..."
    if [ -f "$(dirname "$0")/generate_comparison.py" ]; then
        python3 "$(dirname "$0")/generate_comparison.py"
        log_ok "Report comparativo generato in output/confronto_scenari.html"
    else
        log_warn "Script di confronto non trovato. Usa il template in output/confronto_scenari.html"
    fi
}

# --- Main ---
main() {
    echo ""
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║  MiroFish – Simulazione Crisi Reputazionale AssicuraX       ║"
    echo "║  4 Scenari di Risposta Aziendale                            ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo ""

    check_mirofish

    local scenarios_to_run=("scenario_a" "scenario_b" "scenario_c" "scenario_d")

    # Se specificato un singolo scenario come argomento
    if [ $# -gt 0 ]; then
        scenarios_to_run=("$1")
        log_info "Esecuzione singolo scenario: $1"
    fi

    for scenario in "${scenarios_to_run[@]}"; do
        run_scenario "$scenario"
        echo ""
    done

    generate_comparison

    echo ""
    log_ok "═══════════════════════════════════════════════════"
    log_ok "Tutte le simulazioni completate!"
    log_ok "═══════════════════════════════════════════════════"
    echo ""
    log_info "Prossimi passi:"
    log_info "  1. Verifica i report in: $OUTPUT_DIR/"
    log_info "  2. Apri il confronto: $OUTPUT_DIR/confronto_scenari.html"
    log_info "  3. Per interagire con gli agenti, visita: http://localhost:3000"
}

main "$@"
