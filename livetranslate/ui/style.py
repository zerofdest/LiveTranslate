"""Overlay style helpers and compatibility exports."""

from livetranslate.config.defaults import DEFAULT_STYLE, STYLE_PRESETS


def _hex_to_rgba(hex_color: str, opacity: int) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"rgba({r},{g},{b},{opacity})"


