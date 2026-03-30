"""
services/weather_service.py — Lógica de negócio e telas do terminal
"""

from datetime import datetime

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.rule import Rule
from rich.prompt import Prompt
from rich import box

from clients.weather_api import fetch_now, fetch_forecast, fetch_rain
from utils.storage import save_to_json

console = Console()

CITY = "Belo Horizonte, MG"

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


# ── helpers ───────────────────────────────────────────────────────────────────

def weather_label(code: int) -> str:
    return WMO_CODES.get(code, f"código {code}")


def clear():
    console.clear()
    console.print()
    console.print(Rule(f"[bold white] {CITY} [/bold white]", style="dim"))
    console.print()


def wait_back(save_payload: dict = None, consulta: str = "") -> str:
    """Exibe opções de navegação. Retorna 'exit' ou qualquer input para voltar."""
    while True:
        console.print()
        if save_payload:
            console.print("[dim]  back  |  save  |  exit[/dim]")
        else:
            console.print("[dim]  back  |  exit[/dim]")
        console.print()
        choice = Prompt.ask("[dim]>[/dim]").strip().lower()
        if choice == "save" and save_payload is not None:
            save_to_json(consulta, CITY, save_payload)
            save_payload = None
        else:
            return choice


# ── telas ─────────────────────────────────────────────────────────────────────

def screen_agora() -> str:
    clear()
    data = fetch_now()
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


def screen_temperatura() -> str:
    clear()
    data = fetch_now()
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


def screen_umidade() -> str:
    clear()
    data = fetch_now()
    if not data:
        return wait_back()

    hum   = data["current"]["relative_humidity_2m"]
    level = (
        "[green]boa[/green]"        if hum >= 60
        else "[yellow]baixa[/yellow]"   if hum >= 40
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


def screen_vento() -> str:
    clear()
    data = fetch_now()
    if not data:
        return wait_back()

    speed = data["current"]["wind_speed_10m"]
    level = (
        "[green]calmo[/green]"          if speed < 20
        else "[yellow]moderado[/yellow]"    if speed < 50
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


def screen_chuva() -> str:
    clear()
    data = fetch_rain()
    if not data:
        return wait_back()

    hourly   = data["hourly"]
    hours    = hourly["time"]
    probs    = hourly["precipitation_probability"]
    vols     = hourly["precipitation"]
    now_hour = datetime.now().hour

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold dim")
    table.add_column("hora",          style="dim",     width=7)
    table.add_column("probabilidade", justify="right", width=14)
    table.add_column("volume",        justify="right", width=10)
    table.add_column("",                               width=20)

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
            {
                "hora":             f"{int(h[11:13]):02d}h",
                "probabilidade_pct": p or 0,
                "volume_mm":         round(v or 0, 1),
            }
            for h, p, v in zip(hours, probs, vols)
            if int(h[11:13]) >= now_hour
        ]
    }
    return wait_back(payload, "chuva")


def screen_previsao() -> str:
    clear()
    data = fetch_forecast()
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
                "data":     d,
                "min_c":    mn,
                "max_c":    mx,
                "chuva_mm": round(r, 1) if r else 0,
                "condicao": weather_label(c),
            }
            for d, mx, mn, r, c in zip(dates, max_temps, min_temps, rains, codes)
        ]
    }
    return wait_back(payload, "previsao")