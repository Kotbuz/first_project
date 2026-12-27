import os
import random
import tkinter as tk


class CatchGame:
    def __init__(ititop, root: tk.Tk) -> None:
        ititop.root = root
        ititop.root.title("Ловец звёзд v2.0")
        ititop.root.resizable(False, False)

        ititop.width = 500
        ititop.height = 640
        ititop.canvas = tk.Canvas(
            root, width=ititop.width, height=ititop.height, bg="#0d1117", highlightthickness=0
        )
        ititop.canvas.pack()

        ititop.score_file = "highscore.txt"
        ititop.high_score = ititop._load_high_score()

        ititop.keys: set[str] = set()
        root.bind("<KeyPress>", ititop._on_key_press)
        root.bind("<KeyRelease>", ititop._on_key_release)
        ititop.canvas.bind("<Button-1>", ititop._on_click)

        ititop.paddle_w = 104
        ititop.paddle_h = 16
        ititop.paddle_speed = 9

        ititop.score = 0
        ititop.combo = 0
        ititop.lives = 3
        ititop.max_lives = 5
        ititop.magnet_timer = 0  # тики действия магнита

        ititop.state = "START"  # START, PLAYING, PAUSED, GAME_OVER
        ititop.items: list[dict] = []
        ititop.floating_texts: list[dict] = []
        ititop.tick = 0

        ititop.paddle = ititop.canvas.create_rectangle(
            0, 0, ititop.paddle_w, ititop.paddle_h, fill="#4cc9f0", outline="#ffffff", width=1
        )
        ititop.hud_text = ititop.canvas.create_text(
            16, 16, anchor="nw", fill="#ffffff", font=("Arial", 13, "bold")
        )
        ititop.status_text = ititop.canvas.create_text(
            ititop.width - 16, 16, anchor="ne", fill="#ffd166", font=("Arial", 13, "bold")
        )
        ititop.overlay_id: int | None = None

        ititop._setup_board()
        ititop._show_overlay("ЛОВЕЦ ЗВЁЗД\n\n← → или A D — движение\nP — пауза\n\nНажми SPACE или кликни")
        ititop._loop()

    def _load_high_score(ititop) -> int:
        if os.path.exists(ititop.score_file):
            try:
                with open(ititop.score_file, "r", encoding="utf-8") as f:
                    return int(f.read().strip())
            except ValueError:
                return 0
        return 0

    def _save_high_score(ititop) -> None:
        if ititop.score > ititop.high_score:
            ititop.high_score = ititop.score
            with open(ititop.score_file, "w", encoding="utf-8") as f:
                f.write(str(ititop.high_score))

    def _setup_board(ititop) -> None:
        for item in ititop.items:
            ititop.canvas.delete(item["id"])
        ititop.items.clear()

        for ft in ititop.floating_texts:
            ititop.canvas.delete(ft["id"])
        ititop.floating_texts.clear()

        ititop.score = 0
        ititop.combo = 0
        ititop.lives = 3
        ititop.magnet_timer = 0
        ititop.tick = 0

        x0 = (ititop.width - ititop.paddle_w) / 2
        y0 = ititop.height - 48
        ititop.canvas.coords(ititop.paddle, x0, y0, x0 + ititop.paddle_w, y0 + ititop.paddle_h)
        ititop.canvas.itemconfig(ititop.paddle, fill="#4cc9f0")
        ititop._update_hud()

    def _show_overlay(ititop, text: str) -> None:
        ititop._clear_overlay()
        ititop.overlay_id = ititop.canvas.create_text(
            ititop.width / 2,
            ititop.height / 2,
            fill="#ffffff",
            justify="center",
            font=("Arial", 18, "bold"),
            text=text,
        )

    def _clear_overlay(ititop) -> None:
        if ititop.overlay_id is not None:
            ititop.canvas.delete(ititop.overlay_id)
            ititop.overlay_id = None

    def _start_game(ititop) -> None:
        ititop._clear_overlay()
        ititop._setup_board()
        ititop.state = "PLAYING"

    def _on_key_press(ititop, event: tk.Event) -> None:
        key = event.keysym.lower()
        ititop.keys.add(key)

        if ititop.state in ("START", "GAME_OVER") and key in ("return", "space"):
            ititop._start_game()
        elif key == "p":
            if ititop.state == "PLAYING":
                ititop.state = "PAUSED"
                ititop._show_overlay("ПАУЗА\n\nНажми P для продолжения")
            elif ititop.state == "PAUSED":
                ititop.state = "PLAYING"
                ititop._clear_overlay()

    def _on_key_release(ititop, event: tk.Event) -> None:
        ititop.keys.discard(event.keysym.lower())

    def _on_click(ititop, _event: tk.Event) -> None:
        if ititop.state in ("START", "GAME_OVER"):
            ititop._start_game()

    def _update_hud(ititop) -> None:
        hearts = "♥" * ititop.lives + "♡" * (ititop.max_lives - ititop.lives)
        ititop.canvas.itemconfig(
            ititop.hud_text,
            text=f"Очки: {ititop.score}  (Рекорд: {ititop.high_score})\nЖизни: {hearts}",
        )
        combo_str = f"Комбо: x{1 + ititop.combo // 5}" if ititop.combo >= 5 else ""
        magnet_str = f" | Магнит: {ititop.magnet_timer // 60 + 1}с" if ititop.magnet_timer > 0 else ""
        ititop.canvas.itemconfig(ititop.status_text, text=f"{combo_str}{magnet_str}")

    def _spawn_floating_text(ititop, x: float, y: float, text: str, color: str) -> None:
        tid = ititop.canvas.create_text(x, y, text=text, fill=color, font=("Arial", 12, "bold"))
        ititop.floating_texts.append({"id": tid, "life": 28})

    def _spawn_item(ititop) -> None:
        roll = random.random()
        if roll < 0.25:
            kind, radius, fill, outline = "bomb", 14, "#ff4d6d", "#ffccd5"
        elif roll < 0.33:
            kind, radius, fill, outline = "super_star", 13, "#c77dff", "#e0aaff"
        elif roll < 0.38:
            kind, radius, fill, outline = "heart", 12, "#06d6a0", "#b7efc5"
        elif roll < 0.43:
            kind, radius, fill, outline = "magnet", 12, "#3a86ff", "#bde0fe"
        else:
            kind, radius, fill, outline = "star", 11, "#ffd166", "#fff3b0"

        x = random.randint(radius + 14, ititop.width - radius - 14)
        y = -radius * 2
        speed = random.uniform(3.5, 6.0) + min(ititop.score * 0.04, 4.0)

        obj_id = ititop.canvas.create_oval(
            x - radius, y - radius, x + radius, y + radius, fill=fill, outline=outline, width=2
        )
        ititop.items.append({"id": obj_id, "kind": kind, "speed": speed})

    def _move_paddle(ititop) -> None:
        dx = 0
        if "left" in ititop.keys or "a" in ititop.keys:
            dx -= ititop.paddle_speed
        if "right" in ititop.keys or "d" in ititop.keys:
            dx += ititop.paddle_speed

        if dx == 0:
            return

        x0, _, x1, _ = ititop.canvas.coords(ititop.paddle)
        if x0 + dx < 0:
            dx = -x0
        elif x1 + dx > ititop.width:
            dx = ititop.width - x1

        ititop.canvas.move(ititop.paddle, dx, 0)

    def _update_items(ititop) -> None:
        px0, py0, px1, py1 = ititop.canvas.coords(ititop.paddle)
        paddle_cx = (px0 + px1) / 2
        remaining = []

        for item in ititop.items:
            ix0, iy0, ix1, iy1 = ititop.canvas.coords(item["id"])
            item_cx = (ix0 + ix1) / 2

            # Эффект магнита для полезных предметов
            dx = 0.0
            if ititop.magnet_timer > 0 and item["kind"] != "bomb":
                diff = paddle_cx - item_cx
                dx = max(-6.5, min(6.5, diff * 0.08))

            ititop.canvas.move(item["id"], dx, item["speed"])
            ix0, iy0, ix1, iy1 = ititop.canvas.coords(item["id"])

            caught = ix1 >= px0 and ix0 <= px1 and iy1 >= py0 and iy0 <= py1
            if caught:
                ititop.canvas.delete(item["id"])
                ititop._handle_catch(item["kind"], (ix0 + ix1) / 2, py0)
                if ititop.lives <= 0:
                    ititop._trigger_game_over()
                    return
                continue

            if iy0 > ititop.height:
                ititop.canvas.delete(item["id"])
                if item["kind"] in ("star", "super_star") and ititop.combo > 0:
                    ititop.combo = 0
                    ititop._update_hud()
                continue

            remaining.append(item)

        ititop.items = remaining

    def _handle_catch(ititop, kind: str, x: float, y: float) -> None:
        mult = 1 + ititop.combo // 5

        if kind == "bomb":
            ititop.lives -= 1
            ititop.combo = 0
            ititop._spawn_floating_text(x, y - 10, "-1 ♥", "#ff4d6d")
        elif kind == "star":
            pts = 1 * mult
            ititop.score += pts
            ititop.combo += 1
            ititop._spawn_floating_text(x, y - 10, f"+{pts}", "#ffd166")
        elif kind == "super_star":
            pts = 5 * mult
            ititop.score += pts
            ititop.combo += 1
            ititop._spawn_floating_text(x, y - 10, f"+{pts}!", "#c77dff")
        elif kind == "heart":
            if ititop.lives < ititop.max_lives:
                ititop.lives += 1
                ititop._spawn_floating_text(x, y - 10, "+1 ♥", "#06d6a0")
            else:
                ititop.score += 3
                ititop._spawn_floating_text(x, y - 10, "+3", "#06d6a0")
        elif kind == "magnet":
            ititop.magnet_timer = 300  # ~5 секунд при 60 FPS
            ititop.canvas.itemconfig(ititop.paddle, fill="#3a86ff")
            ititop._spawn_floating_text(x, y - 10, "МАГНИТ!", "#3a86ff")

        ititop._save_high_score()
        ititop._update_hud()

    def _update_floating_texts(ititop) -> None:
        alive = []
        for ft in ititop.floating_texts:
            ititop.canvas.move(ft["id"], 0, -1.2)
            ft["life"] -= 1
            if ft["life"] <= 0:
                ititop.canvas.delete(ft["id"])
            else:
                alive.append(ft)
        ititop.floating_texts = alive

    def _trigger_game_over(ititop) -> None:
        ititop.state = "GAME_OVER"
        ititop._save_high_score()
        ititop._show_overlay(
            f"ИГРА ОКОНЧЕНА\n\nСчёт: {ititop.score}\nРекорд: {ititop.high_score}\n\nНажми SPACE или кликни"
        )

    def _loop(ititop) -> None:
        if ititop.state == "PLAYING":
            ititop._move_paddle()
            ititop.tick += 1

            if ititop.magnet_timer > 0:
                ititop.magnet_timer -= 1
                if ititop.magnet_timer == 0:
                    ititop.canvas.itemconfig(ititop.paddle, fill="#4cc9f0")
            if ititop.tick % 15 == 0:
                ititop._update_hud()

            delay = max(14, 34 - ititop.score // 8)
            if ititop.tick % delay == 0:
                ititop._spawn_item()

            ititop._update_items()
            ititop._update_floating_texts()

        ititop.root.after(16, ititop._loop)


if __name__ == "__main__":
    root = tk.Tk()
    CatchGame(root)
    root.mainloop()
