"""Player state and validated mutators for a tower run."""

from validator import Validator


class Player:
    """Represent the hero climbing the tower."""

    _MAX_NAME_LENGTH = 25

    def __init__(self, name: str, start_hp: int, max_floor: int) -> None:
        """Initialize a player with validated name, starting HP, and tower height."""
        self.name = name
        self._hp = Validator.require_int(start_hp, "start_hp", 1)
        self._max_hp = self._hp
        self._attack_damage = 1
        self._score = 0
        self._streak = 0
        self._best_streak = 0
        self._correct_count = 0
        self._lane = 2
        self._current_floor = 1
        self._max_floor = Validator.require_int(max_floor, "max_floor", 1)

    @classmethod
    def normalize_name(cls, value: str) -> str:
        """Return a cleaned name (1 to 25 characters) or raise TypeError/ValueError."""
        if not hasattr(value, "casefold"):
            raise TypeError("Tên phải là chuỗi ký tự")
        cleaned = " ".join(value.strip().split())
        if not cleaned:
            raise ValueError("Tên người chơi không được để trống.")
        if len(cleaned) > cls._MAX_NAME_LENGTH:
            raise ValueError(f"Tên người chơi tối đa {cls._MAX_NAME_LENGTH} ký tự.")
        return cleaned

    @property
    def name(self) -> str:
        """Return the player's name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Validate and set the player's name."""
        self._name = self.normalize_name(value)

    @property
    def hp(self) -> int:
        """Return current HP."""
        return self._hp

    @property
    def max_hp(self) -> int:
        """Return maximum starting HP."""
        return self._max_hp

    @property
    def attack_damage(self) -> int:
        """Return current attack damage dealt to the boss."""
        return self._attack_damage

    @property
    def score(self) -> int:
        """Return current score."""
        return self._score

    @property
    def streak(self) -> int:
        """Return current consecutive dodge streak."""
        return self._streak

    @property
    def best_streak(self) -> int:
        """Return highest streak achieved during this run."""
        return self._best_streak

    @property
    def correct_count(self) -> int:
        """Return total number of successful dodges."""
        return self._correct_count

    @property
    def lane(self) -> int:
        """Return the hero's current lane (1..3)."""
        return self._lane

    @property
    def current_floor(self) -> int:
        """Return the floor the hero is currently standing on (1-based)."""
        return self._current_floor

    @property
    def max_floor(self) -> int:
        """Return the top floor number of the tower."""
        return self._max_floor

    @property
    def is_alive(self) -> bool:
        """Return True if the hero still has HP remaining."""
        return self._hp > 0

    def take_damage(self, amount: int) -> int:
        """Reduce HP by amount (clamped to 0) and return remaining HP."""
        self._hp = max(0, self._hp - Validator.require_int(amount, "Damage amount", 0))
        return self._hp

    def heal(self, amount: int = 1) -> int:
        """Restore HP up to max_hp and return updated HP."""
        points = Validator.require_int(amount, "Heal amount", 1)
        if self._hp >= self._max_hp:
            raise ValueError("Máu đã đầy, không thể hồi thêm.")
        self._hp = min(self._max_hp, self._hp + points)
        return self._hp

    def upgrade_weapon(self, bonus: int = 1) -> int:
        """Increase weapon attack damage and return new damage."""
        self._attack_damage += Validator.require_int(bonus, "Weapon bonus", 1)
        return self._attack_damage

    def add_score(self, points: int) -> int:
        """Add non-negative points to the player's score."""
        self._score += Validator.require_int(points, "Points", 0)
        return self._score

    def spend_score(self, cost: int) -> int:
        """Spend points for a help option; raise ValueError if unaffordable."""
        amount = Validator.require_int(cost, "Cost", 0)
        if amount > self._score:
            raise ValueError(
                f"Không đủ điểm! Cần {amount} điểm nhưng bạn chỉ có {self._score} điểm."
            )
        self._score -= amount
        return self._score

    def record_correct(self) -> None:
        """Increment correct_count and streak, updating best_streak."""
        self._correct_count += 1
        self._streak += 1
        self._best_streak = max(self._best_streak, self._streak)

    def record_wrong(self) -> None:
        """Reset current streak to zero."""
        self._streak = 0

    def move_to_lane(self, lane: int) -> int:
        """Move the hero to a validated lane (1..3) and return the new lane."""
        number = Validator.require_int(lane, "Lane", 1)
        if number > 3:
            raise ValueError("Lane must be between 1 and 3.")
        self._lane = number
        return self._lane

    def climb_floor(self) -> int:
        """Advance the hero up one floor, capped at max_floor."""
        if self._current_floor < self._max_floor:
            self._current_floor += 1
        return self._current_floor
