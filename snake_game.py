import random
import time
import tkinter as tk


CELL = 20
COLS = 40
ROWS = 30
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Smooth Snake")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=BOARD_W,
            height=BOARD_H,
            bg="#101820",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.reset()
        self.root.bind("<KeyPress>", self.key_press)
        self.root.after(16, self.animate)

    def reset(self):
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.snake = [(10, 15), (9, 15), (8, 15), (7, 15)]
        self.previous_snake = list(self.snake)
        self.food = self.new_food()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.step_interval = 110
        self.last_step = 0
        self.move_progress = 1.0

        self.draw_background()
        self.draw()

    def new_food(self):
        occupied = set(self.snake)
        choices = [(x, y) for y in range(ROWS) for x in range(COLS) if (x, y) not in occupied]
        return random.choice(choices) if choices else None

    def key_press(self, event):
        key = event.keysym.lower()
        if key in ("r", "space") and self.game_over:
            self.reset()
            return
        if key == "p":
            self.paused = not self.paused
            return

        directions = {
            "up": (0, -1),
            "w": (0, -1),
            "down": (0, 1),
            "s": (0, 1),
            "left": (-1, 0),
            "a": (-1, 0),
            "right": (1, 0),
            "d": (1, 0),
        }
        wanted = directions.get(key)
        if wanted:
            opposite = (-self.direction[0], -self.direction[1])
            if wanted != opposite:
                self.next_direction = wanted

    def step(self):
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        hits_wall = not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS)
        hits_body = new_head in self.snake[:-1]
        if hits_wall or hits_body:
            self.game_over = True
            return

        self.previous_snake = list(self.snake)
        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            self.step_interval = max(55, 110 - self.score // 3)
            self.food = self.new_food()
        else:
            self.snake.pop()

        self.move_progress = 0.0

    def animate(self):
        if not hasattr(self, "_last_time"):
            self._last_time = time.perf_counter()

        current_time = time.perf_counter()
        elapsed = (current_time - self._last_time) * 1000
        self._last_time = current_time

        if not self.game_over and not self.paused:
            if not hasattr(self, "_step_time"):
                self._step_time = 0.0
            self._step_time += elapsed
            if self._step_time >= self.step_interval:
                self._step_time %= self.step_interval
                self.step()

            if self.move_progress < 1.0:
                self.move_progress = min(1.0, self._step_time / self.step_interval)
        self.draw()
        self.root.after(16, self.animate)

    def draw_background(self):
        self.canvas.delete("all")
        for y in range(ROWS):
            for x in range(COLS):
                color = "#152430" if (x + y) % 2 == 0 else "#14222d"
                self.canvas.create_rectangle(
                    x * CELL,
                    y * CELL,
                    (x + 1) * CELL,
                    (y + 1) * CELL,
                    fill=color,
                    outline="",
                )

    def draw(self):
        self.draw_background()

        if self.food:
            fx, fy = self.food
            cx = (fx + 0.5) * CELL
            cy = (fy + 0.5) * CELL
            pulse = 2 + int(2 * abs(time.perf_counter() * 3 % 1 - 0.5))
            self.canvas.create_oval(
                cx - 7 - pulse / 2,
                cy - 7 - pulse / 2,
                cx + 7 + pulse / 2,
                cy + 7 + pulse / 2,
                fill="#ff6b6b",
                outline="#ffd2d2",
                width=2,
            )

        progress = min(1.0, max(0.0, getattr(self, "move_progress", 1.0)))
        for index, (gx, gy) in enumerate(self.snake):
            if index == 0:
                old_gx, old_gy = self.previous_snake[0]
            elif index - 1 < len(self.previous_snake):
                old_gx, old_gy = self.previous_snake[index - 1]
            else:
                old_gx, old_gy = gx, gy

            x = old_gx + (gx - old_gx) * progress
            y = old_gy + (gy - old_gy) * progress
            cx = (x + 0.5) * CELL
            cy = (y + 0.5) * CELL

            if index == 0:
                color = "#a7f36b"
                outline = "#d6ffac"
            else:
                shade = max(120, 205 - index * 3)
                color = f"#{shade >> 1:02x}{shade:02x}{shade >> 2:02x}"
                outline = color

            radius = 8.5 if index else 9.5
            self.canvas.create_oval(
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius,
                fill=color,
                outline=outline,
                width=1,
            )

            if index == 0:
                eye_x = dx = self.direction[0] * 4
                eye_y = dy = self.direction[1] * 4
                perpendicular = (-dy, dx)
                for side in (-1, 1):
                    ex = cx + eye_x + perpendicular[0] * side
                    ey = cy + eye_y + perpendicular[1] * side
                    self.canvas.create_oval(ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5, fill="#101820")

        self.canvas.create_text(
            18,
            16,
            anchor="nw",
            text=f"SCORE  {self.score}",
            fill="#eaf4f4",
            font=("Segoe UI", 14, "bold"),
        )

        if self.paused and not self.game_over:
            self.canvas.create_rectangle(250, 235, 550, 365, fill="#101820", outline="#d6ffac", width=2)
            self.canvas.create_text(400, 300, text="PAUSED", fill="#d6ffac", font=("Segoe UI", 30, "bold"))

        if self.game_over:
            self.canvas.create_rectangle(220, 220, 580, 380, fill="#101820", outline="#ff6b6b", width=3)
            self.canvas.create_text(400, 260, text="GAME OVER", fill="#ff6b6b", font=("Segoe UI", 32, "bold"))
            self.canvas.create_text(400, 305, text=f"Final score: {self.score}", fill="#eaf4f4", font=("Segoe UI", 16))
            self.canvas.create_text(400, 345, text="Press R or Space to restart", fill="#a7f36b", font=("Segoe UI", 14))


if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
