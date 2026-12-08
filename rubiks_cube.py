import math
import random
import time
import tkinter as tk


FACE_COLORS = {
    (1, 0, 0): "#d93636",
    (-1, 0, 0): "#f28c28",
    (0, 1, 0): "#f5f5f5",
    (0, -1, 0): "#f2d230",
    (0, 0, 1): "#28a745",
    (0, 0, -1): "#2878d0",
}
INNER_COLOR = "#17191d"
SPACING = 1.04
HALF_SIZE = 0.47

FACE_CORNERS = {
    (1, 0, 0): ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)),
    (-1, 0, 0): ((-1, -1, 1), (-1, 1, 1), (-1, 1, -1), (-1, -1, -1)),
    (0, 1, 0): ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)),
    (0, -1, 0): ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
    (0, 0, 1): ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
    (0, 0, -1): ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)),
}

MOVE_LAYERS = {
    "R": (0, 1, 1),
    "L": (0, -1, -1),
    "U": (1, 1, 1),
    "D": (1, -1, -1),
    "F": (2, 1, 1),
    "B": (2, -1, -1),
}


def rotate_vector(vector, axis, quarter_turns):
    """Rotate an integer vector by quarter turns around one coordinate axis."""
    x, y, z = vector
    for _ in range(quarter_turns % 4):
        if axis == 0:
            x, y, z = x, -z, y
        elif axis == 1:
            x, y, z = z, y, -x
        else:
            x, y, z = -y, x, z
    return x, y, z


def rotate_point(point, axis, angle):
    x, y, z = point
    cosine = math.cos(angle)
    sine = math.sin(angle)
    if axis == 0:
        return x, y * cosine - z * sine, y * sine + z * cosine
    if axis == 1:
        return x * cosine + z * sine, y, -x * sine + z * cosine
    return x * cosine - y * sine, x * sine + y * cosine, z


class RubiksCube:
    def __init__(self, root):
        self.root = root
        self.root.title("3x3 Rubik's Cube")
        self.root.configure(bg="#202329")
        self.root.minsize(480, 440)

        toolbar = tk.Frame(root, bg="#202329")
        toolbar.pack(fill="x", padx=12, pady=(10, 4))
        tk.Button(
            toolbar,
            text="Scramble (20 moves)",
            command=self.scramble,
            padx=10,
        ).pack(side="left")
        tk.Button(toolbar, text="Reset", command=self.reset, padx=10).pack(
            side="left", padx=8
        )
        self.status = tk.Label(
            toolbar, text="Ready", fg="#e8eaf0", bg="#202329", anchor="e"
        )
        self.status.pack(side="right", fill="x", expand=True)

        self.canvas = tk.Canvas(
            root, bg="#202329", highlightthickness=0, takefocus=True
        )
        self.canvas.pack(fill="both", expand=True, padx=8)
        tk.Label(
            root,
            text="R L U D F B: turn a face   |   Shift + key: reverse   |   Drag: rotate view",
            fg="#c5c9d2",
            bg="#202329",
            pady=9,
        ).pack()

        self.yaw = math.radians(35)
        self.pitch = math.radians(25)
        self.drag_origin = None
        self.queue = []
        self.active_move = None
        self.animation_duration = 0.22
        self.cubies = {}
        self.reset()

        self.canvas.bind("<Configure>", lambda _event: self.draw())
        self.canvas.bind("<ButtonPress-1>", self.begin_drag)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.root.bind("<KeyPress>", self.key_pressed)
        self.animate()

    def reset(self):
        self.queue.clear()
        self.active_move = None
        self.cubies = {}
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    position = (x, y, z)
                    stickers = {
                        normal: FACE_COLORS.get(normal, INNER_COLOR)
                        if position[axis] == normal[axis]
                        else INNER_COLOR
                        for normal in FACE_COLORS
                        for axis in (next(i for i, value in enumerate(normal) if value),)
                    }
                    self.cubies[position] = stickers
        self.status.configure(text="Ready")
        self.draw()

    def key_pressed(self, event):
        face = event.keysym.upper()
        if face in MOVE_LAYERS:
            clockwise = -1 if event.state & 0x0001 else 1
            self.enqueue([(face, clockwise)])

    def scramble(self):
        moves = []
        previous_face = None
        faces = tuple(MOVE_LAYERS)
        for _ in range(20):
            face = random.choice([candidate for candidate in faces if candidate != previous_face])
            moves.append((face, random.choice((-1, 1))))
            previous_face = face
        self.enqueue(moves, label="Scrambling")

    def enqueue(self, moves, label=None):
        self.queue.extend(moves)
        if label:
            self.status.configure(text=label)
        elif moves:
            self.status.configure(text="Queued: " + self.format_move(moves[0]))

    @staticmethod
    def format_move(move):
        face, clockwise = move
        return face if clockwise > 0 else face + "'"

    def begin_drag(self, event):
        self.drag_origin = (event.x, event.y)
        self.canvas.focus_set()

    def drag(self, event):
        if self.drag_origin is None:
            return
        old_x, old_y = self.drag_origin
        self.yaw += (event.x - old_x) * 0.01
        self.pitch = max(
            -1.35, min(1.35, self.pitch + (event.y - old_y) * 0.01)
        )
        self.drag_origin = (event.x, event.y)
        self.draw()

    def animate(self):
        if self.active_move is None and self.queue:
            face, clockwise = self.queue.pop(0)
            axis, layer, outward_sign = MOVE_LAYERS[face]
            angle = -outward_sign * clockwise * math.pi / 2
            self.active_move = {
                "face": face,
                "clockwise": clockwise,
                "axis": axis,
                "layer": layer,
                "angle": angle,
                "started": time.perf_counter(),
            }

        if self.active_move is not None:
            elapsed = time.perf_counter() - self.active_move["started"]
            progress = min(1.0, elapsed / self.animation_duration)
            if progress >= 1.0:
                self.commit_move()
            self.draw(progress)

        self.root.after(16, self.animate)

    def commit_move(self):
        move = self.active_move
        axis = move["axis"]
        layer = move["layer"]
        quarter_turns = 1 if move["angle"] > 0 else -1
        updated = {}

        for position, stickers in self.cubies.items():
            if position[axis] == layer:
                new_position = rotate_vector(position, axis, quarter_turns)
                new_stickers = {
                    rotate_vector(normal, axis, quarter_turns): color
                    for normal, color in stickers.items()
                }
            else:
                new_position = position
                new_stickers = stickers
            updated[new_position] = new_stickers

        self.cubies = updated
        completed = self.format_move((move["face"], move["clockwise"]))
        self.active_move = None
        self.status.configure(text=("Moving..." if self.queue else "Last move: " + completed))

    def camera_transform(self, point):
        x, y, z = point
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        x, z = cy * x - sy * z, sy * x + cy * z
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        return x, cp * y - sp * z, sp * y + cp * z

    def draw(self, progress=None):
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        self.canvas.delete("all")
        if progress is None and self.active_move is not None:
            elapsed = time.perf_counter() - self.active_move["started"]
            progress = min(1.0, elapsed / self.animation_duration)

        active = self.active_move
        angle = 0.0
        if active is not None:
            t = progress if progress is not None else 0.0
            eased = t * t * (3 - 2 * t)
            angle = active["angle"] * eased

        scale = min(width, height) * 0.32
        polygons = []
        for position, stickers in self.cubies.items():
            center = tuple(value * SPACING for value in position)
            turning = active is not None and position[active["axis"]] == active["layer"]
            axis = active["axis"] if turning else 0

            for normal, color in stickers.items():
                face_normal = normal
                if turning:
                    face_normal = rotate_point(face_normal, axis, angle)
                camera_normal = self.camera_transform(face_normal)
                if camera_normal[2] <= 0:
                    continue

                points = []
                depths = []
                for corner in FACE_CORNERS[normal]:
                    point = (
                        center[0] + corner[0] * HALF_SIZE,
                        center[1] + corner[1] * HALF_SIZE,
                        center[2] + corner[2] * HALF_SIZE,
                    )
                    if turning:
                        point = rotate_point(point, axis, angle)
                    camera_point = self.camera_transform(point)
                    points.append(
                        (
                            width / 2 + camera_point[0] * scale,
                            height / 2 - camera_point[1] * scale,
                        )
                    )
                    depths.append(camera_point[2])
                polygons.append((sum(depths) / len(depths), points, color))

        for _depth, points, color in sorted(polygons, key=lambda polygon: polygon[0]):
            flat_points = [coordinate for point in points for coordinate in point]
            self.canvas.create_polygon(
                *flat_points, fill=color, outline="#111318", width=2, joinstyle="round"
            )


if __name__ == "__main__":
    window = tk.Tk()
    RubiksCube(window)
    window.mainloop()
