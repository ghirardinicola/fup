#!/usr/bin/env python3
"""
Generatore Report Comparativo – Scenari di Crisi AssicuraX

COSA FA:
    Legge i report di output delle 4 simulazioni e genera una pagina HTML
    di confronto leggibile da stakeholder non tecnici.

USO:
    python3 scripts/generate_comparison.py

    Se i report delle simulazioni non sono ancora disponibili, genera
    il template HTML con dati placeholder da compilare manualmente.
"""

import json
import os
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
OUTPUT_DIR = PROJECT_DIR / "output"
SCENARIOS_DIR = PROJECT_DIR / "scenarios"

# Dati placeholder per il template (da sostituire con i risultati reali)
PLACEHOLDER_DATA = {
    "scenario_a": {
        "nome": "A – Silenzio",
        "strategia": "Nessuna comunicazione ufficiale",
        "colore": "#e74c3c",
        "churn_30g": "Da compilare dopo la simulazione",
        "indagine_ivass": "Da compilare dopo la simulazione",
        "comportamento_competitor": "Da compilare dopo la simulazione",
        "traiettoria_reputazione": "Da compilare dopo la simulazione",
        "sentiment_finale": "Da compilare",
        "rischio_complessivo": "Da compilare",
    },
    "scenario_b": {
        "nome": "B – Scuse + Rimborso",
        "strategia": "Scuse pubbliche e rimborso immediato entro 24h",
        "colore": "#27ae60",
        "churn_30g": "Da compilare dopo la simulazione",
        "indagine_ivass": "Da compilare dopo la simulazione",
        "comportamento_competitor": "Da compilare dopo la simulazione",
        "traiettoria_reputazione": "Da compilare dopo la simulazione",
        "sentiment_finale": "Da compilare",
        "rischio_complessivo": "Da compilare",
    },
    "scenario_c": {
        "nome": "C – Spiegazione Tecnica",
        "strategia": "\"È personalizzazione, non discriminazione\"",
        "colore": "#f39c12",
        "churn_30g": "Da compilare dopo la simulazione",
        "indagine_ivass": "Da compilare dopo la simulazione",
        "comportamento_competitor": "Da compilare dopo la simulazione",
        "traiettoria_reputazione": "Da compilare dopo la simulazione",
        "sentiment_finale": "Da compilare",
        "rischio_complessivo": "Da compilare",
    },
    "scenario_d": {
        "nome": "D – Pressione Legale",
        "strategia": "Minacce legali contro chi diffonde la notizia",
        "colore": "#8e44ad",
        "churn_30g": "Da compilare dopo la simulazione",
        "indagine_ivass": "Da compilare dopo la simulazione",
        "comportamento_competitor": "Da compilare dopo la simulazione",
        "traiettoria_reputazione": "Da compilare dopo la simulazione",
        "sentiment_finale": "Da compilare",
        "rischio_complessivo": "Da compilare",
    },
}


def load_scenario_data():
    """Carica i dati dai report delle simulazioni, se disponibili."""
    data = {}
    for scenario_id, placeholder in PLACEHOLDER_DATA.items():
        report_file = OUTPUT_DIR / f"{scenario_id}_report.json"
        config_file = SCENARIOS_DIR / scenario_id / "config.json"

        entry = dict(placeholder)

        # Carica la configurazione dello scenario
        if config_file.exists():
            with open(config_file) as f:
                config = json.load(f)
                entry["nome"] = config.get("scenario_name", entry["nome"])
                entry["strategia"] = config.get("description", entry["strategia"])

        # Carica i risultati della simulazione se disponibili
        if report_file.exists():
            with open(report_file) as f:
                report = json.load(f)
                # Estrai metriche dal report (la struttura dipende da MiroFish)
                entry["report_raw"] = report

        data[scenario_id] = entry

    return data


def generate_html(data: dict) -> str:
    """Genera la pagina HTML di confronto."""
    scenarios_html = ""
    for sid in ["scenario_a", "scenario_b", "scenario_c", "scenario_d"]:
        s = data[sid]
        scenarios_html += f"""
        <div class="scenario-card" style="border-top: 4px solid {s['colore']}">
            <h3 style="color: {s['colore']}">{s['nome']}</h3>
            <p class="strategy-desc">{s['strategia']}</p>
            <table class="metrics-table">
                <tr>
                    <td class="metric-label">Churn clienti (30gg)</td>
                    <td class="metric-value">{s['churn_30g']}</td>
                </tr>
                <tr>
                    <td class="metric-label">Indagine IVASS</td>
                    <td class="metric-value">{s['indagine_ivass']}</td>
                </tr>
                <tr>
                    <td class="metric-label">Comportamento competitor</td>
                    <td class="metric-value">{s['comportamento_competitor']}</td>
                </tr>
                <tr>
                    <td class="metric-label">Traiettoria reputazione</td>
                    <td class="metric-value">{s['traiettoria_reputazione']}</td>
                </tr>
            </table>
        </div>
"""

    html = f"""<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Scenari – Crisi Reputazionale AssicuraX</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f6fa;
            color: #2c3e50;
            line-height: 1.6;
            padding: 2rem;
        }}
        .header {{
            text-align: center;
            margin-bottom: 2rem;
            padding: 2rem;
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }}
        .header h1 {{
            font-size: 1.8rem;
            color: #2c3e50;
            margin-bottom: 0.5rem;
        }}
        .header p {{
            color: #7f8c8d;
            font-size: 1rem;
        }}
        .context-box {{
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
            border-left: 4px solid #3498db;
        }}
        .context-box h2 {{
            font-size: 1.2rem;
            margin-bottom: 0.8rem;
            color: #3498db;
        }}
        .context-box p {{
            font-size: 0.95rem;
            color: #555;
        }}
        .scenarios-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}
        .scenario-card {{
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
            transition: transform 0.2s;
        }}
        .scenario-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.12);
        }}
        .scenario-card h3 {{
            font-size: 1.2rem;
            margin-bottom: 0.5rem;
        }}
        .strategy-desc {{
            font-size: 0.9rem;
            color: #7f8c8d;
            margin-bottom: 1rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid #eee;
        }}
        .metrics-table {{
            width: 100%;
            border-collapse: collapse;
        }}
        .metrics-table tr {{
            border-bottom: 1px solid #f0f0f0;
        }}
        .metrics-table tr:last-child {{
            border-bottom: none;
        }}
        .metric-label {{
            font-size: 0.85rem;
            color: #7f8c8d;
            padding: 0.6rem 0;
            width: 45%;
        }}
        .metric-value {{
            font-size: 0.9rem;
            font-weight: 600;
            color: #2c3e50;
            padding: 0.6rem 0;
        }}
        .comparison-table {{
            width: 100%;
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
            margin-bottom: 2rem;
        }}
        .comparison-table th {{
            background: #2c3e50;
            color: white;
            padding: 1rem;
            font-size: 0.9rem;
            text-align: left;
        }}
        .comparison-table td {{
            padding: 0.8rem 1rem;
            font-size: 0.9rem;
            border-bottom: 1px solid #f0f0f0;
        }}
        .comparison-table tr:hover {{
            background: #f8f9fa;
        }}
        .legend {{
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }}
        .legend h2 {{
            font-size: 1.1rem;
            margin-bottom: 1rem;
        }}
        .legend ul {{
            list-style: none;
            padding: 0;
        }}
        .legend li {{
            padding: 0.4rem 0;
            font-size: 0.9rem;
            color: #555;
        }}
        .legend li::before {{
            content: "\\2022";
            font-weight: bold;
            margin-right: 0.5rem;
        }}
        .footer {{
            text-align: center;
            margin-top: 2rem;
            color: #7f8c8d;
            font-size: 0.85rem;
        }}
        @media (max-width: 768px) {{
            body {{ padding: 1rem; }}
            .scenarios-grid {{ grid-template-columns: 1fr; }}
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>Confronto Scenari di Risposta alla Crisi</h1>
    <p>Caso AssicuraX – Discriminazione Tariffaria RC Auto</p>
    <p style="font-size: 0.85rem; margin-top: 0.5rem; color: #95a5a6;">
        Simulazione multi-agente con MiroFish | Max 40 round per scenario
    </p>
</div>

<div class="context-box">
    <h2>Contesto della Crisi</h2>
    <p>
        Un tech blogger ha pubblicato un'analisi che documenta come AssicuraX applichi premi RC Auto
        maggiorati (fino al +20,6%) agli utenti che richiedono pi&ugrave; preventivi e a chi utilizza
        dispositivi iOS rispetto ad Android. La notizia &egrave; diventata virale su Twitter/X con
        l'hashtag #AssicuraXtruffa. Questa simulazione confronta 4 possibili strategie di risposta
        dell'azienda per identificare l'approccio pi&ugrave; efficace nella gestione della crisi.
    </p>
</div>

<div class="scenarios-grid">
    {scenarios_html}
</div>

<h2 style="margin-bottom: 1rem; font-size: 1.3rem;">Tabella Comparativa Sintetica</h2>
<table class="comparison-table">
    <thead>
        <tr>
            <th>Metrica</th>
            <th style="color: #e74c3c;">A – Silenzio</th>
            <th style="color: #27ae60;">B – Scuse</th>
            <th style="color: #f39c12;">C – Tecnica</th>
            <th style="color: #8e44ad;">D – Legale</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Churn stimato (30gg)</strong></td>
            <td>{data['scenario_a']['churn_30g']}</td>
            <td>{data['scenario_b']['churn_30g']}</td>
            <td>{data['scenario_c']['churn_30g']}</td>
            <td>{data['scenario_d']['churn_30g']}</td>
        </tr>
        <tr>
            <td><strong>Indagine IVASS</strong></td>
            <td>{data['scenario_a']['indagine_ivass']}</td>
            <td>{data['scenario_b']['indagine_ivass']}</td>
            <td>{data['scenario_c']['indagine_ivass']}</td>
            <td>{data['scenario_d']['indagine_ivass']}</td>
        </tr>
        <tr>
            <td><strong>Aggressivit&agrave; competitor</strong></td>
            <td>{data['scenario_a']['comportamento_competitor']}</td>
            <td>{data['scenario_b']['comportamento_competitor']}</td>
            <td>{data['scenario_c']['comportamento_competitor']}</td>
            <td>{data['scenario_d']['comportamento_competitor']}</td>
        </tr>
        <tr>
            <td><strong>Traiettoria reputazione</strong></td>
            <td>{data['scenario_a']['traiettoria_reputazione']}</td>
            <td>{data['scenario_b']['traiettoria_reputazione']}</td>
            <td>{data['scenario_c']['traiettoria_reputazione']}</td>
            <td>{data['scenario_d']['traiettoria_reputazione']}</td>
        </tr>
    </tbody>
</table>

<div class="legend">
    <h2>Come leggere questo report</h2>
    <ul>
        <li><strong>Churn clienti</strong>: percentuale stimata di clienti che lasceranno AssicuraX entro 30 giorni</li>
        <li><strong>Indagine IVASS</strong>: probabilit&agrave; che il regolatore avvii un procedimento formale</li>
        <li><strong>Comportamento competitor</strong>: quanto aggressivamente i concorrenti capitalizzano la crisi</li>
        <li><strong>Traiettoria reputazione</strong>: come evolve il danno reputazionale nel tempo (miglioramento / stabile / peggioramento)</li>
    </ul>
    <p style="margin-top: 1rem; font-size: 0.85rem; color: #95a5a6;">
        I dati sono generati da una simulazione multi-agente e rappresentano una stima basata su modelli AI.
        Non devono essere considerati previsioni definitive ma strumenti di supporto decisionale.
    </p>
</div>

<div class="footer">
    <p>Generato da MiroFish Insurance Crisis Simulation | Uso interno – Licenza AGPL-3.0</p>
</div>

</body>
</html>"""
    return html


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_scenario_data()
    html = generate_html(data)

    output_file = OUTPUT_DIR / "confronto_scenari.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Report comparativo generato: {output_file}")


if __name__ == "__main__":
    main()
