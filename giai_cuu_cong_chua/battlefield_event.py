"""Dynamic battlefield events and boss-attack configs loaded from JSON."""

from typing import Any

from json_storage import JsonStorage
from validator import Validator


class BattlefieldEvent:
    """Represent a mid-battle event with selectable reward options."""

    _SUPPORTED_EFFECTS = ("heal", "upgrade_weapon", "add_score")
    _ATTACK_TYPES = ("Rock", "Fireball", "Bomb")
    _DEFAULT_ATTACKS: tuple[dict[str, str | int], ...] = (
        {"type": "Rock", "name": "Đá tảng", "base_damage": 1, "warning": "né sang làn khác!"},
        {"type": "Fireball", "name": "Cầu lửa", "base_damage": 1, "warning": "cẩn thận lan sang làn bên!"},
        {"type": "Bomb", "name": "Bom hẹn giờ", "base_damage": 2, "warning": "gõ 'g' để gỡ bom"},
    )
    _DEFAULT_EVENTS: tuple[dict[str, Any], ...] = (
        {
            "title": "Rương tiếp tế",
            "prompt": "Bạn tìm thấy rương tiếp tế! Hãy chọn 1 phần thưởng:",
            "options": [
                {"label": "Hồi phục +1 HP đã mất", "effect": "heal", "amount": 1},
                {"label": "Chọn vũ khí mới (+1 Sát thương vĩnh viễn)", "effect": "upgrade_weapon", "amount": 1},
            ],
        },
    )

    def __init__(self, title: str, prompt: str, options: list[dict[str, Any]]) -> None:
        """Initialize and validate a battlefield event and its reward options."""
        self._title = Validator.require_text(title, "Event title")
        self._prompt = Validator.require_text(prompt, "Event prompt")
        if not hasattr(options, "__iter__") or hasattr(options, "casefold"):
            raise ValueError("Event options must be a list.")
        validated: list[dict[str, str | int]] = []
        for opt in options:
            if not hasattr(opt, "items"):
                raise ValueError("Each event option must be an object.")
            effect = Validator.require_text(opt.get("effect", ""), "Event effect")
            if effect not in self._SUPPORTED_EFFECTS:
                raise ValueError(f"Unsupported event effect: {effect}")
            validated.append(
                {
                    "label": Validator.require_text(opt.get("label", ""), "Option label"),
                    "effect": effect,
                    "amount": Validator.require_int(opt.get("amount"), "Option amount", 1),
                }
            )
        if len(validated) < 2:
            raise ValueError("Event must have at least 2 options.")
        self._options = validated

    @property
    def title(self) -> str:
        """Return the event title."""
        return self._title

    @property
    def prompt(self) -> str:
        """Return the event description prompt."""
        return self._prompt

    @property
    def options(self) -> list[dict[str, str | int]]:
        """Return a shallow copy of the validated reward options."""
        return [dict(opt) for opt in self._options]

    @classmethod
    def default_events(cls) -> list["BattlefieldEvent"]:
        """Return built-in fallback battlefield events."""
        return [cls(e["title"], e["prompt"], e["options"]) for e in cls._DEFAULT_EVENTS]

    @classmethod
    def load_from_storage(
        cls, storage: JsonStorage
    ) -> tuple[list[dict[str, str | int]], list["BattlefieldEvent"], str | None]:
        """Load flat event list from data/events.json with safe fallback."""
        data, warning = storage.load_json("events.json")
        if warning is not None or not hasattr(data, "__iter__") or hasattr(data, "casefold") or hasattr(data, "items"):
            return (
                [dict(item) for item in cls._DEFAULT_ATTACKS],
                cls.default_events(),
                "Không thể đọc data/events.json, đang dùng sự kiện và đòn đánh mặc định.",
            )

        attacks: list[dict[str, str | int]] = []
        events: list[BattlefieldEvent] = []
        partial_bad = False

        for item in data:
            if not hasattr(item, "items"):
                partial_bad = True
                continue
            kind = item.get("type")
            try:
                if kind in cls._ATTACK_TYPES:
                    attacks.append(
                        {
                            "type": str(kind),
                            "name": Validator.require_text(item.get("name", ""), "Attack name"),
                            "base_damage": Validator.require_int(item.get("base_damage"), "Base damage", 1),
                            "warning": Validator.require_text(item.get("warning", ""), "Attack warning"),
                        }
                    )
                elif kind == "Event":
                    events.append(
                        cls(
                            title=item.get("title", ""),
                            prompt=item.get("prompt", ""),
                            options=item.get("options", []),
                        )
                    )
                else:
                    partial_bad = True
            except (TypeError, ValueError):
                partial_bad = True

        if not attacks:
            attacks = [dict(item) for item in cls._DEFAULT_ATTACKS]
            partial_bad = True
        if not events:
            events = cls.default_events()
            partial_bad = True

        if partial_bad:
            return (
                attacks,
                events,
                "Một phần data/events.json bị lỗi, đã dùng giá trị mặc định cho phần thiếu.",
            )
        return attacks, events, None
