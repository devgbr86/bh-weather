"""
utils/storage.py — Persistência de consultas em data/weather.json
"""

import json
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

console = Console()

DATA_FILE = Path(__file__).parent.parent / "data" / "weather.json"


def save_to_json(consulta: str, cidade: str, payload: dict) -> bool:
    """Persiste um registro no weather.json com timestamp e dados da consulta."""
    registro = {
        "salvo_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "consulta": consulta,
        "cidade":   cidade,
        "dados":    payload,
    }
    try:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    historico = json.load(f)
                    if not isinstance(historico, list):
                        historico = []
            except (json.JSONDecodeError, ValueError):
                historico = []
        else:
            historico = []

        historico.append(registro)

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(historico, f, ensure_ascii=False, indent=2)

        ts = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        console.print(Panel(
            f"  [bold green]dados salvos com sucesso[/bold green]\n\n"
            f"  [dim]consulta  [/dim] {consulta}\n"
            f"  [dim]arquivo   [/dim] data/weather.json\n"
            f"  [dim]horario   [/dim] {ts}",
            border_style="green",
            padding=(0, 2),
        ))
        return True

    except OSError as e:
        console.print(Panel(
            f"  [bold red]erro ao salvar[/bold red]\n\n  [dim]{e}[/dim]",
            border_style="red",
            padding=(0, 2),
        ))
        return False