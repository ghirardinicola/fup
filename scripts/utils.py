"""
Client API per MiroFish – Utility per l'orchestratore

COSA FA:
    Fornisce una classe MiroFishClient che incapsula le chiamate HTTP
    all'API backend di MiroFish (porta 5001).

PERCHÉ:
    Centralizza la logica di comunicazione con MiroFish, gestione errori
    e retry, evitando duplicazione di codice negli script.
"""

import time
import requests
from pathlib import Path


class MiroFishClient:
    """Client per interagire con l'API REST di MiroFish."""

    def __init__(self, base_url: str = "http://localhost:5001", timeout: int = 120):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def health_check(self, retries: int = 10, delay: int = 5) -> bool:
        """Verifica che il backend MiroFish sia raggiungibile."""
        for attempt in range(retries):
            try:
                resp = self.session.get(f"{self.base_url}/", timeout=10)
                if resp.status_code == 200:
                    return True
            except requests.ConnectionError:
                pass
            if attempt < retries - 1:
                print(f"  Tentativo {attempt + 1}/{retries} fallito, riprovo tra {delay}s...")
                time.sleep(delay)
        return False

    def upload_seed(self, file_path: str | Path) -> dict:
        """
        Carica un documento seed su MiroFish.

        Args:
            file_path: Percorso al file markdown da caricare

        Returns:
            Risposta JSON dall'API
        """
        file_path = Path(file_path)
        with open(file_path, "rb") as f:
            files = {"file": (file_path.name, f, "text/markdown")}
            resp = self.session.post(
                f"{self.base_url}/api/upload",
                files=files,
                timeout=self.timeout,
            )
        resp.raise_for_status()
        return resp.json()

    def generate_ontology(self, simulation_requirement: str) -> dict:
        """
        Avvia la generazione dell'ontologia dal documento seed caricato.

        Args:
            simulation_requirement: Descrizione in linguaggio naturale
                dell'obiettivo di simulazione (in italiano)

        Returns:
            Risposta JSON con l'ontologia generata
        """
        resp = self.session.post(
            f"{self.base_url}/api/graph/ontology/generate",
            json={"simulation_requirement": simulation_requirement},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def build_graph(self) -> dict:
        """Costruisce il knowledge graph dalle entità estratte."""
        resp = self.session.post(
            f"{self.base_url}/api/graph/build",
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def create_simulation(self, scenario_id: str, language: str = "it") -> dict:
        """Inizializza una nuova simulazione."""
        resp = self.session.post(
            f"{self.base_url}/api/simulation/create",
            json={"scenario_id": scenario_id, "language": language},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def prepare_simulation(self, config: dict) -> dict:
        """
        Prepara la simulazione con i parametri dello scenario.

        Args:
            config: Configurazione completa dello scenario (dal file JSON)
        """
        resp = self.session.post(
            f"{self.base_url}/api/simulation/prepare",
            json=config,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def start_simulation(self, max_rounds: int = 40, platform: str = "parallel") -> dict:
        """Avvia la simulazione."""
        resp = self.session.post(
            f"{self.base_url}/api/simulation/start",
            json={"max_rounds": max_rounds, "platform": platform},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()

    def get_simulation_status(self) -> dict:
        """Interroga lo stato corrente della simulazione."""
        resp = self.session.post(
            f"{self.base_url}/api/simulation/get_run_status",
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def wait_for_completion(self, poll_interval: int = 15, max_wait: int = 3600) -> str:
        """
        Attende il completamento della simulazione con polling.

        Args:
            poll_interval: Secondi tra ogni verifica
            max_wait: Tempo massimo di attesa in secondi

        Returns:
            Stato finale della simulazione
        """
        elapsed = 0
        while elapsed < max_wait:
            try:
                status = self.get_simulation_status()
                current = status.get("status", "unknown")
                if current in ("completed", "failed", "error"):
                    return current
            except requests.RequestException:
                pass

            time.sleep(poll_interval)
            elapsed += poll_interval

            if elapsed % 60 == 0:
                print(f"  In attesa... ({elapsed // 60} minuti trascorsi)")

        return "timeout"

    def generate_report(self) -> dict:
        """Genera il report della simulazione tramite ReportAgent."""
        resp = self.session.post(
            f"{self.base_url}/api/report/generate",
            timeout=300,  # La generazione del report può richiedere tempo
        )
        resp.raise_for_status()
        return resp.json()

    def get_report(self) -> dict:
        """Scarica il report generato."""
        resp = self.session.get(
            f"{self.base_url}/api/simulation/report",
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()
