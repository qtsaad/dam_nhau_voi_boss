"""Bomb projectile that hits all three lanes unless defused."""

from projectile import Projectile


class BombProjectile(Projectile):
    """A bomb covering all three lanes that the player can defuse."""

    def __init__(
        self,
        name: str = "Bom hẹn giờ",
        base_damage: int = 2,
        warning: str = "gõ 'g' để gỡ bom",
    ) -> None:
        """Initialize a bomb projectile with configurable name, damage, and warning."""
        super().__init__(name, base_damage, warning)

    def lanes_hit(self, target_lane: int) -> list[int]:
        """Return all three lanes since the bomb blast covers the whole floor."""
        self._validate_lane(target_lane)
        return [1, 2, 3]

    def can_defuse(self) -> bool:
        """Return True because the player may defuse a bomb."""
        return True
