#!/usr/bin/env python3
"""
weather.py — Belo Horizonte weather terminal
Usage: python weather.py
"""

import sys
import urllib.request
import urllib.parse
import json
from datetime import datetime
from pathlib import Path

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.prompt import Prompt
    from rich import box
except ImportError:
    print("Missing dependency. Run: pip install rich")
    sys.exit(1)

console = Console()

BH_LAT = -19.9167
BH_LON = -43.9345
CITY   = "Belo Horizonte, MG"

BASE_URL  = "https://api.open-meteo.com/v1/forecast"
DATA_FILE = Path(__file__).parent / "data.json"

PARAMS_NOW = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "current":         "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
}

PARAMS_FORECAST = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "daily":           "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
    "forecast_days":   7,
}

PARAMS_RAIN = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "hourly":          "precipitation_probability,precipitation",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
    "forecast_days":   1,
}

WMO_CODES = {
    0:  "céu limpo",
    1:  "predominantemente limpo",
    2:  "parcialmente nublado",
    3:  "nublado",
    45: "névoa",
    48: "névoa com geada",
    51: "garoa leve",
    53: "garoa moderada",
    55: "garoa densa",
    61: "chuva leve",
    63: "chuva moderada",
    65: "chuva forte",
    80: "pancadas leves",
    81: "pancadas moderadas",
    82: "pancadas fortes",
    95: "trovoada",
    96: "trovoada com granizo",
    99: "trovoada com granizo forte",
}

COMMANDS = {
    "agora":       "resumo completo agora",
    "temperatura": "temperatura atual",
    "umidade":     "umidade relativa do ar",
    "vento":       "velocidade do vento",
    "chuva":       "probabilidade de chuva hora a hora",
    "previsao":    "previsão dos próximos 7 dias",
}


# ── helpers ───────────────────────────────────────────────────────────────────

def weather_label(code):
    return WMO_CODES.get(code, f"código {code}")


def save_to_json(consulta: str, payload: dict):
    """Persiste um registro no data.json com timestamp e dados da consulta."""
    registro = {
        "salvo_em":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "consulta":  consulta,
        "cidade":    CITY,
        "dados":     payload,
    }
    try:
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
            f"  [dim]arquivo   [/dim] data.json\n"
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


def fetch(params):
    url = BASE_URL + "?" + urllib.parse.urlencode(params, doseq=True)
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        console.print(f"\n  [red]erro ao buscar dados: {e}[/red]\n")
        return None


def clear():
    console.clear()
    console.print()
    console.print(Rule(f"[bold white] {CITY} [/bold white]", style="dim"))
    console.print()


def wait_back(save_payload: dict = None, consulta: str = ""):
    """Show back/save/exit prompt. Loops after save so user sees confirmation."""
    while True:
        console.print()
        if save_payload:
            console.print("[dim]  back  |  save  |  exit[/dim]")
        else:
            console.print("[dim]  back  |  exit[/dim]")
        console.print()
        choice = Prompt.ask("[dim]>[/dim]").strip().lower()
        if choice == "save" and save_payload is not None:
            save_to_json(consulta, save_payload)
            save_payload = None  # desativa save apos usar
        else:
            return choice


# ── screens ───────────────────────────────────────────────────────────────────

def screen_agora():
    clear()
    data = fetch(PARAMS_NOW)
    if not data:
        return wait_back()

    c    = data["current"]
    temp = c["temperature_2m"]
    hum  = c["relative_humidity_2m"]
    wind = c["wind_speed_10m"]
    rain = c["precipitation"]
    code = c["weather_code"]

    console.print(Panel(
        f"  [bold white]{temp}°C[/bold white]   [dim]{weather_label(code)}[/dim]\n\n"
        f"  [cyan]umidade[/cyan]      {hum}%\n"
        f"  [blue]vento[/blue]        {wind} km/h\n"
        f"  [cyan]chuva agora[/cyan]  {rain} mm",
        title="[bold]agora[/bold]",
        border_style="white",
        padding=(1, 3),
    ))
    payload = {
        "temperatura_c": temp,
        "condicao":      weather_label(code),
        "umidade_pct":   hum,
        "vento_kmh":     wind,
        "chuva_mm":      rain,
    }
    return wait_back(payload, "agora")


def screen_temperatura():
    clear()
    data = fetch(PARAMS_NOW)
    if not data:
        return wait_back()

    temp = data["current"]["temperature_2m"]
    code = data["current"]["weather_code"]

    console.print(Panel(
        f"[bold white]{temp}°C[/bold white]\n"
        f"[dim]{weather_label(code)}[/dim]",
        title="[bold]temperatura[/bold]",
        border_style="yellow",
        padding=(1, 4),
    ))
    payload = {
        "temperatura_c": temp,
        "condicao":      weather_label(code),
    }
    return wait_back(payload, "temperatura")


def screen_umidade():
    clear()
    data = fetch(PARAMS_NOW)
    if not data:
        return wait_back()

    hum   = data["current"]["relative_humidity_2m"]
    level = (
        "[green]boa[/green]"          if hum >= 60
        else "[yellow]baixa[/yellow]"     if hum >= 40
        else "[red]muito baixa[/red]"
    )

    console.print(Panel(
        f"[bold white]{hum}%[/bold white]  {level}\n"
        f"[dim]referência saudável: acima de 60%[/dim]",
        title="[bold]umidade[/bold]",
        border_style="cyan",
        padding=(1, 4),
    ))
    payload = {"umidade_pct": hum}
    return wait_back(payload, "umidade")


def screen_vento():
    clear()
    data = fetch(PARAMS_NOW)
    if not data:
        return wait_back()

    speed = data["current"]["wind_speed_10m"]
    level = (
        "[green]calmo[/green]"           if speed < 20
        else "[yellow]moderado[/yellow]"     if speed < 50
        else "[red]forte[/red]"
    )

    console.print(Panel(
        f"[bold white]{speed} km/h[/bold white]  {level}",
        title="[bold]vento[/bold]",
        border_style="blue",
        padding=(1, 4),
    ))
    payload = {"vento_kmh": speed}
    return wait_back(payload, "vento")


def screen_chuva():
    clear()
    data = fetch(PARAMS_RAIN)
    if not data:
        return wait_back()

    hourly   = data["hourly"]
    hours    = hourly["time"]
    probs    = hourly["precipitation_probability"]
    vols     = hourly["precipitation"]
    now_hour = datetime.now().hour

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold dim")
    table.add_column("hora",          style="dim",    width=7)
    table.add_column("probabilidade", justify="right", width=14)
    table.add_column("volume",        justify="right", width=10)
    table.add_column("",              width=20)

    for h, p, v in zip(hours, probs, vols):
        hour = int(h[11:13])
        if hour < now_hour:
            continue
        filled = int((p or 0) / 10)
        bar    = "[cyan]" + "█" * filled + "[/cyan]" + "[dim]" + "░" * (10 - filled) + "[/dim]"
        style  = "bold white" if hour == now_hour else ""
        table.add_row(f"{hour:02d}h", f"{p or 0}%", f"{v or 0:.1f} mm", bar, style=style)

    console.print(table)
    payload = {
        "horas": [
            {"hora": f"{int(h[11:13]):02d}h", "probabilidade_pct": p or 0, "volume_mm": round(v or 0, 1)}
            for h, p, v in zip(hours, probs, vols)
            if int(h[11:13]) >= now_hour
        ]
    }
    return wait_back(payload, "chuva")


def screen_previsao():
    clear()
    data = fetch(PARAMS_FORECAST)
    if not data:
        return wait_back()

    daily     = data["daily"]
    dates     = daily["time"]
    max_temps = daily["temperature_2m_max"]
    min_temps = daily["temperature_2m_min"]
    rains     = daily["precipitation_sum"]
    codes     = daily["weather_code"]
    weekdays  = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold dim")
    table.add_column("data",     width=14)
    table.add_column("min",      justify="right", width=7)
    table.add_column("max",      justify="right", width=7)
    table.add_column("chuva",    justify="right", width=10)
    table.add_column("condição", width=28)

    for i, (d, mx, mn, r, c) in enumerate(zip(dates, max_temps, min_temps, rains, codes)):
        dt       = datetime.strptime(d, "%Y-%m-%d")
        label    = "[bold white]hoje[/bold white]" if i == 0 else weekdays[dt.weekday()]
        date_fmt = dt.strftime("%d/%m")
        rain_str = f"[cyan]{r:.1f} mm[/cyan]" if r and r > 0 else "[dim]—[/dim]"
        table.add_row(
            f"{label} [dim]{date_fmt}[/dim]",
            f"[blue]{mn}°[/blue]",
            f"[red]{mx}°[/red]",
            rain_str,
            f"[dim]{weather_label(c)}[/dim]",
        )

    console.print(table)
    console.print()
    payload = {
        "dias": [
            {
                "data":       d,
                "min_c":      mn,
                "max_c":      mx,
                "chuva_mm":   round(r, 1) if r else 0,
                "condicao":   weather_label(c),
            }
            for d, mx, mn, r, c in zip(dates, max_temps, min_temps, rains, codes)
        ]
    }
    return wait_back(payload, "previsao")


# ── menu & loop ───────────────────────────────────────────────────────────────

SCREENS = {
    "agora":       screen_agora,
    "temperatura": screen_temperatura,
    "umidade":     screen_umidade,
    "vento":       screen_vento,
    "chuva":       screen_chuva,
    "previsao":    screen_previsao,
}


def show_menu():
    clear()
    console.print(f"  [dim]fonte: Open-Meteo · dados em tempo real[/dim]")
    console.print()
    for cmd, desc in COMMANDS.items():
        console.print(f"  [bold white]{cmd:<14}[/bold white] [dim]{desc}[/dim]")
    console.print()
    console.print(f"  [dim]{'exit':<14} fechar[/dim]")
    console.print()


def main():
    while True:
        show_menu()
        choice = Prompt.ask("[dim]>[/dim]").strip().lower()

        if not choice:
            continue

        if choice == "exit":
            console.print()
            console.print("[dim]  weatherterm disable[/dim]")
            console.print()
            break

        if choice in SCREENS:
            result = SCREENS[choice]()
            if result == "exit":
                console.print()
                console.print("[dim]  weatherterm disable[/dim]")
                console.print()
                break
            # back ou qualquer input → volta pro menu
        else:
            console.print(f"\n  [red]comando desconhecido: {choice}[/red]")
            Prompt.ask("[dim]  enter para continuar[/dim]")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[dim]  weatherterm disable[/dim]\n")