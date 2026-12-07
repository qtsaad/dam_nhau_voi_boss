"""Single-run game loop: dodge Boss projectiles, fight Boss, and pick event boosts."""

import random

from battlefield_event import BattlefieldEvent
from boss import Boss
from console_ui import ConsoleUI
from difficulty import Difficulty
from leaderboard import Leaderboard
from player import Player
from projectile import Projectile
from validator import Validator


class GameSession:
    """Manage one complete lane-dodging and boss-fighting session."""

    _HEAL_COST = 5
    _WEAPON_COST = 8
    _STREAK_THRESHOLD = 3
    _STREAK_STEP = 5
    _STREAK_CAP = 20
    _RESCUE_BASE_BONUS = 30
    _RESCUE_HP_MULTIPLIER = 10

    def __init__(
        self,
        player: Player,
        difficulty: Difficulty,
        leaderboard: Leaderboard,
        ui: ConsoleUI,
        boss: Boss | None = None,
        events: list[BattlefieldEvent] | None = None,
        rng: random.Random | None = None,
    ) -> None:
        """Initialize a game session with domain objects, events, and UI."""
        self._player = player
        self._difficulty = difficulty
        self._leaderboard = leaderboard
        self._ui = ui
        self._boss = boss if boss is not None else Boss(difficulty.boss_hp)
        self._events = list(events) if events else BattlefieldEvent.default_events()
        self._rng = rng if rng is not None else random.Random()
        self._turn = 0

    def run(self) -> None:
        """Execute turns until the Boss is defeated or the hero falls."""
        while self._player.is_alive and not self._boss.is_defeated:
            self._turn += 1
            self._ui.show_turn_status(self._player, self._boss.hp, self._boss.max_hp)
            if not self._run_dodge_and_combat():
                return
            if not self._player.is_alive or self._boss.is_defeated:
                break
            if self._turn % 2 == 0 and not self._run_battlefield_event():
                return
            self._player.climb_floor()

        self._finish_run()

    def _run_dodge_and_combat(self) -> bool:
        """Handle support purchases, the dodge-or-attack decision, and Boss hits."""
        throws = self._boss.throw_projectiles(self._difficulty.projectiles_per_floor)
        self._ui.show_incoming_projectiles(throws)
        allow_defuse = any(proj.can_defuse() for proj, _ in throws)

        while True:
            action = self._ui.prompt_dodge_action(allow_defuse)
            if action is None:
                return False
            if action == "h":
                self._buy_heal()
            elif action == "w":
                self._buy_weapon()
            else:
                break

        if action == "a":
            return self._resolve_player_attack(throws)

        if action == "g":
            defused = sum(1 for proj, _ in throws if proj.can_defuse())
            self._ui.show_message(f"Bạn đã gỡ thành công {defused} bom hẹn giờ!")
            remaining = [(p, lane) for p, lane in throws if not p.can_defuse()]
            hit_damage = self._compute_damage(remaining, self._player.lane)
        else:
            chosen_lane = self._player.move_to_lane(int(action))
            hit_damage = self._compute_damage(throws, chosen_lane)

        if hit_damage > 0:
            self._apply_hit(hit_damage, "Trúng đòn!")
            return True

        self._player.record_correct()
        pts, bonus = self.calculate_turn_points(self._difficulty.base_points, self._player.streak)
        self._player.add_score(pts)
        msg = f"Né thành công! +{pts} điểm"
        if bonus > 0:
            msg += f" (gồm +{bonus} thưởng chuỗi {self._player.streak}!)"
        self._ui.show_message(msg)
        return True

    def _resolve_player_attack(self, throws: list[tuple[Projectile, int]]) -> bool:
        """Deal weapon damage to Boss while remaining exposed at the center lane."""
        remaining_boss = self._boss.take_damage(self._player.attack_damage)
        self._player.add_score(self._difficulty.base_points)
        self._ui.show_message(
            f"Bạn chủ động tấn công Boss, gây {self._player.attack_damage} sát thương! "
            f"(Boss còn {remaining_boss}/{self._boss.max_hp} HP, +{self._difficulty.base_points} điểm)"
        )
        if self._boss.is_defeated:
            return True

        hit_damage = self._compute_damage(throws, self._player.lane)
        if hit_damage > 0:
            self._apply_hit(hit_damage, "Không kịp né khi đang tấn công!")
        return True

    def _apply_hit(self, damage: int, prefix: str) -> None:
        """Damage the player, break the streak, and report the hit."""
        self._player.take_damage(damage)
        self._player.record_wrong()
        self._ui.show_message(
            f"{prefix} Mất {damage} HP (còn {self._player.hp}/{self._player.max_hp} HP)."
        )

    @staticmethod
    def _compute_damage(throws: list[tuple[Projectile, int]], chosen_lane: int) -> int:
        """Sum polymorphic damage() for all projectiles hitting chosen_lane."""
        return sum(
            proj.damage() for proj, lane in throws if chosen_lane in proj.lanes_hit(lane)
        )

    def _buy_heal(self) -> None:
        """Spend points to restore 1 HP if damaged and affordable."""
        if self._player.hp >= self._player.max_hp:
            self._ui.show_message("Máu đã đầy, không cần hồi phục.")
            return
        self._purchase(
            self._HEAL_COST,
            lambda: self._player.heal(1),
            lambda hp: f"Đã hồi +1 HP (-{self._HEAL_COST} điểm). HP hiện tại: {hp}/{self._player.max_hp}.",
        )

    def _buy_weapon(self) -> None:
        """Spend points to permanently increase attack damage by 1."""
        self._purchase(
            self._WEAPON_COST,
            lambda: self._player.upgrade_weapon(1),
            lambda atk: f"Đã cường hóa vũ khí (-{self._WEAPON_COST} điểm). Sát thương hiện tại: {atk}.",
        )

    def _purchase(self, cost: int, action: object, format_msg: object) -> None:
        """Deduct cost, run action(), and display the formatted result or error."""
        try:
            self._player.spend_score(cost)
            self._ui.show_message(format_msg(action()))
        except ValueError as exc:
            self._ui.show_message(str(exc))

    def _run_battlefield_event(self) -> bool:
        """Pick a random battlefield event and apply the player's chosen reward."""
        event = self._rng.choice(self._events)
        choice = self._ui.prompt_event_choice(event)
        if choice is None:
            return False
        options = event.options
        selected = options[int(choice) - 1]
        try:
            self._apply_event_effect(str(selected["effect"]), int(selected["amount"]))
        except ValueError as exc:
            fallback = next((o for o in options if o["effect"] != "heal"), None)
            amount = int(fallback["amount"]) if fallback else 1
            effect = str(fallback["effect"]) if fallback else "upgrade_weapon"
            self._ui.show_message(f"{exc} Chuyển sang phần thưởng thay thế!")
            self._apply_event_effect(effect, amount)
        return True

    def _apply_event_effect(self, effect: str, amount: int) -> None:
        """Execute a dynamic event reward effect on the player."""
        handlers = {
            "heal": (
                self._player.heal,
                lambda hp: f"Bạn đã hồi phục +{amount} HP! (HP: {hp}/{self._player.max_hp})",
            ),
            "upgrade_weapon": (
                self._player.upgrade_weapon,
                lambda atk: f"Vũ khí được cường hóa +{amount} ATK! (Sát thương hiện tại: {atk})",
            ),
            "add_score": (
                self._player.add_score,
                lambda score: f"Bạn nhận được +{amount} điểm thưởng! (Tổng điểm: {score})",
            ),
        }
        fn, fmt = handlers[effect]
        self._ui.show_message(fmt(fn(amount)))

    @classmethod
    def streak_bonus(cls, streak: int) -> int:
        """Return streak bonus starting from 3 consecutive dodges, capped at 20."""
        count = Validator.require_int(streak, "streak", 0)
        if count < cls._STREAK_THRESHOLD:
            return 0
        raw = (count - cls._STREAK_THRESHOLD + 1) * cls._STREAK_STEP
        return min(raw, cls._STREAK_CAP)

    @classmethod
    def calculate_turn_points(cls, base_points: int, new_streak: int) -> tuple[int, int]:
        """Return (total_points, bonus_points) for a successful dodge."""
        base = Validator.require_int(base_points, "base_points", 1)
        bonus = cls.streak_bonus(new_streak)
        return base + bonus, bonus

    @classmethod
    def calculate_rescue_bonus(cls, remaining_hp: int) -> int:
        """Return the victory bonus based on remaining hero HP."""
        hp = Validator.require_int(remaining_hp, "remaining_hp", 0)
        return cls._RESCUE_BASE_BONUS + hp * cls._RESCUE_HP_MULTIPLIER

    def _finish_run(self) -> None:
        """Award rescue bonus on victory, save to leaderboard, and print summary."""
        if self._boss.is_defeated and self._player.is_alive:
            bonus = self.calculate_rescue_bonus(self._player.hp)
            self._player.add_score(bonus)
            result_label = "Chiến thắng"
            self._ui.show_message(
                f"\nCHÚC MỪNG {self._player.name}! Bạn đã hạ gục Boss và giải cứu Công Chúa! "
                f"(+{bonus} điểm thưởng HP)"
            )
        else:
            result_label = "Thất bại"
            self._ui.show_message(
                f"\n{self._player.name} đã kiệt sức tại tầng {self._player.current_floor}. "
                "Hãy thử lại nhé!"
            )

        rank = self._leaderboard.add_entry(
            player_name=self._player.name,
            score=self._player.score,
            correct_count=self._player.correct_count,
            best_streak=self._player.best_streak,
            difficulty_label=self._difficulty.label,
            result_label=result_label,
        )
        if self._leaderboard.save_warning:
            self._ui.show_message(f"[Cảnh báo] {self._leaderboard.save_warning}")
        self._ui.show_message(
            f"Tổng điểm: {self._player.score} | Chuỗi cao nhất: {self._player.best_streak}"
        )
        if rank > 0:
            self._ui.show_message(f"Bạn xếp hạng #{rank} trên Bảng xếp hạng Top 10!")
