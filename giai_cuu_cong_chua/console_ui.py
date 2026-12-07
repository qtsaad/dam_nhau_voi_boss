"""Console-based user interface using input() and print() only."""

from typing import Callable

from battlefield_event import BattlefieldEvent
from player import Player
from projectile import Projectile


class ConsoleUI:
    """Handle all terminal menus, prompts, and status displays."""

    _LINE = "=" * 62

    def show_banner(self) -> None:
        """Print the game title banner."""
        print()
        print(self._LINE)
        print("   ĐẤM NHAU VỚI BOSS 4FUN   ")
        print(self._LINE)

    def show_message(self, message: str) -> None:
        """Print a single status or warning message."""
        print(message)

    def show_main_menu(self) -> str:
        """Display the numbered main menu and return a validated choice ('1'..'4')."""
        print()
        print("--- MENU CHÍNH ---")
        print("1. Bắt đầu chơi mới")
        print("2. Bảng xếp hạng Top 10")
        print("3. Hướng dẫn chơi")
        print("4. Thoát")
        while True:
            try:
                choice = input("Chọn chức năng (1-4): ").strip()
            except EOFError:
                return "4"
            if choice in ("1", "2", "3", "4"):
                return choice
            print("Lựa chọn không hợp lệ. Vui lòng nhập số từ 1 đến 4.")

    def show_instructions(self) -> None:
        """Display clear how-to-play instructions for event visitors."""
        print()
        print(self._LINE)
        print("HƯỚNG DẪN CHƠI")
        print(self._LINE)
        print("1. Chọn tên người chơi và độ khó (Dễ / Trung bình / Khó).")
        print("2. Mỗi lượt, Boss ném đòn tấn công vào 3 làn (1, 2, 3):")
        print("   - Đá tảng: trúng 1 làn (sát thương 1 HP).")
        print("   - Cầu lửa: trúng làn mục tiêu và lan sang làn bên (sát thương 1 HP).")
        print("   - Bom hẹn giờ: nổ cả 3 làn (2 HP) — nhập 'g' để gỡ bom!")
        print("3. Mỗi lượt, bạn tự quyết định NÉ ĐÒN hoặc TẤN CÔNG Boss:")
        print("   - Chọn làn (1, 2, 3) hoặc 'g' để né/gỡ bom (không gây sát thương Boss).")
        print("   - Chọn 'a' để lao vào TẤN CÔNG Boss (gây sát thương theo ATK,")
        print("     nhưng không né đòn nên sẽ chịu sát thương nếu đòn Boss trúng bạn!).")
        print("   - Đôi khi Boss tấn công cả 3 làn khiến bạn chắc chắn mất máu nếu không gỡ bom.")
        print("   Chuỗi NÉ ĐÒN thành công liên tiếp từ 3 lần trở lên được thưởng thêm điểm (tối đa +20).")
        print("   (Tấn công Boss không tăng chuỗi, và chỉ làm đứt chuỗi nếu bạn bị trúng đòn.)")
        print("4. Hỗ trợ trả phí (trừ điểm trước khi né):")
        print("   - [h] Hồi phục +1 HP (-5 điểm)")
        print("   - [w] Nâng cấp vũ khí +1 Sát thương (-8 điểm)")
        print("5. Khi gặp sự kiện giữa trận, bạn được chọn miễn phí:")
        print("   hồi lại 1 HP đã mất hoặc nhận vũ khí tăng sát thương!")
        print("6. Hạ gục Boss để giải cứu Công Chúa và ghi danh Top 10!")
        print(self._LINE)

    def prompt_player_name(self, validator: Callable[[str], str]) -> str | None:
        """Prompt until a valid player name is entered, or return None on EOF."""
        while True:
            try:
                raw = input("Nhập tên anh hùng (1-25 ký tự): ")
            except EOFError:
                return None
            try:
                return validator(raw)
            except (TypeError, ValueError) as exc:
                print(f"Lỗi: {exc}")

    def prompt_difficulty(self, difficulties: dict[str, object]) -> str | None:
        """Prompt the user to choose a difficulty key, or return None on EOF."""
        preferred = [k for k in ("easy", "medium", "hard") if k in difficulties]
        ordered_keys = preferred + [k for k in difficulties if k not in preferred]
        print()
        print("Chọn độ khó:")
        for idx, key in enumerate(ordered_keys, start=1):
            cfg = difficulties[key]
            print(
                f"  {idx}. {cfg.label} "
                f"(Tháp {cfg.tower_height} tầng | {cfg.start_hp} HP | "
                f"{cfg.base_points} điểm gốc | Boss {cfg.boss_hp} HP)"
            )
        while True:
            try:
                choice = input(f"Nhập lựa chọn (1-{len(ordered_keys)}): ").strip()
            except EOFError:
                return None
            if choice.isdecimal():
                idx = int(choice)
                if 1 <= idx <= len(ordered_keys):
                    return ordered_keys[idx - 1]
            print("Lựa chọn độ khó không hợp lệ. Vui lòng thử lại.")

    def show_turn_status(self, player: Player, boss_hp: int, boss_max_hp: int) -> None:
        """Display hero, current lane indicator, and boss status at turn start."""
        lane_bar = "  ".join(
            f"[{n}: BẠN]" if n == player.lane else f"[ {n} ]"
            for n in (1, 2, 3)
        )
        print()
        print(self._LINE)
        print(
            f"TẦNG {player.current_floor}/{player.max_floor}  |  "
            f"Anh hùng: {player.name}  |  HP: {player.hp}/{player.max_hp}  |  "
            f"ATK: {player.attack_damage}  |  Điểm: {player.score}  |  Chuỗi: {player.streak}"
        )
        print(f"Vị trí: {lane_bar}  |  Boss HP: {boss_hp}/{boss_max_hp}")
        print(self._LINE)

    def show_incoming_projectiles(self, throws: list[tuple[Projectile, int]]) -> None:
        """Print the incoming Boss projectiles and the available actions."""
        print("CẢNH BÁO ĐÒN TẤN CÔNG TỪ BOSS:")
        for proj, lane in throws:
            print(f"  - {proj.describe(lane)}")
        print(
            "Hành động: [1/2/3] Né làn | [a] Tấn công Boss | "
            "[h] Hồi +1 HP (-5đ) | [w] Tăng +1 ATK (-8đ)"
        )

    def prompt_dodge_action(self, allow_defuse: bool) -> str | None:
        """Prompt for lane ('1'..'3'), 'a' (attack), 'g' (defuse), or support ('h', 'w')."""
        extra = ", 'g' gỡ bom" if allow_defuse else ""
        prompt = f"Chọn hành động (1, 2, 3{extra}, 'a' tấn công, h/w hỗ trợ): "
        valid = ("1", "2", "3", "a", "h", "w") + (("g",) if allow_defuse else ())
        while True:
            try:
                raw = input(prompt).strip().lower()
            except EOFError:
                return None
            if raw in valid:
                return raw
            print("Lệnh không hợp lệ. Vui lòng thử lại.")

    def prompt_event_choice(self, event: BattlefieldEvent | None = None) -> str | None:
        """Prompt player to choose a reward option from a battlefield event."""
        active = event if event is not None else BattlefieldEvent.default_events()[0]
        options = active.options
        valid = tuple(str(i) for i in range(1, len(options) + 1))
        print()
        print(f"--- SỰ KIỆN: {active.title.upper()} ---")
        print(active.prompt)
        for idx, opt in enumerate(options, start=1):
            print(f"  {idx}. {opt['label']}")
        while True:
            try:
                raw = input(f"Chọn phần thưởng (1-{len(options)}): ").strip()
            except EOFError:
                return None
            if raw in valid:
                return raw
            print(f"Vui lòng nhập từ 1 đến {len(options)}.")
