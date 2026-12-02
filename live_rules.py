import json
import os
from pathlib import Path

BOOLEAN_OVERRIDES = (
    "is_make_it_take_it", "should_win_by_x", "enable_thermal_chaos", "enable_ball_hog",
    "enable_diminishing_returns", "enable_slow_ball", "enable_survival", "enable_prison_rules",
    "enable_rampage",
)
NUMERIC_OVERRIDES = (
    "everyone_must_score_x", "shot_clock_override", "point_override_normal", "point_override_perimeter",
    "dunk_point_override", "layup_point_override", "alley_point_override", "block_point_amount",
    "def_rebound_point_amount", "off_rebound_point_amount", "interception_point_amount", "assist_point_amount",
)


def settings(mode):
    defaults = {
        "minimum": 2,
        "countdown": 15,
        "target": 21,
        "minutes": 4,
        "overrides": {},
        "style": "NBA" if mode == "5v5" and os.getenv("NBA_LIVE_RUN_5V5_NBA_RULES") == "1" else "Street",
    }
    try:
        data = json.loads(Path(__file__).with_name("live-server-rules.json").read_text(encoding="utf-8"))
        saved = data.get(mode, {})
        limits = {"minimum": (1, 6 if mode == "3v3" else 10), "countdown": (5, 60),
                  "target": (5, 99), "minutes": (1, 12)}
        for key, (minimum, maximum) in limits.items():
            value = saved.get(key)
            if type(value) is int and minimum <= value <= maximum:
                defaults[key] = value
        allowed = ("Street", "NBA", "Court Battles") if mode == "5v5" else ("Street", "NBA")
        if saved.get("style") in allowed:
            defaults["style"] = saved["style"]
        for key, value in saved.get("overrides", {}).items():
            if type(value) is int and (
                (key in BOOLEAN_OVERRIDES and value in (0, 1))
                or (key in NUMERIC_OVERRIDES and 0 <= value <= 99)
            ):
                defaults["overrides"][key] = value
    except (OSError, ValueError, AttributeError):
        pass
    return defaults


def merge_overrides(stock, custom):
    tokens = stock.rstrip(":").split(":")
    pairs = dict(zip(tokens[::2], tokens[1::2]))
    pairs.update(custom)
    return "".join(f"{key}:{value}:" for key, value in pairs.items())
