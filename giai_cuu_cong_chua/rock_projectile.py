"""Rock projectile that hits a single tower lane."""

from projectile import Projectile


class RockProjectile(Projectile):
    """A heavy rock hitting one specific lane."""

    def __init__(
        self,
        name: str = "Đá tảng",
        base_damage: int = 1,
        warning: str = "né sang làn khác!",
    ) -> None:
        """Initialize a rock projectile with configurable name, damage, and warning."""
        super().__init__(name, base_damage, warning)

    def lanes_hit(self, target_lane: int) -> list[int]:
        """Return the single lane targeted by the rock."""
        return [self._validate_lane(target_lane)]
