"""Difficulty configuration loaded from JSON with safe built-in defaults."""

from json_storage import JsonStorage
from validator import Validator


class Difficulty:
    """Represent a difficulty preset for a tower-climbing run."""

    _DEFAULTS: dict[str, dict[str, str | int]] = {
        "easy": {
            "label": "Dễ",
            "tower_height": 4,
            "start_hp": 5,
            "projectiles_per_floor": 1,
            "base_points": 10,
            "boss_hp": 3,
        },
        "medium": {
            "label": "Trung bình",
            "tower_height": 5,
            "start_hp": 4,
            "projectiles_per_floor": 1,
            "base_points": 20,
            "boss_hp": 4,
        },
        "hard": {
            "label": "Khó",
            "tower_height": 6,
            "start_hp": 3,
            "projectiles_per_floor": 2,
            "base_points": 30,
            "boss_hp": 5,
        },
    }

    def __init__(
        self,
        label: str,
        tower_height: int,
        start_hp: int,
        projectiles_per_floor: int,
        base_points: int,
        boss_hp: int,
    ) -> None:
        """Initialize and validate a difficulty preset."""
        self._label = Validator.require_text(label, "Difficulty label")
        self._tower_height = Validator.require_int(tower_height, "tower_height", 1)
        self._start_hp = Validator.require_int(start_hp, "start_hp", 1)
        self._projectiles_per_floor = Validator.require_int(
            projectiles_per_floor, "projectiles_per_floor", 1
        )
        self._base_points = Validator.require_int(base_points, "base_points", 1)
        self._boss_hp = Validator.require_int(boss_hp, "boss_hp", 1)

    @property
    def label(self) -> str:
        """Return the Vietnamese display label."""
        return self._label

    @property
    def tower_height(self) -> int:
        """Return the number of floors in the tower."""
        return self._tower_height

    @property
    def start_hp(self) -> int:
        """Return the hero's starting HP."""
        return self._start_hp

    @property
    def projectiles_per_floor(self) -> int:
        """Return how many projectiles the boss throws each turn."""
        return self._projectiles_per_floor

    @property
    def base_points(self) -> int:
        """Return the base score awarded per successful dodge or attack."""
        return self._base_points

    @property
    def boss_hp(self) -> int:
        """Return the boss's starting HP."""
        return self._boss_hp

    @classmethod
    def load_all(cls, storage: JsonStorage) -> tuple[dict[str, "Difficulty"], str | None]:
        """Load all presets from levels.json, falling back to defaults on errors."""
        data, warning = storage.load_json("levels.json")
        unreadable = warning is not None or not hasattr(data, "items")
        source = {} if unreadable else data
        partial_fallback = False
        presets: dict[str, Difficulty] = {}

        for key, defaults in cls._DEFAULTS.items():
            raw = source.get(key)
            if not hasattr(raw, "items"):
                partial_fallback = True
                raw = {}
            try:
                presets[key] = cls(**{f: raw.get(f, d) for f, d in defaults.items()})
            except (TypeError, ValueError):
                partial_fallback = True
                presets[key] = cls(**defaults)

        for key, raw in source.items():
            if key in presets or not hasattr(raw, "items"):
                continue
            try:
                presets[key] = cls(**{f: raw[f] for f in cls._DEFAULTS["easy"]})
            except (KeyError, TypeError, ValueError):
                partial_fallback = True

        if unreadable:
            return presets, "Không thể đọc data/levels.json, đang dùng cấu hình độ khó mặc định."
        if partial_fallback:
            return presets, "Một phần data/levels.json bị lỗi, đã dùng giá trị mặc định cho phần thiếu."
        return presets, None
