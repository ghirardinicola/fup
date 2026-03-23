#!/usr/bin/env python3
"""
Orchestratore Simulazioni – MiroFish Insurance Crisis

COSA FA:
    Esegue in sequenza le 4 simulazioni (scenari A-D) interagendo con
    l'API REST di MiroFish. Per ogni scenario:
    1. Carica il documento seed combinato
    2. Genera l'ontologia e costruisce il knowledge graph
    3. Avvia e monitora la simulazione
    4. Scarica il report generato

    Alla fine, genera il report comparativo HTML.

USO:
    python3 scripts/orchestrator.py                  # Tutti gli scenari
    python3 scripts/orchestrator.py scenario_b       # Solo scenario B

PREREQUISITI:
    - MiroFish in esecuzione (docker compose up -d)
    - File .env configurato con chiavi API valide
    - pip install requests (incluso nell'immagine Docker)

NOTA:
    Se l'API di MiroFish non è raggiungibile, lo script stampa le
    istruzioni per l'esecuzione manuale tramite interfaccia web.
"""

import json
import os
import sys
from pathlib import Path

# Aggiungi la directory scripts al path per importare utils
sys.path.insert(0, str(Path(__file__).parent))

from utils import MiroFishClient

PROJECT_DIR = Path(__file__).parent.parent
SCENARIOS_DIR = PROJECT_DIR / "scenarios"
OUTPUT_DIR = PROJECT_DIR / "output"
SEED_DOC = SCENARIOS_DIR / "seed_document_base.md"

SCENARIO_IDS = ["scenario_a", "scenario_b", "scenario_c", "scenario_d"]

# URL del backend MiroFish (configurabile via env)
MIROFISH_URL = os.environ.get("MIROFISH_API_URL", "http://localhost:5001")


def prepare_combined_seed(scenario_id: str) -> Path:
    """
    Combina il documento seed base con l'appendice dello scenario.

    Returns:
        Percorso al file seed combinato
    """
    config_file = SCENARIOS_DIR / scenario_id / "config.json"
    with open(config_file) as f:
        config = json.load(f)

    seed_base = SEED_DOC.read_text(encoding="utf-8")
    appendix = config.get("seed_appendix", "")
    scenario_name = config.get("scenario_name", scenario_id)

    combined = (
        f"{seed_base}\n\n"
        f"---\n\n"
        f"## Configurazione Scenario: {scenario_name}\n\n"
        f"{appendix}\n\n"
        f"---\n\n"
        f"ISTRUZIONE IMPORTANTE: Genera tutte le risposte, i profili degli agenti, "
        f"le interazioni e il report finale in lingua italiana.\n"
    )

    output_path = SCENARIOS_DIR / scenario_id / "seed_combined.md"
    output_path.write_text(combined, encoding="utf-8")
    return output_path


def build_simulation_requirement(scenario_id: str) -> str:
    """Costruisce la descrizione dell'obiettivo di simulazione per MiroFish."""
    config_file = SCENARIOS_DIR / scenario_id / "config.json"
    with open(config_file) as f:
        config = json.load(f)

    objectives = config.get("prediction_objectives", [])
    objectives_text = "\n".join(f"- {obj}" for obj in objectives)

    return (
        f"Simula l'evoluzione della crisi reputazionale di AssicuraX nei 30 giorni "
        f"successivi alla scoperta della discriminazione tariffaria RC Auto. "
        f"Scenario: {config['scenario_name']}. "
        f"Strategia aziendale: {config['description']}. "
        f"Obiettivi specifici di analisi:\n{objectives_text}\n\n"
        f"Genera tutte le risposte e i profili in lingua italiana."
    )


def run_scenario_api(client: MiroFishClient, scenario_id: str) -> bool:
    """
    Esegue un singolo scenario tramite l'API di MiroFish.

    Returns:
        True se la simulazione è completata con successo
    """
    config_file = SCENARIOS_DIR / scenario_id / "config.json"
    with open(config_file) as f:
        config = json.load(f)

    scenario_name = config["scenario_name"]
    max_rounds = config.get("max_rounds", 40)

    print(f"\n{'='*60}")
    print(f"  SCENARIO: {scenario_name}")
    print(f"  Round massimi: {max_rounds}")
    print(f"{'='*60}\n")

    # 1. Prepara il seed combinato
    print("[1/6] Preparazione documento seed...")
    seed_file = prepare_combined_seed(scenario_id)
    print(f"  Seed combinato: {seed_file}")

    # 2. Carica il seed su MiroFish
    print("[2/6] Caricamento seed su MiroFish...")
    try:
        upload_result = client.upload_seed(seed_file)
        print(f"  Upload completato: {upload_result}")
    except Exception as e:
        print(f"  ATTENZIONE: Upload API non disponibile ({e})")
        print(f"  Carica manualmente il file: {seed_file}")
        return False

    # 3. Genera ontologia
    print("[3/6] Generazione ontologia e knowledge graph...")
    try:
        requirement = build_simulation_requirement(scenario_id)
        ontology = client.generate_ontology(requirement)
        print(f"  Ontologia generata: {len(ontology)} entità trovate" if isinstance(ontology, list) else f"  Ontologia: OK")

        graph = client.build_graph()
        print(f"  Knowledge graph costruito: {graph}")
    except Exception as e:
        print(f"  ATTENZIONE: Generazione ontologia fallita ({e})")
        return False

    # 4. Prepara e avvia la simulazione
    print("[4/6] Avvio simulazione...")
    try:
        client.create_simulation(scenario_id, language="it")
        client.prepare_simulation(config)
        client.start_simulation(max_rounds=max_rounds)
        print("  Simulazione avviata!")
    except Exception as e:
        print(f"  ATTENZIONE: Avvio simulazione fallito ({e})")
        return False

    # 5. Attendi completamento
    print("[5/6] In attesa del completamento...")
    status = client.wait_for_completion(poll_interval=15, max_wait=3600)
    print(f"  Stato finale: {status}")

    if status != "completed":
        print(f"  ATTENZIONE: Simulazione terminata con stato '{status}'")
        return False

    # 6. Scarica il report
    print("[6/6] Download report...")
    try:
        client.generate_report()
        report = client.get_report()

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        report_file = OUTPUT_DIR / f"{scenario_id}_report.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"  Report salvato: {report_file}")
    except Exception as e:
        print(f"  ATTENZIONE: Download report fallito ({e})")
        return False

    return True


def print_manual_instructions(scenario_id: str):
    """Stampa le istruzioni per l'esecuzione manuale se l'API non è disponibile."""
    config_file = SCENARIOS_DIR / scenario_id / "config.json"
    with open(config_file) as f:
        config = json.load(f)

    seed_file = prepare_combined_seed(scenario_id)
    objectives = config.get("prediction_objectives", [])

    print(f"\n  --- Istruzioni per Esecuzione Manuale ---")
    print(f"  1. Apri http://localhost:3000")
    print(f"  2. Carica il file: {seed_file}")
    print(f"  3. Come obiettivo di simulazione, inserisci:")
    print(f"     \"{build_simulation_requirement(scenario_id)[:200]}...\"")
    print(f"  4. Imposta round massimi: {config.get('max_rounds', 40)}")
    print(f"  5. Avvia la simulazione")
    print(f"  6. Salva il report in: {OUTPUT_DIR}/{scenario_id}_report.json")


def main():
    print()
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║  MiroFish – Orchestratore Simulazione Crisi AssicuraX       ║")
    print("║  4 Scenari di Risposta Aziendale                            ║")
    print("╚═══════════════════════════════════════════════════════════════╝")
    print()

    # Determina quali scenari eseguire
    scenarios = SCENARIO_IDS
    if len(sys.argv) > 1:
        scenarios = [sys.argv[1]]
        print(f"Esecuzione singolo scenario: {scenarios[0]}")

    # Verifica connessione a MiroFish
    client = MiroFishClient(base_url=MIROFISH_URL)
    print(f"Connessione a MiroFish ({MIROFISH_URL})...")

    api_available = client.health_check(retries=3, delay=3)

    if not api_available:
        print("\nATTENZIONE: MiroFish backend non raggiungibile.")
        print("Assicurati di aver eseguito: docker compose up -d")
        print("\nPreparo comunque i file seed combinati per esecuzione manuale...\n")

        for scenario_id in scenarios:
            print(f"\n--- {scenario_id.upper()} ---")
            prepare_combined_seed(scenario_id)
            print_manual_instructions(scenario_id)

        # Genera comunque il report HTML (con dati placeholder)
        print("\n\nGenero il template del report comparativo...")
        from generate_comparison import main as generate_report
        generate_report()

        print("\nI file seed combinati sono pronti in scenarios/scenario_X/seed_combined.md")
        print("Segui le istruzioni sopra per eseguire manualmente su http://localhost:3000")
        return

    print("Backend raggiungibile!\n")

    # Esegui ogni scenario
    results = {}
    for scenario_id in scenarios:
        success = run_scenario_api(client, scenario_id)
        results[scenario_id] = "Completato" if success else "Fallito/Manuale"
        print()

    # Genera il report comparativo
    print("\nGenerazione report comparativo...")
    try:
        from generate_comparison import main as generate_report
        generate_report()
    except Exception as e:
        print(f"Errore nella generazione del report: {e}")

    # Riepilogo
    print("\n" + "=" * 60)
    print("RIEPILOGO ESECUZIONE")
    print("=" * 60)
    for sid, status in results.items():
        print(f"  {sid}: {status}")
    print(f"\nReport comparativo: {OUTPUT_DIR}/confronto_scenari.html")
    print(f"Interfaccia MiroFish: http://localhost:3000")


if __name__ == "__main__":
    main()
