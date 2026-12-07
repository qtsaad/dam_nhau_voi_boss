"""Persistent top-10 leaderboard stored in data/leaderboard.json."""

from datetime import datetime

from json_storage import JsonStorage
from validator import Validator


class Leaderboard:
    """Manage top-10 player scores with persistent JSON storage."""

    _FILENAME = "leaderboard.json"
    _MAX_ENTRIES = 10

    def __init__(self, storage: JsonStorage) -> None:
        """Load existing leaderboard entries or start empty on absence/corruption."""
        self._storage = storage
        self._entries: list[dict[str, str | int]] = []
        self._load_warning: str | None = None
        self._save_warning: str | None = None
        self._load()

    @property
    def entries(self) -> list[dict[str, str | int]]:
        """Return a shallow copy of the sorted leaderboard entries."""
        return [dict(item) for item in self._entries]

    @property
    def load_warning(self) -> str | None:
        """Return a Vietnamese warning if the leaderboard file was corrupted."""
        return self._load_warning

    @property
    def save_warning(self) -> str | None:
        """Return a Vietnamese warning if the last save failed."""
        return self._save_warning

    def _load(self) -> None:
        """Load and validate entries from leaderboard.json."""
        data, warning = self._storage.load_json_with_backup(self._FILENAME)
        self._load_warning = warning
        if data is None:
            return
        if not hasattr(data, "items") or "entries" not in data:
            self._load_warning = "Dữ liệu bảng xếp hạng không hợp lệ, đã khởi tạo danh sách trống."
            return
        raw_entries = data["entries"]
        if not hasattr(raw_entries, "__iter__") or hasattr(raw_entries, "casefold"):
            self._load_warning = "Dữ liệu bảng xếp hạng không hợp lệ, đã khởi tạo danh sách trống."
            return
        valid: list[dict[str, str | int]] = []
        for item in raw_entries:
            if not hasattr(item, "items"):
                continue
            try:
                name = str(item["name"]).strip()
                score = int(item["score"])
                correct_count = int(item["correct_count"])
                best_streak = int(item.get("best_streak", 0))
                difficulty = str(item.get("difficulty", ""))
                result = str(item.get("result", ""))
                timestamp = str(item.get("timestamp", ""))
                if not name or score < 0 or correct_count < 0:
                    continue
                valid.append(
                    {
                        "name": name,
                        "score": score,
                        "correct_count": correct_count,
                        "best_streak": best_streak,
                        "difficulty": difficulty,
                        "result": result,
                        "timestamp": timestamp,
                    }
                )
            except (KeyError, TypeError, ValueError):
                continue
        self._entries = self._sort_and_trim(valid)

    @classmethod
    def _sort_and_trim(
        cls, items: list[dict[str, str | int]]
    ) -> list[dict[str, str | int]]:
        """Sort by score desc, correct_count desc, earlier timestamp, and keep top 10."""
        sorted_items = sorted(
            items,
            key=lambda x: (-int(x["score"]), -int(x["correct_count"]), str(x["timestamp"])),
        )
        return sorted_items[: cls._MAX_ENTRIES]

    def add_entry(
        self,
        player_name: str,
        score: int,
        correct_count: int,
        best_streak: int,
        difficulty_label: str,
        result_label: str,
    ) -> int:
        """Add a run result, persist top 10, and return 1-based rank (0 if outside top 10)."""
        new_entry: dict[str, str | int] = {
            "name": Validator.require_text(player_name, "Player name"),
            "score": Validator.require_int(score, "score", 0),
            "correct_count": Validator.require_int(correct_count, "correct_count", 0),
            "best_streak": Validator.require_int(best_streak, "best_streak", 0),
            "difficulty": Validator.require_text(difficulty_label, "difficulty_label"),
            "result": Validator.require_text(result_label, "result_label"),
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }
        self._entries = self._sort_and_trim(self._entries + [new_entry])
        try:
            self._storage.save_json(self._FILENAME, {"entries": self._entries})
            self._save_warning = None
        except OSError:
            self._save_warning = (
                "Không thể lưu bảng xếp hạng (tệp bị khóa hoặc không có quyền ghi). "
                "Điểm chỉ được giữ trong phiên này."
            )
        return next((idx for idx, item in enumerate(self._entries, 1) if item is new_entry), 0)

    def format_table(self) -> str:
        """Format the top-10 leaderboard as an aligned Vietnamese text table."""
        if not self._entries:
            return "Bảng xếp hạng hiện chưa có dữ liệu. Hãy là người đầu tiên chinh phục tháp!"
        header = (
            f"{'Hạng':<5} {'Người chơi':<20} {'Điểm':>6} {'Đúng':>5} "
            f"{'Chuỗi':>6} {'Độ khó':<11} {'Kết quả':<11}"
        )
        sep = "-" * len(header)
        rows = [header, sep]
        for idx, item in enumerate(self._entries, start=1):
            name = str(item["name"])[:20]
            rows.append(
                f"{idx:<5} {name:<20} {int(item['score']):>6} "
                f"{int(item['correct_count']):>5} {int(item['best_streak']):>6} "
                f"{str(item['difficulty']):<11} {str(item['result']):<11}"
            )
        return "\n".join(rows)
