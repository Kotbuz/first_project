import random
import tkinter as tk


class CatchGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Ловец звёзд")
        self.root.resizable(False, False)

        self.width = 480
        self.height = 600
        self.canvas = tk.Canvas(
            root, width=self.width, height=self.height, bg="#101322", highlightthickness=0
        )
        self.canvas.pack()

        self.keys: set[str] = set()
        root.bind("<KeyPress>", self._on_key_press)
        root.bind("<KeyRelease>", self._on_key_release)
        self.canvas.bind("<Button-1>", self._on_click)

        self.paddle_w = 96
        self.paddle_h = 16
        self.paddle_speed = 8

        self.score = 0
        self.lives = 3
        self.game_over = False
        self.items: list[dict] = []
        self.spawn_delay = 38
        self.tick = 0

        self.paddle = self.canvas.create_rectangle(
            0, 0, self.paddle_w, self.paddle_h, fill="#4cc9f0", outline=""
        )
        self.hud_text = self.canvas.create_text(
            16, 16, anchor="nw", fill="#ffffff", font=("Arial", 14, "bold")
        )
        self.overlay_id: int | None = None

        self._reset_game()
        self._loop()

    def _reset_game(self) -> None:
        for item in self.items:
            self.canvas.delete(item["id"])
        self.items.clear()

        if self.overlay_id is not None:
            self.canvas.delete(self.overlay_id)
            self.overlay_id = None

        self.score = 0
        self.lives = 3
        self.game_over = False
        self.tick = 0

        x0 = (self.width - self.paddle_w) / 2
        y0 = self.height - 46
        self.canvas.coords(self.paddle, x0, y0, x0 + self.paddle_w, y0 + self.paddle_h)
        self._update_hud()

    def _on_key_press(self, event: tk.Event) -> None:
        self.keys.add(event.keysym)
        if self.game_over and event.keysym in ("Return", "space"):
            self._reset_game()

    def _on_key_release(self, event: tk.Event) -> None:
        self.keys.discard(event.keysym)

    def _on_click(self, _event: tk.Event) -> None:
        if self.game_over:
            self._reset_game()

    def _update_hud(self) -> None:
        self.canvas.itemconfig(self.hud_text, text=f"Очки: {self.score}   Жизни: {self.lives}")

    def _spawn_item(self) -> None:
        is_bomb = random.random() < 0.28
        radius = 13 if is_bomb else 12
        x = random.randint(radius + 12, self.width - radius - 12)
        y = -radius * 2
        speed = random.uniform(3.2, 5.8) + min(self.score * 0.08, 3.5)

        if is_bomb:
            obj_id = self.canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius, fill="#ff4d6d", outline="#ffccd5"
            )
        else:
            obj_id = self.canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius, fill="#ffd166", outline="#fff3b0"
            )

        self.items.append({"id": obj_id, "is_bomb": is_bomb, "speed": speed})

    def _move_paddle(self) -> None:
        dx = 0
        if "Left" in self.keys or "a" in self.keys or "A" in self.keys:
            dx -= self.paddle_speed
        if "Right" in self.keys or "d" in self.keys or "D" in self.keys:
            dx += self.paddle_speed

        if dx == 0:
            return

        x0, y0, x1, y1 = self.canvas.coords(self.paddle)
        if x0 + dx < 0:
            dx = -x0
        elif x1 + dx > self.width:
            dx = self.width - x1

        self.canvas.move(self.paddle, dx, 0)

    def _update_items(self) -> None:
        px0, py0, px1, py1 = self.canvas.coords(self.paddle)
        remaining = []

        for item in self.items:
            self.canvas.move(item["id"], 0, item["speed"])
            ix0, iy0, ix1, iy1 = self.canvas.coords(item["id"])

            caught = ix1 >= px0 and ix0 <= px1 and iy1 >= py0 and iy0 <= py1
            if caught:
                self.canvas.delete(item["id"])
                if item["is_bomb"]:
                    self.lives -= 1
                else:
                    self.score += 1
                self._update_hud()
                if self.lives <= 0:
                    self._trigger_game_over()
                    return
                continue

            if iy0 > self.height:
                self.canvas.delete(item["id"])
                continue

            remaining.append(item)

        self.items = remaining

    def _trigger_game_over(self) -> None:
        self.game_over = True
        self.overlay_id = self.canvas.create_text(
            self.width / 2,
            self.height / 2,
            fill="#ffffff",
            justify="center",
            font=("Arial", 20, "bold"),
            text=f"Игра окончена\nСчёт: {self.score}\n\nКлик или Space для рестарта",
        )

    def _loop(self) -> None:
        if not self.game_over:
            self._move_paddle()
            self.tick += 1
            delay = max(16, self.spawn_delay - self.score // 4)
            if self.tick % delay == 0:
                self._spawn_item()
            self._update_items()

        self.root.after(16, self._loop)


if __name__ == "__main__":
    root = tk.Tk()
    CatchGame(root)
    root.mainloop()
