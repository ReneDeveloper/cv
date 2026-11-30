from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 24
GUTTER = 22
SIDEBAR_WIDTH = 158
PRIMARY_COLOR = colors.HexColor("#16324F")
ACCENT_COLOR = colors.HexColor("#2F7C83")
SECONDARY_COLOR = colors.HexColor("#64748B")
TEXT_COLOR = colors.HexColor("#263442")
LIGHT_COLOR = colors.HexColor("#E8EFF2")
COLOR_PALETTES = {
    "professional_blue": {"name": "Azul profesional", "primary": "#16324F", "accent": "#2F7C83", "secondary": "#64748B", "text": "#263442", "light": "#E8EFF2"},
    "graphite_copper": {"name": "Grafito y cobre", "primary": "#30343B", "accent": "#B76E45", "secondary": "#747981", "text": "#292D33", "light": "#EEEAE6"},
    "forest_green": {"name": "Verde bosque", "primary": "#1F453A", "accent": "#668B6B", "secondary": "#68786D", "text": "#26332B", "light": "#E8EEE8"},
    "burgundy": {"name": "Borgoña", "primary": "#512D38", "accent": "#A85D62", "secondary": "#796A6D", "text": "#34292D", "light": "#F0E8EA"},
}


def color_palette(palette_id: str) -> dict[str, colors.Color]:
    try:
        values = COLOR_PALETTES[palette_id]
    except KeyError as exc:
        raise ValueError(f"Paleta de colores desconocida: {palette_id}") from exc
    return {key: colors.HexColor(value) for key, value in values.items() if key != "name"}


def palette_options() -> list[dict[str, str]]:
    return [{"id": palette_id, "name": values["name"]} for palette_id, values in COLOR_PALETTES.items()]
FONT_NAME = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
TITLE_SIZE = 24
SECTION_SIZE = 9
BODY_SIZE = 8.4
SMALL_SIZE = 7.4
LINE_LEADING = 11.2
MAX_PAGES = 2
FONT_DIR = Path(__file__).resolve().parents[1] / "assets" / "fonts"
