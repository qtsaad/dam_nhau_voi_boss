"""Abstract base class for projectiles thrown by the tower boss."""

from abc import ABC, abstractmethod

from validator import Validator


class Projectile(ABC):
    """Represent a projectile thrown down the tower lanes."""

    def __init__(self, name: str, base_damage: int, warning: str = "") -> None:
        """Initialize a projectile with a display name, base damage, and warning."""
        self._name = Validator.require_text(name, "Projectile name")
        self._base_damage = Validator.require_int(base_damage, "Base damage", 1)
        self._warning = warning.strip() if hasattr(warning, "strip") else ""

    @property
    def name(self) -> str:
        """Return the Vietnamese display name of the projectile."""
        return self._name

    @property
    def base_damage(self) -> int:
        """Return the base damage value."""
        return self._base_damage

    @property
    def warning(self) -> str:
        """Return the optional Vietnamese warning suffix."""
        return self._warning

    @staticmethod
    def _validate_lane(target_lane: int) -> int:
        """Validate that target_lane is an integer in [1, 3]."""
        lane = Validator.require_int(target_lane, "Lane", 1)
        if lane > 3:
            raise ValueError("Lane must be between 1 and 3.")
        return lane

    @abstractmethod
    def lanes_hit(self, target_lane: int) -> list[int]:
        """Return the list of lane numbers (1..3) hit by this projectile."""

    def damage(self) -> int:
        """Return the HP damage dealt if the player is hit."""
        return self.base_damage

    def can_defuse(self) -> bool:
        """Return whether the player can defuse this projectile."""
        return False

    def describe(self, target_lane: int) -> str:
        """Return a Vietnamese warning describing the incoming projectile."""
        lanes = ", ".join(str(lane) for lane in self.lanes_hit(target_lane))
        base = f"{self.name} lao xuống làn [{lanes}] (sát thương: {self.damage()} HP)"
        return f"{base} — {self._warning}" if self._warning else base
