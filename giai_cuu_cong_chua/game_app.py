"""Top-level console application managing menus, data loading, and replay loops."""

from pathlib import Path

from battlefield_event import BattlefieldEvent
from boss import Boss
from console_ui import ConsoleUI
from difficulty import Difficulty
from game_session import GameSession
from json_storage import JsonStorage
from leaderboard import Leaderboard
from player import Player


class GameApp:
    """Coordinate the main menu, configuration loading, and game sessions."""

    def __init__(self, data_dir: Path | None = None, ui: ConsoleUI | None = None) -> None:
        """Initialize storage, difficulty presets, leaderboard, and UI."""
        resolved_dir = data_dir if data_dir is not None else Path(__file__).resolve().parent / "data"
        self._storage = JsonStorage(resolved_dir)
        self._ui = ui if ui is not None else ConsoleUI()
        self._difficulties, self._diff_warning = Difficulty.load_all(self._storage)
        self._boss_attacks, self._battlefield_events, self._event_warning = (
            BattlefieldEvent.load_from_storage(self._storage)
        )
        self._leaderboard = Leaderboard(self._storage)

    def run(self) -> None:
        """Run the main numbered menu loop until the user exits."""
        self._ui.show_banner()
        self._show_startup_warnings()

        while True:
            choice = self._ui.show_main_menu()
            if choice == "1":
                self._start_new_round()
            elif choice == "2":
                self._ui.show_message("\n" + self._leaderboard.format_table())
            elif choice == "3":
                self._ui.show_instructions()
            elif choice == "4":
                self._ui.show_message("Hẹn gặp lại ở sự kiện tiếp theo!")
                break

    def _show_startup_warnings(self) -> None:
        """Display any non-fatal JSON recovery warnings at startup."""
        for warning in (
            self._diff_warning,
            self._event_warning,
            self._leaderboard.load_warning,
        ):
            if warning:
                self._ui.show_message(f"[Cảnh báo] {warning}")

    def _start_new_round(self) -> None:
        """Collect player setup and run a lane-dodging boss battle session."""
        player_name = self._ui.prompt_player_name(Player.normalize_name)
        if player_name is None:
            return

        diff_key = self._ui.prompt_difficulty(self._difficulties)
        if diff_key is None:
            return

        difficulty = self._difficulties[diff_key]
        player = Player(
            name=player_name,
            start_hp=difficulty.start_hp,
            max_floor=difficulty.tower_height,
        )
        session = GameSession(
            player=player,
            difficulty=difficulty,
            leaderboard=self._leaderboard,
            ui=self._ui,
            boss=Boss(difficulty.boss_hp, attack_configs=self._boss_attacks),
            events=self._battlefield_events,
        )
        session.run()
