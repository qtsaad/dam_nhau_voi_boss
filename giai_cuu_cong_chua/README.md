# Giải Cứu Công Chúa — Né Đòn & Đấu Boss

Turn-based Python 3 (stdlib-only) console OOP game: dodge/defuse Boss projectiles across 3 lanes, attack the Boss, pick event rewards, and climb the Top-10 leaderboard.

## Usage
- **Requires**: Python 3.10+ (standard library only)
- **Run**: `python main.py`
- **Test**: `python tests/test_game.py`

## Structure
- `main.py` — entry point (`GameApp().run()`)
- `projectile.py` (`ABC`), `rock_projectile.py`, `fireball_projectile.py`, `bomb_projectile.py` — projectiles
- `player.py`, `boss.py`, `difficulty.py`, `battlefield_event.py`, `leaderboard.py`, `json_storage.py`, `validator.py` — core & services
- `console_ui.py`, `game_session.py`, `game_app.py` — UI & game loop
- `data/` — `levels.json`, `events.json`, `leaderboard.json`
- `tests/` — `test_game.py`
