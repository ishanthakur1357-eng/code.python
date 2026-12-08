import math
import random
import time
import tkinter as tk


WIDTH = 480
HEIGHT = 720
GROUND_Y = 642
BIRD_X = 142
BIRD_RADIUS = 16
PIPE_WIDTH = 76
PIPE_GAP = 178
PIPE_SPACING = 278
GRAVITY = 1500
FLAP_SPEED = -440

SKY_TOP = (91, 190, 235)
SKY_BOTTOM = (201, 239, 239)


def blend_color(start, end, amount):
    channels = [
        round(first + (last - first) * amount)
        for first, last in zip(start, end)
    ]
    return "#" + "".join(f"{channel:02x}" for channel in channels)


def rotate_point(x, y, center_x, center_y, angle):
    cosine = math.cos(angle)
    sine = math.sin(angle)
    offset_x = x - center_x
    offset_y = y - center_y
    return (
        center_x + offset_x * cosine - offset_y * sine,
        center_y + offset_x * sine + offset_y * cosine,
    )


class FlappyBird:
    def __init__(self, root):
        self.root = root
        self.root.title("Flappy Bird")
        self.root.resizable(False, False)
        self.root.configure(bg="#18354b")

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg="#75c5e7",
            highlightthickness=0,
            takefocus=True,
        )
        self.canvas.pack()

        self.random = random.Random()
        self.best_score = 0
        self.clouds = [
            (self.random.randrange(-30, WIDTH + 30), self.random.randrange(75, 300),
             self.random.uniform(0.7, 1.15), self.random.uniform(7, 15))
            for _ in range(7)
        ]
        self.stars = [
            (self.random.randrange(WIDTH), self.random.randrange(35, 430),
             self.random.choice((1, 1, 2)))
            for _ in range(24)
        ]

        self.reset()
        self.root.bind("<KeyPress>", self.on_key)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Enter>", lambda _event: self.canvas.focus_set())
        self.last_frame = time.perf_counter()
        self.root.after(16, self.animate)

    def reset(self):
        self.state = "ready"
        self.score = 0
        self.bird_y = 292.0
        self.bird_velocity = 0.0
        self.bird_angle = 0.0
        self.pipes = []
        self.ground_offset = 0.0
        self.elapsed = 0.0
        self.draw()

    def start_game(self):
        self.state = "playing"
        self.bird_velocity = FLAP_SPEED
        self.pipes = [self.new_pipe(WIDTH + 55)]

    def new_pipe(self, x):
        top = self.random.randint(105, 390)
        return {"x": float(x), "gap_top": top, "passed": False}

    def on_key(self, event):
        key = event.keysym.lower()
        if key in ("p", "escape") and self.state in ("playing", "paused"):
            self.state = "paused" if self.state == "playing" else "playing"
            return
        if key not in ("space", "up", "w"):
            return
        self.canvas.focus_set()
        if self.state == "ready":
            self.start_game()
        elif self.state == "game_over":
            self.reset()
            self.start_game()
        elif self.state == "playing":
            self.flap()

    def on_click(self, _event):
        self.canvas.focus_set()
        if self.state == "ready":
            self.start_game()
        elif self.state == "game_over":
            self.reset()
            self.start_game()
        elif self.state == "playing":
            self.flap()
        elif self.state == "paused":
            self.state = "playing"

    def flap(self):
        self.bird_velocity = FLAP_SPEED

    @staticmethod
    def circle_hits_rect(center_x, center_y, radius, left, top, right, bottom):
        nearest_x = max(left, min(center_x, right))
        nearest_y = max(top, min(center_y, bottom))
        delta_x = center_x - nearest_x
        delta_y = center_y - nearest_y
        return delta_x * delta_x + delta_y * delta_y < radius * radius

    def update(self, delta_time):
        self.elapsed += delta_time
        self.bird_velocity = min(780, self.bird_velocity + GRAVITY * delta_time)
        self.bird_y += self.bird_velocity * delta_time
        self.bird_angle = max(-0.55, min(1.05, self.bird_velocity / 720))

        speed = min(285, 205 + self.score * 3)
        self.ground_offset = (self.ground_offset + speed * delta_time) % 48
        for pipe in self.pipes:
            pipe["x"] -= speed * delta_time
            if not pipe["passed"] and pipe["x"] + PIPE_WIDTH < BIRD_X:
                pipe["passed"] = True
                self.score += 1
                self.best_score = max(self.best_score, self.score)

        self.pipes = [
            pipe for pipe in self.pipes
            if pipe["x"] + PIPE_WIDTH >= -10
        ]
        if self.pipes and self.pipes[-1]["x"] < WIDTH - PIPE_SPACING:
            self.pipes.append(self.new_pipe(self.pipes[-1]["x"] + PIPE_SPACING))

        if self.bird_y - BIRD_RADIUS <= 0 or self.bird_y + BIRD_RADIUS >= GROUND_Y:
            self.state = "game_over"
            return

        for pipe in self.pipes:
            gap_bottom = pipe["gap_top"] + PIPE_GAP
            if self.circle_hits_rect(
                BIRD_X, self.bird_y, BIRD_RADIUS,
                pipe["x"], 0, pipe["x"] + PIPE_WIDTH, pipe["gap_top"],
            ) or self.circle_hits_rect(
                BIRD_X, self.bird_y, BIRD_RADIUS,
                pipe["x"], gap_bottom, pipe["x"] + PIPE_WIDTH, GROUND_Y,
            ):
                self.state = "game_over"
                return

    def animate(self):
        now = time.perf_counter()
        delta_time = min(now - self.last_frame, 0.04)
        self.last_frame = now

        if self.state == "playing":
            self.update(delta_time)
        else:
            self.elapsed += delta_time
            self.ground_offset = (self.ground_offset + 24 * delta_time) % 48

        self.draw()
        self.root.after(16, self.animate)

    def rounded_rectangle(self, left, top, right, bottom, radius, **options):
        points = [
            left + radius, top,
            right - radius, top,
            right, top,
            right, top + radius,
            right, bottom - radius,
            right, bottom,
            right - radius, bottom,
            left + radius, bottom,
            left, bottom,
            left, bottom - radius,
            left, top + radius,
            left, top,
        ]
        return self.canvas.create_polygon(
            points, smooth=True, splinesteps=12, **options
        )

    def draw_background(self):
        for band in range(36):
            top = band * HEIGHT / 36
            bottom = (band + 1) * HEIGHT / 36 + 1
            color = blend_color(SKY_TOP, SKY_BOTTOM, band / 35)
            self.canvas.create_rectangle(
                0, top, WIDTH, bottom, fill=color, outline=color
            )

        self.canvas.create_oval(
            326, 90, 414, 178, fill="#ffe8a6", outline=""
        )
        for x, y, size in self.stars:
            self.canvas.create_oval(
                x, y, x + size, y + size, fill="#ffffff", outline=""
            )

        self.canvas.create_polygon(
            0, 438, 62, 348, 129, 434, 206, 332, 286, 438,
            365, 365, 438, 432, 480, 389, 480, GROUND_Y,
            0, GROUND_Y, fill="#a2d9c5", outline="",
        )
        self.canvas.create_polygon(
            0, 492, 83, 405, 160, 486, 260, 382, 348, 490,
            425, 414, 480, 460, 480, GROUND_Y, 0, GROUND_Y,
            fill="#79c5a5", outline="",
        )

        drift = self.elapsed * 7
        for index, (base_x, y, scale, speed) in enumerate(self.clouds):
            x = (base_x - drift * speed) % (WIDTH + 120) - 60
            self.draw_cloud(x, y + math.sin(self.elapsed * 0.7 + index) * 3, scale)

    def draw_cloud(self, x, y, scale):
        color = "#f4fbf5"
        self.canvas.create_oval(
            x, y + 10 * scale, x + 47 * scale, y + 33 * scale,
            fill=color, outline="",
        )
        self.canvas.create_oval(
            x + 13 * scale, y, x + 42 * scale, y + 30 * scale,
            fill=color, outline="",
        )
        self.canvas.create_oval(
            x + 30 * scale, y + 8 * scale, x + 65 * scale, y + 33 * scale,
            fill=color, outline="",
        )

    def draw_pipe(self, pipe):
        x = pipe["x"]
        gap_top = pipe["gap_top"]
        gap_bottom = gap_top + PIPE_GAP
        cap_height = 22
        cap_overhang = 6
        body = "#46bd68"
        edge = "#267f55"
        highlight = "#9ce78c"

        self.canvas.create_rectangle(
            x + 5, 0, x + PIPE_WIDTH - 5, gap_top,
            fill=body, outline=edge, width=3,
        )
        self.canvas.create_rectangle(
            x + 14, 0, x + 23, gap_top,
            fill=highlight, outline="",
        )
        self.canvas.create_rectangle(
            x - cap_overhang, gap_top - cap_height,
            x + PIPE_WIDTH + cap_overhang, gap_top,
            fill=body, outline=edge, width=3,
        )
        self.canvas.create_rectangle(
            x + 6, gap_top - cap_height + 4, x + 15, gap_top - 4,
            fill=highlight, outline="",
        )

        self.canvas.create_rectangle(
            x + 5, gap_bottom, x + PIPE_WIDTH - 5, GROUND_Y,
            fill=body, outline=edge, width=3,
        )
        self.canvas.create_rectangle(
            x + 14, gap_bottom, x + 23, GROUND_Y,
            fill=highlight, outline="",
        )
        self.canvas.create_rectangle(
            x - cap_overhang, gap_bottom,
            x + PIPE_WIDTH + cap_overhang, gap_bottom + cap_height,
            fill=body, outline=edge, width=3,
        )
        self.canvas.create_rectangle(
            x + 6, gap_bottom + 4, x + 15, gap_bottom + cap_height - 4,
            fill=highlight, outline="",
        )

    def draw_bird(self):
        bob = math.sin(self.elapsed * 5) * 7 if self.state == "ready" else 0
        center_y = self.bird_y + bob
        angle = self.bird_angle if self.state != "ready" else math.sin(self.elapsed * 4) * 0.08
        wing = [
            (BIRD_X - 15, center_y + 1),
            (BIRD_X - 23, center_y + 10 + math.sin(self.elapsed * 20) * 3),
            (BIRD_X - 8, center_y + 11),
            (BIRD_X + 1, center_y + 4),
        ]
        wing = [
            rotate_point(x, y, BIRD_X, center_y, angle)
            for x, y in wing
        ]
        self.canvas.create_polygon(
            [coordinate for point in wing for coordinate in point],
            fill="#e69a32", outline="#bd642b", width=2, smooth=True,
        )

        body_box = (BIRD_X - 20, center_y - 15, BIRD_X + 19, center_y + 15)
        self.canvas.create_oval(
            *body_box, fill="#ffc94f", outline="#bd642b", width=2,
        )
        self.canvas.create_oval(
            BIRD_X - 11, center_y - 9, BIRD_X + 8, center_y - 2,
            fill="#ffe58b", outline="",
        )
        self.canvas.create_oval(
            BIRD_X + 3, center_y - 10, BIRD_X + 14, center_y + 3,
            fill="#ffffff", outline="#a94f32", width=1,
        )
        self.canvas.create_oval(
            BIRD_X + 8, center_y - 6, BIRD_X + 12, center_y - 1,
            fill="#263951", outline="",
        )
        self.canvas.create_polygon(
            BIRD_X + 16, center_y - 1,
            BIRD_X + 29, center_y + 3,
            BIRD_X + 16, center_y + 7,
            fill="#ff8755", outline="#bd542e", width=2,
        )

    def draw_ground(self):
        self.canvas.create_rectangle(
            0, GROUND_Y, WIDTH, HEIGHT, fill="#e3c56d", outline=""
        )
        self.canvas.create_rectangle(
            0, GROUND_Y, WIDTH, GROUND_Y + 12,
            fill="#74c75d", outline="",
        )
        self.canvas.create_rectangle(
            0, GROUND_Y + 10, WIDTH, GROUND_Y + 15,
            fill="#4a9d57", outline="",
        )
        offset = self.ground_offset
        for index in range(-1, WIDTH // 48 + 2):
            x = index * 48 - offset
            self.canvas.create_polygon(
                x, GROUND_Y + 20,
                x + 22, GROUND_Y + 20,
                x + 46, HEIGHT,
                x + 24, HEIGHT,
                fill="#d4b35e", outline="",
            )
            self.canvas.create_line(
                x + 8, GROUND_Y + 30, x + 13, GROUND_Y + 30,
                fill="#b7994e", width=2,
            )

    def draw_score(self):
        self.rounded_rectangle(
            190, 26, 290, 82, 22,
            fill="#254e65", outline="#ffffff", width=2,
        )
        self.canvas.create_text(
            WIDTH / 2, 55, text=str(self.score),
            fill="#ffffff", font=("Segoe UI", 27, "bold"),
        )

    def draw_overlay(self):
        if self.state == "ready":
            self.rounded_rectangle(
                43, 214, WIDTH - 43, 468, 28,
                fill="#fffdf3", outline="#ffffff", width=3,
            )
            self.canvas.create_text(
                WIDTH / 2, 267, text="FLAPPY BIRD",
                fill="#24485d", font=("Segoe UI", 29, "bold"),
            )
            self.canvas.create_text(
                WIDTH / 2, 309, text="A little sky-high adventure",
                fill="#668392", font=("Segoe UI", 13),
            )
            self.canvas.create_oval(
                WIDTH / 2 - 20, 330, WIDTH / 2 + 20, 370,
                fill="#ffc94f", outline="#bd642b", width=2,
            )
            self.canvas.create_text(
                WIDTH / 2, 420, text="CLICK  OR  PRESS SPACE TO FLY",
                fill="#2c765d", font=("Segoe UI", 12, "bold"),
            )
        elif self.state == "game_over":
            self.rounded_rectangle(
                45, 205, WIDTH - 45, 493, 28,
                fill="#fffdf3", outline="#ffffff", width=3,
            )
            self.canvas.create_text(
                WIDTH / 2, 253, text="NICE TRY!",
                fill="#24485d", font=("Segoe UI", 30, "bold"),
            )
            self.canvas.create_text(
                WIDTH / 2, 293, text="Every flight makes you better.",
                fill="#668392", font=("Segoe UI", 13),
            )
            self.canvas.create_text(
                WIDTH / 2 - 68, 352, text="SCORE",
                fill="#668392", font=("Segoe UI", 10, "bold"),
            )
            self.canvas.create_text(
                WIDTH / 2 - 68, 384, text=str(self.score),
                fill="#24485d", font=("Segoe UI", 27, "bold"),
            )
            self.canvas.create_line(
                WIDTH / 2, 338, WIDTH / 2, 410, fill="#d5e0dc", width=2,
            )
            self.canvas.create_text(
                WIDTH / 2 + 68, 352, text="BEST",
                fill="#668392", font=("Segoe UI", 10, "bold"),
            )
            self.canvas.create_text(
                WIDTH / 2 + 68, 384, text=str(self.best_score),
                fill="#e79a3a", font=("Segoe UI", 27, "bold"),
            )
            self.rounded_rectangle(
                103, 428, WIDTH - 103, 474, 18,
                fill="#4daf70", outline="",
            )
            self.canvas.create_text(
                WIDTH / 2, 451, text="TAP TO FLY AGAIN",
                fill="#ffffff", font=("Segoe UI", 12, "bold"),
            )
        elif self.state == "paused":
            self.rounded_rectangle(
                98, 288, WIDTH - 98, 418, 24,
                fill="#fffdf3", outline="#ffffff", width=3,
            )
            self.canvas.create_text(
                WIDTH / 2, 337, text="PAUSED",
                fill="#24485d", font=("Segoe UI", 28, "bold"),
            )
            self.canvas.create_text(
                WIDTH / 2, 380, text="Press P or click to continue",
                fill="#668392", font=("Segoe UI", 12),
            )

    def draw(self):
        self.canvas.delete("all")
        self.draw_background()
        for pipe in self.pipes:
            self.draw_pipe(pipe)
        self.draw_ground()
        self.draw_bird()
        self.draw_score()
        self.draw_overlay()


if __name__ == "__main__":
    window = tk.Tk()
    FlappyBird(window)
    window.mainloop()
