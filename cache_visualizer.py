import tkinter as tk
import random
from tkinter import ttk, messagebox

W, H = 900, 600

class CacheVisualizer(tk.Tk):
    # This is the constructor. It must be spelled with two underscores on each side.
    def __init__(self):
        # Call the constructor of the parent class (tk.Tk).
        super().__init__()
        self.title("Cache Hit & Miss Visualizer")
        self.geometry(f"{W}x{H}")
        self.resizable(False, False)

        # State
        self.memory_items = list(range(1, 21))
        self.cache = []
        self.order = []         # for LRU/FIFO
        self.freq = {}          # for LFU (unused here, but ready)
        self.cache_size = 4
        self.policy = tk.StringVar(value="LRU")
        self.round = 0
        self.total_rounds = 15
        self.score = 0
        self.hits = 0
        self.misses = 0
        self.streak = 0
        self.best_streak = 0
        self.current_request = None
        self.timer_after = None
        self.seconds_left = 5
        self.history = []  # Added for request generation logic

        self._build_ui()
        self._draw_memory_grid()
        self._draw_cache_slots()

    # ---------- UI ----------
    def _build_ui(self):
        top = tk.Frame(self)
        top.pack(fill="x", padx=10, pady=6)

        tk.Label(top, text="Policy:").pack(side="left")
        ttk.Combobox(top, values=["LRU", "FIFO", "RANDOM"],
                     textvariable=self.policy, width=8, state="readonly").pack(side="left", padx=6)

        tk.Label(top, text="Cache Size:").pack(side="left", padx=(12, 0))
        self.size_var = tk.IntVar(value=4)
        tk.Spinbox(top, from_=3, to=8, textvariable=self.size_var, width=5).pack(side="left", padx=6)

        tk.Button(top, text="Start", command=self.start_game).pack(side="left", padx=8)
        tk.Button(top, text="Next Request", command=self.next_request).pack(side="left")

        self.req_lbl = tk.Label(top, text="Request: -", font=("Segoe UI", 12, "bold"))
        self.req_lbl.pack(side="left", padx=20)

        self.timer_lbl = tk.Label(top, text="Timer: -")
        self.timer_lbl.pack(side="left")

        # Stats
        self.stats = tk.Label(top, text="Score: 0 | Hits: 0 | Misses: 0 | Hit Ratio: 0.00% | Round: 0/15")
        self.stats.pack(side="right")

        # Buttons row
        btns = tk.Frame(self)
        btns.pack(fill="x", padx=10, pady=4)
        self.hit_btn = tk.Button(btns, text="Hit", width=10, command=lambda: self.on_guess("hit"), state="disabled")
        self.miss_btn = tk.Button(btns, text="Miss", width=10, command=lambda: self.on_guess("miss"), state="disabled")
        self.hit_btn.pack(side="left", padx=5)
        self.miss_btn.pack(side="left", padx=5)

        # Canvas
        self.cv = tk.Canvas(self, bg="#1e3a8a")
        self.cv.pack(fill="both", expand=True, padx=10, pady=8)

    # ---------- Drawing ----------
    def _draw_memory_grid(self):
        self.mem_pos = {}
        start_x, start_y = 520, 80
        cell_w, cell_h = 60, 60
        gap = 10
        self.cv.create_text(700, 40, text="Main Memory", fill="#e2e8f0", font=("Segoe UI", 12, "bold"))
        for i, val in enumerate(self.memory_items):
            r, c = divmod(i, 5)
            x = start_x + c * (cell_w + gap)
            y = start_y + r * (cell_h + gap)
            rect = self.cv.create_rectangle(x, y, x + cell_w, y + cell_h, fill="#4a5568", outline="#718096", width=2)
            txt = self.cv.create_text(x + cell_w / 2, y + cell_h / 2, text=str(val), fill="#e2e8f0")
            self.mem_pos[val] = (x, y, rect, txt)

    def _draw_cache_slots(self):
        self.cv.delete("cache")
        self.cache_slots = []
        start_x, start_y = 80, 80
        w, h, gap = 120, 48, 14
        self.cv.create_text(140, 40, text="Cache", fill="#e2e8f0", font=("Segoe UI", 12, "bold"), tags="cache")
        for i in range(self.cache_size):
            x, y = start_x, start_y + i * (h + gap)
            rect = self.cv.create_rectangle(x, y, x+w, y+h, fill="#1e3a8a", outline="#304887", width=2, tags="cache")
            txt = self.cv.create_text(x+w/2, y+h/2, text="empty", fill="#e2e8f0", tags="cache")
            self.cache_slots.append((x, y, rect, txt))

    def _refresh_cache_labels(self):
        for i, slot in enumerate(self.cache_slots):
            _, _, rect, txt = slot
            if i < len(self.cache) and self.cache[i] is not None:
                self.cv.itemconfig(txt, text=str(self.cache[i]), fill="#e2e8f0")
            else:
                self.cv.itemconfig(txt, text="empty", fill="#94a3b8")
            self.cv.itemconfig(rect, outline="#334155")

    # ---------- Game control ----------
    def start_game(self):
        self.cache_size = int(self.size_var.get())
        self.cache = random.sample(self.memory_items, self.cache_size)
        self.order = self.cache.copy()
        self.freq = {b: 1 for b in self.cache}
        self.round = 0
        self.score = 0
        self.hits = 0
        self.misses = 0
        self.streak = 0
        self.best_streak = 0
        self._draw_cache_slots()
        self._refresh_cache_labels()
        self._update_stats()
        self.req_lbl.config(text="Request: -")
        self.timer_lbl.config(text="Timer: -")
        self.hit_btn.config(state="disabled")
        self.miss_btn.config(state="disabled")

    def next_request(self):
        if self.round >= self.total_rounds:
            self._end_game()
            return
        self.round += 1
        self.current_request = self._generate_request()
        self.req_lbl.config(text=f"Request: {self.current_request}")
        self._update_stats()
        self._start_timer(5)
        self.hit_btn.config(state="normal")
        self.miss_btn.config(state="normal")

    def _generate_request(self):
        if hasattr(self, "history") is False:
            self.history = []
        if self.history and random.random() < 0.6:
            pool = self.history[-5:]
            r = random.choice(pool)
        else:
            r = random.choice(self.memory_items)
        self.history.append(r)
        return r

    # ---------- Timer ----------
    def _start_timer(self, seconds):
        self.seconds_left = seconds
        self._tick_timer()

    def _tick_timer(self):
        self.timer_lbl.config(text=f"Timer: {self.seconds_left}s")
        if self.seconds_left <= 0:
            self.hit_btn.config(state="disabled")
            self.miss_btn.config(state="disabled")
            self._resolve_guess("miss", auto=True)
            return
        self.seconds_left -= 1
        self.timer_after = self.after(1000, self._tick_timer)

    def _stop_timer(self):
        if self.timer_after:
            self.after_cancel(self.timer_after)
            self.timer_after = None

    # ---------- Guess & mechanics ----------
    def on_guess(self, guess):
        self._stop_timer()
        self.hit_btn.config(state="disabled")
        self.miss_btn.config(state="disabled")
        self._resolve_guess(guess, auto=False)

    def _resolve_guess(self, guess, auto=False):
        r = self.current_request
        if r in self.cache:
            result = "hit"
            self.hits += 1
            self._score(True, guess == "hit")
            if self.policy.get() == "LRU":
                self.order.remove(r)
                self.order.append(r)
            slot = self.cache.index(r)
            self._flash_slot(slot, "#16a34a")
        else:
            result = "miss"
            self.misses += 1
            self._score(False, guess == "miss")
            if len(self.cache) < self.cache_size:
                slot = len(self.cache)
                victim = None
                self.cache.append(None)
            else:
                victim, slot = self._choose_victim()
            self._animate_bring_in(r, slot, victim)

        self._update_stats()

    def _score(self, was_hit, guessed_correct):
        if was_hit and guessed_correct:
            self.score += 10
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            if self.streak % 3 == 0:
                self.score += 20
        elif not was_hit and guessed_correct:
            self.score += 10
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
        else:
            self.score -= 5
            self.streak = 0

    def _choose_victim(self):
        if self.policy.get() == "FIFO":
            victim = self.order[0]
        elif self.policy.get() == "LRU":
            victim = self.order[0]
        elif self.policy.get() == "RANDOM":
            victim = random.choice(self.cache)
        else:
            victim = self.order[0]
        slot = self.cache.index(victim)
        return victim, slot

    # ---------- Animations ----------
    def _flash_slot(self, slot, color):
        x, y, rect, _ = self.cache_slots[slot]
        self.cv.itemconfig(rect, outline=color)
        self.after(350, lambda: self.cv.itemconfig(rect, outline="#334155"))

    def _animate_bring_in(self, block, slot, victim):
        x0, y0, rect, _ = self.mem_pos[block]
        self.cv.itemconfig(rect, outline="#ef4444", width=3)
        self.after(200, lambda: self.cv.itemconfig(rect, outline="#334155", width=2))

        cx, cy, _, _ = self.cache_slots[slot]
        sx, sy = x0, y0
        tx, ty = cx + 8, cy + 8
        tile = self.cv.create_rectangle(sx, sy, sx + 40, sy + 40, fill="#0ea5e9", outline="#0369a1")
        label = self.cv.create_text(sx + 20, sy + 20, text=str(block), fill="white")

        steps = 18
        dx = (tx - sx) / steps
        dy = (ty - sy) / steps

        def step(i=0):
            if i < steps:
                self.cv.move(tile, dx, dy)
                self.cv.move(label, dx, dy)
                self.after(16, lambda: step(i + 1))
            else:
                if victim is not None:
                    self._flash_slot(slot, "#dc2626")
                    if victim in self.order:
                        try:
                            self.order.remove(victim)
                        except ValueError:
                            pass
                self.cache[slot] = block
                if block in self.order:
                    try:
                        self.order.remove(block)
                    except ValueError:
                        pass
                self.order.append(block)
                self._refresh_cache_labels()
                self.cv.delete(tile)
                self.cv.delete(label)

        step()

    # ---------- Helpers ----------
    def _update_stats(self):
        total = max(1, self.hits + self.misses)
        ratio = 100.0 * self.hits / total
        self.stats.config(text=(
            f"Score: {self.score} | Hits: {self.hits} | Misses: {self.misses} | "
            f"Hit Ratio: {ratio:.2f}% | Round: {self.round}/{self.total_rounds}"
        ))

    def _end_game(self):
        total = max(1, self.hits + self.misses)
        ratio = 100.0 * self.hits / total
        messagebox.showinfo(
            "Game Over",
            f"Final Score: {self.score}\n"
            f"Hits: {self.hits}\nMisses: {self.misses}\n"
            f"Hit Ratio: {ratio:.2f}%\nBest Streak: {self.best_streak}"
        )

if __name__ == "__main__":
    app = CacheVisualizer()
    app.mainloop()