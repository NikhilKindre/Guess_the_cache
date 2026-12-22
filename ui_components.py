# ui_components.py - UI Components and Widgets

import tkinter as tk
from tkinter import ttk
from config import COLORS, STYLE_CONFIG


class ModernButton:
    """Custom modern button with hover effects"""
    
    def __init__(self, parent, text, command, color, width=12, state="normal"):
        self.color = color
        self.hover_color = self._get_hover_color(color)
        
        self.button = tk.Button(
            parent, text=text, command=command,
            font=STYLE_CONFIG['text_font'],
            bg=color, fg="white",
            relief="flat", bd=0, padx=15, pady=8,
            width=width, state=state,
            cursor="hand2" if state == "normal" else "arrow"
        )
        
        # Bind hover effects
        self.button.bind("<Enter>", self._on_enter)
        self.button.bind("<Leave>", self._on_leave)
    
    def _get_hover_color(self, color):
        """Get darker shade for hover effect"""
        hover_map = {
            COLORS['success']: '#059669',
            COLORS['accent']: '#1d4ed8',
            COLORS['cache_hit']: '#16a34a',
            COLORS['cache_miss']: '#dc2626'
        }
        return hover_map.get(color, color)
    
    def _on_enter(self, event):
        if self.button['state'] != 'disabled':
            self.button.configure(bg=self.hover_color)
    
    def _on_leave(self, event):
        if self.button['state'] != 'disabled':
            self.button.configure(bg=self.color)
    
    def pack(self, **kwargs):
        return self.button.pack(**kwargs)
    
    def config(self, **kwargs):
        return self.button.config(**kwargs)
    
    def configure(self, **kwargs):
        return self.button.configure(**kwargs)


class StatsPanel:
    """Statistics display panel"""
    
    def __init__(self, parent):
        self.frame = tk.Frame(parent, bg=COLORS['bg_tertiary'], relief="solid", bd=1)
        self.label = tk.Label(
            self.frame,
            text="📊 Score: 0 | 🎯 Hits: 0 | ❌ Misses: 0 | 📈 Hit Ratio: 0.00% | 🔄 Round: 0/15",
            font=STYLE_CONFIG['stats_font'],
            bg=COLORS['bg_tertiary'], 
            fg=COLORS['text_primary']
        )
        self.label.pack()
    
    def update_stats(self, stats):
        """Update statistics display"""
        streak_text = ""
        if stats['streak'] > 0:
            streak_text = f" | 🔥 Streak: {stats['streak']}"
        
        text = (
            f"📊 Score: {stats['score']} | "
            f"🎯 Hits: {stats['hits']} | "
            f"❌ Misses: {stats['misses']} | "
            f"📈 Hit Ratio: {stats['hit_ratio']:.1f}% | "
            f"🔄 Round: {stats['round']}/{stats['total_rounds']}"
            f"{streak_text}"
        )
        self.label.config(text=text)
    
    def pack(self, **kwargs):
        return self.frame.pack(**kwargs)


class RequestDisplay:
    """Current request and timer display"""
    
    def __init__(self, parent):
        self.frame = tk.Frame(parent, bg=COLORS['bg_secondary'], relief="ridge", bd=2)
        
        self.request_label = tk.Label(
            self.frame, text="🎯 Request: -",
            font=STYLE_CONFIG['header_font'],
            bg=COLORS['bg_secondary'], 
            fg=COLORS['warning']
        )
        self.request_label.pack()
        
        self.timer_label = tk.Label(
            self.frame, text="⏱️ Timer: -",
            font=STYLE_CONFIG['text_font'],
            bg=COLORS['bg_secondary'], 
            fg=COLORS['text_secondary']
        )
        self.timer_label.pack()
    
    def set_request(self, request):
        """Update request display"""
        self.request_label.config(
            text=f"🎯 Request: {request}", 
            fg=COLORS['warning']
        )
    
    def set_result_message(self, message, is_correct):
        """Display result message"""
        color = COLORS['cache_hit'] if is_correct else COLORS['error']
        self.request_label.config(text=message, fg=color)
    
    def set_ready_state(self):
        """Set to ready state"""
        self.request_label.config(text="🎯 Request: Ready!", fg=COLORS['success'])
        self.timer_label.config(text="⏱️ Timer: Ready")
    
    def update_timer(self, seconds):
        """Update timer display with color coding"""
        if seconds > 3:
            color = COLORS['success']
        elif seconds > 1:
            color = COLORS['warning']
        else:
            color = COLORS['error']
        
        self.timer_label.config(text=f"⏱️ Timer: {seconds}s", fg=color)
    
    def pack(self, **kwargs):
        return self.frame.pack(**kwargs)


class ControlPanel:
    """Main control panel with policy, cache size, and buttons"""
    
    def __init__(self, parent, on_start_game, on_next_request):
        self.frame = tk.Frame(parent, bg=COLORS['bg_primary'])
        
        # Left controls
        left_controls = tk.Frame(self.frame, bg=COLORS['bg_primary'])
        left_controls.pack(side="left")
        
        # Policy selection
        policy_frame = tk.Frame(left_controls, bg=COLORS['bg_primary'])
        policy_frame.pack(side="left", padx=(0, 15))
        
        tk.Label(policy_frame, text="Replacement Policy:",
                font=STYLE_CONFIG['text_font'],
                bg=COLORS['bg_primary'], 
                fg=COLORS['text_secondary']).pack()
        
        self.policy_var = tk.StringVar(value="LRU")
        self.policy_combo = ttk.Combobox(
            policy_frame, values=["LRU", "FIFO", "RANDOM"],
            textvariable=self.policy_var, width=12, state="readonly"
        )
        self.policy_combo.pack(pady=(5, 0))
        
        # Cache size selection
        size_frame = tk.Frame(left_controls, bg=COLORS['bg_primary'])
        size_frame.pack(side="left", padx=(0, 20))
        
        tk.Label(size_frame, text="Cache Size:",
                font=STYLE_CONFIG['text_font'],
                bg=COLORS['bg_primary'], 
                fg=COLORS['text_secondary']).pack()
        
        self.size_var = tk.IntVar(value=4)
        self.size_spin = tk.Spinbox(
            size_frame, from_=3, to=8, textvariable=self.size_var,
            width=8, font=STYLE_CONFIG['text_font'],
            bg=COLORS['bg_secondary'], fg=COLORS['text_primary'],
            buttonbackground=COLORS['bg_tertiary'],
            relief="flat", bd=1
        )
        self.size_spin.pack(pady=(5, 0))
        
        # Control buttons
        btn_frame = tk.Frame(left_controls, bg=COLORS['bg_primary'])
        btn_frame.pack(side="left", padx=(0, 25))
        
        self.start_btn = ModernButton(
            btn_frame, "🎮 Start Game", on_start_game, COLORS['success']
        )
        self.start_btn.pack(side="left", padx=(0, 10))
        
        self.next_btn = ModernButton(
            btn_frame, "➡️ Next Request", on_next_request, COLORS['accent']
        )
        self.next_btn.pack(side="left")
        
        # Request display (right side)
        self.request_display = RequestDisplay(self.frame)
        self.request_display.pack(side="right", padx=(20, 0), pady=5, ipadx=15, ipady=8)
    
    def get_policy(self):
        return self.policy_var.get()
    
    def get_cache_size(self):
        return self.size_var.get()
    
    def pack(self, **kwargs):
        return self.frame.pack(**kwargs)


class GuessButtons:
    """Hit/Miss prediction buttons"""
    
    def __init__(self, parent, on_hit_guess, on_miss_guess):
        self.frame = tk.Frame(parent, bg=COLORS['bg_primary'])
        
        # Title
        title_label = tk.Label(
            self.frame, text="Make your prediction:",
            font=STYLE_CONFIG['label_font'],
            bg=COLORS['bg_primary'], 
            fg=COLORS['text_secondary']
        )
        title_label.pack()
        
        # Button container
        btn_container = tk.Frame(self.frame, bg=COLORS['bg_primary'])
        btn_container.pack(pady=10)
        
        self.hit_btn = ModernButton(
            btn_container, "✅ CACHE HIT", on_hit_guess,
            COLORS['cache_hit'], width=15, state="disabled"
        )
        self.hit_btn.pack(side="left", padx=10)
        
        self.miss_btn = ModernButton(
            btn_container, "❌ CACHE MISS", on_miss_guess,
            COLORS['cache_miss'], width=15, state="disabled"
        )
        self.miss_btn.pack(side="left", padx=10)
    
    def enable_buttons(self):
        """Enable both guess buttons"""
        self.hit_btn.config(state="normal")
        self.miss_btn.config(state="normal")
    
    def disable_buttons(self):
        """Disable both guess buttons"""
        self.hit_btn.config(state="disabled")
        self.miss_btn.config(state="disabled")
    
    def pack(self, **kwargs):
        return self.frame.pack(**kwargs)


class EndGameDialog:
    """End game results dialog"""
    
    def __init__(self, parent, stats, rating, rating_color, on_close):
        self.window = tk.Toplevel(parent)
        self.window.title("🏆 Game Complete!")
        self.window.geometry("400x300")
        self.window.configure(bg=COLORS['bg_secondary'])
        self.window.resizable(False, False)
        
        # Center and modal
        self.window.transient(parent)
        self.window.grab_set()
        
        # Title
        title_label = tk.Label(
            self.window, text="🏆 Game Complete!",
            font=STYLE_CONFIG['end_game_title_font'],
            bg=COLORS['bg_secondary'], 
            fg=COLORS['text_primary']
        )
        title_label.pack(pady=20)
        
        # Stats frame
        stats_frame = tk.Frame(self.window, bg=COLORS['bg_primary'])
        stats_frame.pack(pady=10, padx=20, fill="x")
        
        stats_text = f"""
📊 Final Score: {stats['score']}
🎯 Hits: {stats['hits']}
❌ Misses: {stats['misses']}
📈 Hit Ratio: {stats['hit_ratio']:.1f}%
🔥 Best Streak: {stats['best_streak']}
🧠 Policy Used: {stats['policy']}
        """
        
        stats_label = tk.Label(
            stats_frame, text=stats_text.strip(),
            font=STYLE_CONFIG['label_font'],
            bg=COLORS['bg_primary'], 
            fg=COLORS['text_primary'],
            justify="left"
        )
        stats_label.pack(pady=15)
        
        # Performance rating
        rating_label = tk.Label(
            self.window, text=rating,
            font=STYLE_CONFIG['end_game_rating_font'],
            bg=COLORS['bg_secondary'], 
            fg=rating_color
        )
        rating_label.pack(pady=10)
        
        # Close button
        close_btn = ModernButton(
            self.window, "🎮 Play Again", on_close, COLORS['accent']
        )
        close_btn.pack(pady=20)