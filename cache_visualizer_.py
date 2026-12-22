import tkinter as tk
import random
from tkinter import ttk, messagebox
import math

W, H = 1000, 700

class ModernCacheVisualizer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🚀 Modern Cache Hit & Miss Visualizer")
        self.geometry(f"{W}x{H}")
        self.resizable(True, True)
        self.configure(bg="#0f172a")
        
        # ========= Scrollable Area =========
        self.main_canvas = tk.Canvas(self, bg="#0f172a", highlightthickness=0)
        self.main_canvas.pack(fill="both", expand=True, side="left")

        # Add scrollbars
        vbar = tk.Scrollbar(self, orient="vertical", command=self.main_canvas.yview)
        vbar.pack(fill="y", side="right")
        hbar = tk.Scrollbar(self, orient="horizontal", command=self.main_canvas.xview)
        hbar.pack(fill="x", side="bottom")

        self.main_canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

        # Create a scrollable frame
        self.scrollable_frame = tk.Frame(self.main_canvas, bg="#0f172a")
        self.window_id = self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # Bind resize events
        self.scrollable_frame.bind("<Configure>", self._on_frame_configure)
        self.main_canvas.bind("<Configure>", self._on_canvas_configure)
        
        # Modern color scheme
        self.colors = {
            'bg_primary': '#0f172a',
            'bg_secondary': '#1e293b', 
            'bg_tertiary': '#334155',
            'accent': '#3b82f6',
            'accent_hover': '#2563eb',
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text_primary': '#f8fafc',
            'text_secondary': '#cbd5e1',
            'text_muted': '#64748b',
            'cache_hit': '#22c55e',
            'cache_miss': '#ef4444',
            'memory_cell': '#475569',
            'cache_slot': '#1e293b'
        }

        # State
        self.memory_items = list(range(1, 21))
        self.cache = []
        self.order = []
        self.freq = {}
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
        self.history = []
        self.animations_running = False

        self._setup_styles()
        self._build_ui()
        self._draw_memory_grid()
        self._draw_cache_slots()

    def _on_frame_configure(self, event):
        """Update scrollregion when frame size changes."""
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Resize inner frame width with window."""
        self.main_canvas.itemconfig(self.window_id, width=event.width)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles for modern look
        style.configure('Modern.TCombobox',
                       fieldbackground=self.colors['bg_secondary'],
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       focuscolor='none')
        
        style.configure('Modern.TFrame',
                       background=self.colors['bg_primary'])

    def _build_ui(self):
        # Header with gradient-like effect - now using scrollable_frame
        header = tk.Frame(self.scrollable_frame, bg=self.colors['bg_secondary'], height=80)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg=self.colors['bg_secondary'])
        title_frame.pack(expand=True, fill="both")
        
        title = tk.Label(title_frame, text="🧠 Cache Memory Simulator", 
                        font=("Segoe UI", 20, "bold"),
                        bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        title.pack(pady=15)

        # Control panel with modern styling
        control_panel = tk.Frame(self.scrollable_frame, bg=self.colors['bg_primary'])
        control_panel.pack(fill="x", padx=20, pady=10)

        # Left controls
        left_controls = tk.Frame(control_panel, bg=self.colors['bg_primary'])
        left_controls.pack(side="left")

        # Policy selection with modern styling
        policy_frame = tk.Frame(left_controls, bg=self.colors['bg_primary'])
        policy_frame.pack(side="left", padx=(0, 15))
        
        tk.Label(policy_frame, text="Replacement Policy:", 
                font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg_primary'], fg=self.colors['text_secondary']).pack()
        
        policy_combo = ttk.Combobox(policy_frame, values=["LRU", "FIFO",],
                                   textvariable=self.policy, width=12, state="readonly",
                                   style='Modern.TCombobox')
        policy_combo.pack(pady=(5, 0))

        # Cache size with modern styling
        size_frame = tk.Frame(left_controls, bg=self.colors['bg_primary'])
        size_frame.pack(side="left", padx=(0, 20))
        
        tk.Label(size_frame, text="Cache Size:", 
                font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg_primary'], fg=self.colors['text_secondary']).pack()
        
        self.size_var = tk.IntVar(value=4)
        size_spin = tk.Spinbox(size_frame, from_=3, to=8, textvariable=self.size_var, 
                              width=8, font=("Segoe UI", 10),
                              bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                              buttonbackground=self.colors['bg_tertiary'],
                              relief="flat", bd=1)
        size_spin.pack(pady=(5, 0))

        # Modern buttons
        btn_frame = tk.Frame(left_controls, bg=self.colors['bg_primary'])
        btn_frame.pack(side="left", padx=(0, 25))

        self.start_btn = self._create_modern_button(btn_frame, "🎮 Start Game", self.start_game, 
                                                   self.colors['success'])
        self.start_btn.pack(side="left", padx=(0, 10))

        self.next_btn = self._create_modern_button(btn_frame, "➡️ Next Request", self.next_request, 
                                                  self.colors['accent'])
        self.next_btn.pack(side="left")

        # Current request display
        request_frame = tk.Frame(control_panel, bg=self.colors['bg_secondary'], relief="ridge", bd=2)
        request_frame.pack(side="right", padx=(20, 0), pady=5, ipadx=15, ipady=8)

        self.req_lbl = tk.Label(request_frame, text="🎯 Request: -", 
                               font=("Segoe UI", 14, "bold"),
                               bg=self.colors['bg_secondary'], fg=self.colors['warning'])
        self.req_lbl.pack()

        self.timer_lbl = tk.Label(request_frame, text="⏱️ Timer: -", 
                                 font=("Segoe UI", 10),
                                 bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'])
        self.timer_lbl.pack()

        # Enhanced stats panel
        stats_panel = tk.Frame(self.scrollable_frame, bg=self.colors['bg_tertiary'], relief="solid", bd=1)
        stats_panel.pack(fill="x", padx=20, pady=10, ipady=10)

        self.stats_lbl = tk.Label(stats_panel, text="📊 Score: 0 | 🎯 Hits: 0 | ❌ Misses: 0 | 📈 Hit Ratio: 0.00% | 🔄 Round: 0/15",
                                 font=("Segoe UI", 11, "bold"),
                                 bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'])
        self.stats_lbl.pack()

        # Guess buttons with enhanced styling
        guess_panel = tk.Frame(self.scrollable_frame, bg=self.colors['bg_primary'])
        guess_panel.pack(fill="x", padx=20, pady=10)

        guess_label = tk.Label(guess_panel, text="Make your prediction:", 
                              font=("Segoe UI", 12, "bold"),
                              bg=self.colors['bg_primary'], fg=self.colors['text_secondary'])
        guess_label.pack()

        btn_container = tk.Frame(guess_panel, bg=self.colors['bg_primary'])
        btn_container.pack(pady=10)

        self.hit_btn = self._create_modern_button(btn_container, "✅ CACHE HIT", 
                                                 lambda: self.on_guess("hit"), 
                                                 self.colors['cache_hit'], width=15, state="disabled")
        self.hit_btn.pack(side="left", padx=10)

        self.miss_btn = self._create_modern_button(btn_container, "❌ CACHE MISS", 
                                                  lambda: self.on_guess("miss"), 
                                                  self.colors['cache_miss'], width=15, state="disabled")
        self.miss_btn.pack(side="left", padx=10)

        # Enhanced canvas with better styling
        canvas_frame = tk.Frame(self.scrollable_frame, bg=self.colors['bg_primary'], relief="sunken", bd=2)
        canvas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Calculate minimum canvas height based on cache size and memory grid
        min_canvas_height = max(600, 200 + self.cache_size * 70)  # Dynamic height
        self.cv = tk.Canvas(canvas_frame, bg=self.colors['bg_primary'], highlightthickness=0, height=min_canvas_height)
        self.cv.pack(fill="both", expand=True, padx=5, pady=5)

    def _create_modern_button(self, parent, text, command, color, width=12, state="normal"):
        btn = tk.Button(parent, text=text, command=command,
                       font=("Segoe UI", 10, "bold"),
                       bg=color, fg="white",
                       relief="flat", bd=0, padx=15, pady=8,
                       width=width, state=state,
                       cursor="hand2" if state == "normal" else "arrow")
        
        # hover effects
        def on_enter(e):
            if btn['state'] != 'disabled':
                btn.configure(bg=self._darken_color(color))
        
        def on_leave(e):
            if btn['state'] != 'disabled':
                btn.configure(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn

    def _darken_color(self, color):
        # Simple color darkening
        color_map = {
            self.colors['success']: '#059669',
            self.colors['accent']: '#1d4ed8',
            self.colors['cache_hit']: '#16a34a',
            self.colors['cache_miss']: '#dc2626'
        }
        return color_map.get(color, color)

    def _draw_memory_grid(self):
        self.mem_pos = {}
        start_x, start_y = 550, 100
        cell_w, cell_h = 65, 65
        gap = 8
        
        # Enhanced title with icon
        self.cv.create_text(700, 60, text="💾 Main Memory", 
                           fill=self.colors['text_primary'], 
                           font=("Segoe UI", 14, "bold"))
        
        # Add a subtle background for the memory area
        self.cv.create_rectangle(start_x - 20, start_y - 20, 
                                start_x + 5 * (cell_w + gap), 
                                start_y + 4 * (cell_h + gap) + 20,
                                fill=self.colors['bg_secondary'], outline=self.colors['bg_tertiary'],
                                width=2)

        for i, val in enumerate(self.memory_items):
            r, c = divmod(i, 5)
            x = start_x + c * (cell_w + gap)
            y = start_y + r * (cell_h + gap)
            
            # Create gradient-like effect with multiple rectangles
            rect = self.cv.create_rectangle(x, y, x + cell_w, y + cell_h, 
                                          fill=self.colors['memory_cell'], 
                                          outline=self.colors['text_muted'], width=2)
            
            # Add subtle inner border
            inner_rect = self.cv.create_rectangle(x + 2, y + 2, x + cell_w - 2, y + cell_h - 2, 
                                                fill="", outline=self.colors['bg_tertiary'], width=1)
            
            txt = self.cv.create_text(x + cell_w / 2, y + cell_h / 2, text=str(val), 
                                    fill=self.colors['text_primary'], font=("Segoe UI", 12, "bold"))
            
            self.mem_pos[val] = (x, y, rect, txt, inner_rect)

    def _draw_cache_slots(self):
        self.cv.delete("cache")
        self.cache_slots = []
        start_x, start_y = 80, 100
        w, h, gap = 140, 55, 15
        
        # Enhanced cache title
        self.cv.create_text(150, 60, text="⚡ Cache Memory", 
                           fill=self.colors['text_primary'], 
                           font=("Segoe UI", 14, "bold"), tags="cache")
        
        # Add background for cache area
        self.cv.create_rectangle(start_x - 20, start_y - 20, 
                                start_x + w + 20, 
                                start_y + self.cache_size * (h + gap) + 10,
                                fill=self.colors['bg_secondary'], outline=self.colors['accent'],
                                width=3, tags="cache")

        for i in range(self.cache_size):
            x, y = start_x, start_y + i * (h + gap)
            
            # Create layered rectangles for depth
            shadow = self.cv.create_rectangle(x + 3, y + 3, x + w + 3, y + h + 3, 
                                            fill="#000000", outline="", tags="cache")
            
            rect = self.cv.create_rectangle(x, y, x + w, y + h, 
                                          fill=self.colors['cache_slot'], 
                                          outline=self.colors['bg_tertiary'], width=2, tags="cache")
            
            # Slot number indicator
            slot_num = self.cv.create_text(x + 15, y + h/2, text=f"#{i+1}", 
                                         fill=self.colors['text_muted'], 
                                         font=("Segoe UI", 8), tags="cache")
            
            txt = self.cv.create_text(x + w/2 + 10, y + h/2, text="empty", 
                                    fill=self.colors['text_muted'], 
                                    font=("Segoe UI", 12, "bold"), tags="cache")
            
            self.cache_slots.append((x, y, rect, txt, shadow, slot_num))

    def _refresh_cache_labels(self):
        for i, slot in enumerate(self.cache_slots):
            _, _, rect, txt, shadow, slot_num = slot
            if i < len(self.cache) and self.cache[i] is not None:
                self.cv.itemconfig(txt, text=str(self.cache[i]), fill=self.colors['text_primary'])
                self.cv.itemconfig(rect, fill=self.colors['accent'], outline=self.colors['text_primary'])
            else:
                self.cv.itemconfig(txt, text="empty", fill=self.colors['text_muted'])
                self.cv.itemconfig(rect, fill=self.colors['cache_slot'], outline=self.colors['bg_tertiary'])

    def start_game(self):
        self.cache_size = int(self.size_var.get())
        
        # Update canvas height based on new cache size
        min_canvas_height = max(600, 200 + self.cache_size * 70)
        self.cv.config(height=min_canvas_height)
        
        self.cache = random.sample(self.memory_items, self.cache_size)
        self.order = self.cache.copy()
        self.freq = {b: 1 for b in self.cache}
        self.round = 0
        self.score = 0
        self.hits = 0
        self.misses = 0
        self.streak = 0
        self.best_streak = 0
        self.history = []
        
        self._draw_cache_slots()
        self._refresh_cache_labels()
        self._update_stats()
        self.req_lbl.config(text="🎯 Request: Ready!", fg=self.colors['success'])
        self.timer_lbl.config(text="⏱️ Timer: Ready")
        self.hit_btn.config(state="disabled")
        self.miss_btn.config(state="disabled")
        
        # Force scrollable frame to update
        self.scrollable_frame.update_idletasks()
        
        # Add start game animation
        self._pulse_cache_area()

    def _pulse_cache_area(self):
        # Simple pulse animation for cache area
        for i in range(3):
            self.after(i * 200, lambda: self._flash_all_cache_slots(self.colors['success']))
            self.after(i * 200 + 100, lambda: self._flash_all_cache_slots(self.colors['cache_slot']))

    def _flash_all_cache_slots(self, color):
        for slot in self.cache_slots:
            _, _, rect, _, _, _ = slot
            self.cv.itemconfig(rect, fill=color)
        self._refresh_cache_labels()

    def next_request(self):
        if self.round >= self.total_rounds:
            self._end_game()
            return
        
        self.round += 1
        self.current_request = self._generate_request()
        self.req_lbl.config(text=f"🎯 Request: {self.current_request}", fg=self.colors['warning'])
        self._update_stats()
        self._start_timer(5)
        self.hit_btn.config(state="normal")
        self.miss_btn.config(state="normal")
        
        # Highlight the requested memory cell
        self._highlight_requested_cell()

    def _highlight_requested_cell(self):
        if self.current_request in self.mem_pos:
            x, y, rect, txt, inner_rect = self.mem_pos[self.current_request]
            self.cv.itemconfig(rect, outline=self.colors['warning'], width=4)
            self.cv.itemconfig(inner_rect, outline=self.colors['warning'], width=2)
            # Reset after a moment
            self.after(2000, lambda: self._reset_memory_cell_highlight())

    def _reset_memory_cell_highlight(self):
        for val, (x, y, rect, txt, inner_rect) in self.mem_pos.items():
            self.cv.itemconfig(rect, outline=self.colors['text_muted'], width=2)
            self.cv.itemconfig(inner_rect, outline=self.colors['bg_tertiary'], width=1)

    def _generate_request(self):
        if not hasattr(self, "history"):
            self.history = []
        if self.history and random.random() < 0.6:
            pool = self.history[-5:]
            r = random.choice(pool)
        else:
            r = random.choice(self.memory_items)
        self.history.append(r)
        return r

    def _start_timer(self, seconds):
        self.seconds_left = seconds
        self._tick_timer()

    def _tick_timer(self):
        # Color-coded timer
        if self.seconds_left > 3:
            color = self.colors['success']
        elif self.seconds_left > 1:
            color = self.colors['warning']
        else:
            color = self.colors['error']
        
        self.timer_lbl.config(text=f"⏱️ Timer: {self.seconds_left}s", fg=color)
        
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
            self._flash_slot(slot, self.colors['cache_hit'])
            
            # Show success message
            if guess == "hit":
                self.req_lbl.config(text="✅ Correct! Cache HIT!", fg=self.colors['cache_hit'])
            else:
                self.req_lbl.config(text="❌ Wrong! Was Cache HIT", fg=self.colors['error'])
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
            
            # Show result message
            if guess == "miss":
                self.req_lbl.config(text="✅ Correct! Cache MISS!", fg=self.colors['cache_hit'])
            else:
                self.req_lbl.config(text="❌ Wrong! Was Cache MISS", fg=self.colors['error'])
                
            self._animate_bring_in(r, slot, victim)

        self._update_stats()
        self._reset_memory_cell_highlight()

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

    def _flash_slot(self, slot, color):
        if slot < len(self.cache_slots):
            x, y, rect, txt, shadow, slot_num = self.cache_slots[slot]
            original_color = self.cv.itemcget(rect, 'fill')
            
            # Multi-pulse effect
            for i in range(3):
                self.after(i * 150, lambda: self.cv.itemconfig(rect, fill=color, width=4))
                self.after(i * 150 + 75, lambda: self.cv.itemconfig(rect, fill=original_color, width=2))

    def _animate_bring_in(self, block, slot, victim):
        if block not in self.mem_pos or slot >= len(self.cache_slots):
            return
            
        x0, y0, rect, _, inner_rect = self.mem_pos[block]
        
        # Flash the source memory cell
        self.cv.itemconfig(rect, fill=self.colors['warning'], outline=self.colors['error'], width=4)
        self.after(300, lambda: self.cv.itemconfig(rect, fill=self.colors['memory_cell'], 
                                                  outline=self.colors['text_muted'], width=2))

        cx, cy, cache_rect, _, _, _ = self.cache_slots[slot]
        sx, sy = x0 + 10, y0 + 10
        tx, ty = cx + 20, cy + 10

        # Create animated tile with better styling
        tile_size = 45
        tile = self.cv.create_rectangle(sx, sy, sx + tile_size, sy + tile_size, 
                                      fill=self.colors['accent'], outline=self.colors['text_primary'], width=3)
        label = self.cv.create_text(sx + tile_size/2, sy + tile_size/2, text=str(block), 
                                  fill="white", font=("Segoe UI", 12, "bold"))

        # Smooth animation with easing
        steps = 25
        def ease_in_out(t):
            return t * t * (3.0 - 2.0 * t)

        def step(i=0):
            if i <= steps:
                progress = ease_in_out(i / steps)
                current_x = sx + (tx - sx) * progress
                current_y = sy + (ty - sy) * progress
                
                self.cv.coords(tile, current_x, current_y, 
                             current_x + tile_size, current_y + tile_size)
                self.cv.coords(label, current_x + tile_size/2, current_y + tile_size/2)
                
                self.after(20, lambda: step(i + 1))
            else:
                # Animation complete
                if victim is not None:
                    self._flash_slot(slot, self.colors['error'])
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
                
                # Flash the destination slot
                self._flash_slot(slot, self.colors['success'])

        step()

    def _update_stats(self):
        total = max(1, self.hits + self.misses)
        ratio = 100.0 * self.hits / total
        
        # Add streak indicator
        streak_text = ""
        if self.streak > 0:
            streak_text = f" | 🔥 Streak: {self.streak}"
        
        self.stats_lbl.config(text=(
            f"📊 Score: {self.score} | 🎯 Hits: {self.hits} | ❌ Misses: {self.misses} | "
            f"📈 Hit Ratio: {ratio:.1f}% | 🔄 Round: {self.round}/{self.total_rounds}{streak_text}"
        ))

    def _end_game(self):
        total = max(1, self.hits + self.misses)
        ratio = 100.0 * self.hits / total
        
        # Create custom end game dialog
        result_window = tk.Toplevel(self)
        result_window.title("🏆 Game Complete!")
        result_window.geometry("400x300")
        result_window.configure(bg=self.colors['bg_secondary'])
        result_window.resizable(False, False)
        
        # Center the window
        result_window.transient(self)
        result_window.grab_set()
        
        # Title
        title_label = tk.Label(result_window, text="🏆 Game Complete!", 
                              font=("Segoe UI", 18, "bold"),
                              bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        title_label.pack(pady=20)
        
        # Stats
        stats_frame = tk.Frame(result_window, bg=self.colors['bg_primary'])
        stats_frame.pack(pady=10, padx=20, fill="x")
        
        stats_text = f"""
📊 Final Score: {self.score}
🎯 Hits: {self.hits}
❌ Misses: {self.misses}  
📈 Hit Ratio: {ratio:.1f}%
🔥 Best Streak: {self.best_streak}
🧠 Policy Used: {self.policy.get()}
        """
        
        stats_label = tk.Label(stats_frame, text=stats_text.strip(), 
                              font=("Segoe UI", 12),
                              bg=self.colors['bg_primary'], fg=self.colors['text_primary'],
                              justify="left")
        stats_label.pack(pady=15)
        
        # Performance rating
        if ratio >= 80:
            rating = "🌟 Excellent!"
            rating_color = self.colors['success']
        elif ratio >= 60:
            rating = "👍 Good Job!"
            rating_color = self.colors['warning']
        else:
            rating = "🤔 Keep Practicing!"
            rating_color = self.colors['error']
            
        rating_label = tk.Label(result_window, text=rating, 
                               font=("Segoe UI", 14, "bold"),
                               bg=self.colors['bg_secondary'], fg=rating_color)
        rating_label.pack(pady=10)
        
        # Close button
        close_btn = self._create_modern_button(result_window, "🎮 Play Again", 
                                              result_window.destroy, self.colors['accent'])
        close_btn.pack(pady=20)

if __name__ == "__main__":
    app = ModernCacheVisualizer()
    app.mainloop()