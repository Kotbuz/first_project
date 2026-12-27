import os
import random
import tkinter as tk


class CatchGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Ловец звёзд v2.0")
        self.root.resizable(False, False)

        self.width = 500
        self.height = 640
        self.canvas = tk.Canvas(
            root, width=self.width, height=self.height, bg="#0d1117", highlightthickness=0
        )
        self.canvas.pack()

        self.score_file = "highscore.txt"
        self.high_score = self._load_high_score()

        self.keys: set[str] = set()
        root.bind("<KeyPress>", self._on_key_press)
        root.bind("<KeyRelease>", self._on_key_release)
        self.canvas.bind("<Button-1>", self._on_click)

        self.paddle_w = 104
        self.paddle_h = 16
        self.paddle_speed = 9

        self.score = 0
        self.combo = 0
        self.lives = 3
        self.max_lives = 5
        self.magnet_timer = 0  # тики действия магнита

        self.state = "START"  # START, PLAYING, PAUSED, GAME_OVER
        self.items: list[dict] = []
        self.floating_texts: list[dict] = []
        self.tick = 0

        self.paddle = self.canvas.create_rectangle(
            0, 0, self.paddle_w, self.paddle_h, fill="#4cc9f0", outline="#ffffff", width=1
        )
        self.hud_text = self.canvas.create_text(
            16, 16, anchor="nw", fill="#ffffff", font=("Arial", 13, "bold")
        )
        self.status_text = self.canvas.create_text(
            self.width - 16, 16, anchor="ne", fill="#ffd166", font=("Arial", 13, "bold")
        )
        self.overlay_id: int | None = None

        self._setup_board()
        self._show_overlay("ЛОВЕЦ ЗВЁЗД\n\n← → или A D — движение\nP — пауза\n\nНажми SPACE или кликни")
        self._loop()

    def _load_high_score(self) -> int:
        if os.path.exists(self.score_file):
            try:
                with open(self.score_file, "r", encoding="utf-8") as f:
                    return int(f.read().strip())
            except ValueError:
                return 0
        return 0

    def _save_high_score(self) -> None:
        if self.score > self.high_score:
            self.high_score = self.score
            with open(self.score_file, "w", encoding="utf-8") as f:
                f.write(str(self.high_score))

    def _setup_board(self) -> None:
        for item in self.items:
            self.canvas.delete(item["id"])
        self.items.clear()

        for ft in self.floating_texts:
            self.canvas.delete(ft["id"])
        self.floating_texts.clear()

        self.score = 0
        self.combo = 0
        self.lives = 3
        self.magnet_timer = 0
        self.tick = 0

        x0 = (self.width - self.paddle_w) / 2
        y0 = self.height - 48
        self.canvas.coords(self.paddle, x0, y0, x0 + self.paddle_w, y0 + self.paddle_h)
        self.canvas.itemconfig(self.paddle, fill="#4cc9f0")
        self._update_hud()

    def _show_overlay(self, text: str) -> None:
        self._clear_overlay()
        self.overlay_id = self.canvas.create_text(
            self.width / 2,
            self.height / 2,
            fill="#ffffff",
            justify="center",
            font=("Arial", 18, "bold"),
            text=text,
        )

    def _clear_overlay(self) -> None:
        if self.overlay_id is not None:
            self.canvas.delete(self.overlay_id)
            self.overlay_id = None

    def _start_game(self) -> None:
        self._clear_overlay()
        self._setup_board()
        self.state = "PLAYING"

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        self.keys.add(key)

        if self.state in ("START", "GAME_OVER") and key in ("return", "space"):
            self._start_game()
        elif key == "p":
            if self.state == "PLAYING":
                self.state = "PAUSED"
                self._show_overlay("ПАУЗА\n\nНажми P для продолжения")
            elif self.state == "PAUSED":
                self.state = "PLAYING"
                self._clear_overlay()

    def _on_key_release(self, event: tk.Event) -> None:
        self.keys.discard(event.keysym.lower())

    def _on_click(self, _event: tk.Event) -> None:
        if self.state in ("START", "GAME_OVER"):
            self._start_game()

    def _update_hud(self) -> None:
        hearts = "♥" * self.lives + "♡" * (self.max_lives - self.lives)
        self.canvas.itemconfig(
            self.hud_text,
            text=f"Очки: {self.score}  (Рекорд: {self.high_score})\nЖизни: {hearts}",
        )
        combo_str = f"Комбо: x{1 + self.combo // 5}" if self.combo >= 5 else ""
        magnet_str = f" | Магнит: {self.magnet_timer // 60 + 1}с" if self.magnet_timer > 0 else ""
        self.canvas.itemconfig(self.status_text, text=f"{combo_str}{magnet_str}")

    def _spawn_floating_text(self, x: float, y: float, text: str, color: str) -> None:
        tid = self.canvas.create_text(x, y, text=text, fill=color, font=("Arial", 12, "bold"))
        self.floating_texts.append({"id": tid, "life": 28})

    def _spawn_item(self) -> None:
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

        x = random.randint(radius + 14, self.width - radius - 14)
        y = -radius * 2
        speed = random.uniform(3.5, 6.0) + min(self.score * 0.04, 4.0)

        obj_id = self.canvas.create_oval(
            x - radius, y - radius, x + radius, y + radius, fill=fill, outline=outline, width=2
        )
        self.items.append({"id": obj_id, "kind": kind, "speed": speed})

    def _move_paddle(self) -> None:
        dx = 0
        if "left" in self.keys or "a" in self.keys:
            dx -= self.paddle_speed
        if "right" in self.keys or "d" in self.keys:
            dx += self.paddle_speed

        if dx == 0:
            return

        x0, _, x1, _ = self.canvas.coords(self.paddle)
        if x0 + dx < 0:
            dx = -x0
        elif x1 + dx > self.width:
            dx = self.width - x1

        self.canvas.move(self.paddle, dx, 0)

    def _update_items(self) -> None:
        px0, py0, px1, py1 = self.canvas.coords(self.paddle)
        paddle_cx = (px0 + px1) / 2
        remaining = []

        for item in self.items:
            ix0, iy0, ix1, iy1 = self.canvas.coords(item["id"])
            item_cx = (ix0 + ix1) / 2

            # Эффект магнита для полезных предметов
            dx = 0.0
            if self.magnet_timer > 0 and item["kind"] != "bomb":
                diff = paddle_cx - item_cx
                dx = max(-6.5, min(6.5, diff * 0.08))

            self.canvas.move(item["id"], dx, item["speed"])
            ix0, iy0, ix1, iy1 = self.canvas.coords(item["id"])

            caught = ix1 >= px0 and ix0 <= px1 and iy1 >= py0 and iy0 <= py1
            if caught:
                self.canvas.delete(item["id"])
                self._handle_catch(item["kind"], (ix0 + ix1) / 2, py0)
                if self.lives <= 0:
                    self._trigger_game_over()
                    return
                continue

            if iy0 > self.height:
                self.canvas.delete(item["id"])
                if item["kind"] in ("star", "super_star") and self.combo > 0:
                    self.combo = 0
                    self._update_hud()
                continue

            remaining.append(item)

        self.items = remaining

    def _handle_catch(self, kind: str, x: float, y: float) -> None:
        mult = 1 + self.combo // 5

        if kind == "bomb":
            self.lives -= 1
            self.combo = 0
            self._spawn_floating_text(x, y - 10, "-1 ♥", "#ff4d6d")
        elif kind == "star":
            pts = 1 * mult
            self.score += pts
            self.combo += 1
            self._spawn_floating_text(x, y - 10, f"+{pts}", "#ffd166")
        elif kind == "super_star":
            pts = 5 * mult
            self.score += pts
            self.combo += 1
            self._spawn_floating_text(x, y - 10, f"+{pts}!", "#c77dff")
        elif kind == "heart":
            if self.lives < self.max_lives:
                self.lives += 1
                self._spawn_floating_text(x, y - 10, "+1 ♥", "#06d6a0")
            else:
                self.score += 3
                self._spawn_floating_text(x, y - 10, "+3", "#06d6a0")
        elif kind == "magnet":
            self.magnet_timer = 300  # ~5 секунд при 60 FPS
            self.canvas.itemconfig(self.paddle, fill="#3a86ff")
            self._spawn_floating_text(x, y - 10, "МАГНИТ!", "#3a86ff")

        self._save_high_score()
        self._update_hud()

    def _update_floating_texts(self) -> None:
        alive = []
        for ft in self.floating_texts:
            self.canvas.move(ft["id"], 0, -1.2)
            ft["life"] -= 1
            if ft["life"] <= 0:
                self.canvas.delete(ft["id"])
            else:
                alive.append(ft)
        self.floating_texts = alive

    def _trigger_game_over(self) -> None:
        self.state = "GAME_OVER"
        self._save_high_score()
        self._show_overlay(
            f"ИГРА ОКОНЧЕНА\n\nСчёт: {self.score}\nРекорд: {self.high_score}\n\nНажми SPACE или кликни"
        )

        def _loop(self) -> None:
        if self.state == "PLAYING":
            self._move_paddle()
            self.tick += 1

            if self.magnet_timer > 0:
                self.magnet_timer -= 1
                if self.magnet_timer == 0:
                    self.canvas.itemconfig(self.paddle, fill="#4cc9f0")
            if self.tick % 15 == 0:
                self._update_hud()

            delay = max(14, 34 - self.score // 8)
            if self.tick % delay == 0:
                self._spawn_item()

            self._update_items()
            self._update_floating_texts()

        self.root.after(16, self._loop)


if __name__ == "__main__":
    root = tk.Tk()
    CatchGame(root)
    root.mainloop()
