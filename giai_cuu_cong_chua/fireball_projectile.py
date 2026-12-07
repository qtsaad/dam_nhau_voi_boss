"""Fireball projectile that hits two adjacent tower lanes."""

from projectile import Projectile


class FireballProjectile(Projectile):
    """A fireball scorching two adjacent lanes."""

    def __init__(
        self,
        name: str = "Cầu lửa",
        base_damage: int = 1,
        warning: str = "cẩn thận lan sang làn bên!",
    ) -> None:
        """Initialize a fireball projectile with configurable name, damage, and warning."""
        super().__init__(name, base_damage, warning)

    def lanes_hit(self, target_lane: int) -> list[int]:
        """Return two adjacent lanes starting from or ending at target_lane."""
        lane = self._validate_lane(target_lane)
        if lane < 3:
            return [lane, lane + 1]
        return [2, 3]
