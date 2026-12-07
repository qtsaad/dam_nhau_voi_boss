"""Tower boss that throws polymorphic projectiles and takes damage."""

import random

from bomb_projectile import BombProjectile
from fireball_projectile import FireballProjectile
from projectile import Projectile
from rock_projectile import RockProjectile
from validator import Validator


class Boss:
    """Represent the boss guarding the princess at the top of the tower."""

    _PROJECTILE_REGISTRY: dict[str, type[Projectile]] = {
        "Rock": RockProjectile,
        "Fireball": FireballProjectile,
        "Bomb": BombProjectile,
    }

    def __init__(
        self,
        hp: int,
        rng: random.Random | None = None,
        attack_configs: list[dict[str, str | int]] | None = None,
    ) -> None:
        """Initialize the boss with starting HP, optional RNG, and attack configs."""
        self._hp = Validator.require_int(hp, "Boss HP", 1)
        self._max_hp = self._hp
        self._rng = rng if rng is not None else random.Random()
        valid = [
            dict(cfg)
            for cfg in (attack_configs or ())
            if cfg.get("type") in self._PROJECTILE_REGISTRY
        ]
        self._attack_configs = valid if valid else [
            {"type": key} for key in self._PROJECTILE_REGISTRY
        ]

    @property
    def hp(self) -> int:
        """Return current boss HP."""
        return self._hp

    @property
    def max_hp(self) -> int:
        """Return maximum boss HP."""
        return self._max_hp

    @property
    def is_defeated(self) -> bool:
        """Return True when the boss's HP reaches 0."""
        return self._hp <= 0

    def take_damage(self, amount: int = 1) -> int:
        """Reduce boss HP by amount (clamped to 0) and return remaining HP."""
        self._hp = max(0, self._hp - Validator.require_int(amount, "Damage amount", 0))
        return self._hp

    def throw_projectiles(self, count: int) -> list[tuple[Projectile, int]]:
        """Pick random projectiles from attack configs and target lanes (1..3)."""
        total = Validator.require_int(count, "Projectile count", 1)
        throws: list[tuple[Projectile, int]] = []
        for _ in range(total):
            cfg = self._rng.choice(self._attack_configs)
            proj_cls = self._PROJECTILE_REGISTRY[str(cfg["type"])]
            kwargs = {k: cfg[k] for k in ("name", "base_damage", "warning") if k in cfg}
            throws.append((proj_cls(**kwargs), self._rng.randint(1, 3)))
        return throws
