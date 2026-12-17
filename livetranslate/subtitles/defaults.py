"""Subtitle layout defaults, independent of Qt."""

from copy import deepcopy

from livetranslate.subtitles.lines import PRIMARY_TRANSLATION


# Default subtitle window settings
DEFAULT_SUBTITLE_WIN_SETTINGS = {
    "enabled": False,
    "sentences": 1,
    "window_width": 1000,
    "line_spacing": 8,
    "bg_color": "#000000",
    "bg_opacity": 76,
    "bg_image": "",
    "border_radius": 8,
    "auto_hide_timeout": 5,
    "auto_hide_animation": "fade",
    "auto_hide_duration": 300,
    "translation_length_threshold_1": 5,
    "translation_length_threshold_2": 30,
    "min_display_ms_short": 500,
    "min_display_ms_medium": 2000,
    "min_display_ms_long": 4500,
    "click_through": False,
    "window_x": None,
    "window_y": None,
    "lines": [
        {
            "type": "original",
            "enabled": True,
            "font_family": "Microsoft YaHei",
            "font_size": 24,
            "color": "#FFFFFF",
            "opacity": 255,
            "outline_enabled": True,
            "outline_color": "#000000",
            "outline_width": 2,
            "align": "center",
            "bg_image": "",
            "entry_animation": "none",
            "exit_animation": "none",
            "animation_duration": 300,
        },
        {
            "type": PRIMARY_TRANSLATION,
            "enabled": True,
            "font_family": "Microsoft YaHei",
            "font_size": 28,
            "color": "#FFD700",
            "opacity": 255,
            "outline_enabled": True,
            "outline_color": "#000000",
            "outline_width": 2,
            "align": "center",
            "bg_image": "",
            "entry_animation": "none",
            "exit_animation": "none",
            "animation_duration": 300,
        },
    ],
}


def _merge_settings(base, override):
    """Load current subtitle settings without rewriting line roles."""
    override = override or {}
    result = {key: deepcopy(override.get(key, value)) for key, value in base.items()}
    if not isinstance(result["lines"], list):
        result["lines"] = deepcopy(base["lines"])
    return result
