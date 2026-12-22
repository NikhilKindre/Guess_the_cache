# main.py - Main Application Entry Point

import tkinter as tk
from tkinter import ttk
from config import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS, STYLE_CONFIG, TIMER_SECONDS
from game_logic import CacheGame
from ui_components import (
    ModernButton, StatsPanel, ControlPanel, GuessButtons, EndGameDialog
)
from graphics import CacheGraphics


class CacheVisualizerApp(tk.Tk):
    """Main application class"""
    
    def __init__(self):
        super().__init__()
        self.title("🚀 Modern Cache Hit & Miss Visualizer")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(True, True)
        self.configure(bg=COLORS['bg_primary'])
        
        # Initialize game logic
        self.game = CacheGame()
        self.timer_after = None
        self.seconds_left = TIMER_SECONDS
        
        # Setup scrollable container
        self._create_scrollable_container()
        
        # Setup UI
        self._setup_styles()
        self._create_ui()
        self._setup_graphics()
    
    def _create_scrollable_container(self):
        """Create scrollable canvas container"""
        # Main canvas for scrolling
        self.main_canvas = tk.Canvas(self, bg=COLORS['bg_primary'], highlightthickness=0)
        self.main_canvas.pack(fill="both", expand=True, side="left")
        
        # Scrollbars
        vbar = tk.Scrollbar(self, orient="vertical", command=self.main_canvas.yview)
        vbar.pack(fill="y", side="right")
        hbar = tk.Scrollbar(self, orient="horizontal", command=self.main_canvas.xview)
        hbar.pack(fill="x", side="bottom")
        
        self.main_canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        
        # Scrollable frame
        self.main_frame = tk.Frame(self.main_canvas, bg=COLORS['bg_primary'])
        self.window_id = self.main_canvas.create_window((0, 0), window=self.main_frame, anchor="nw")
        
        # Bind resize events
        self.main_frame.bind("<Configure>", self._on_frame_configure)
        self.main_canvas.bind("<Configure>", self._on_canvas_configure)
    
    def _on_frame_configure(self, event):
        """Update scroll region when frame size changes"""
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        """Resize inner frame width with window"""
        self.main_canvas.itemconfig(self.window_id, width=event.width)
        
    def _setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass  # Fallback to default if clam not available
        
        # Modern combobox style
        style.configure('Modern.TCombobox',
                       fieldbackground=COLORS['bg_secondary'],
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       borderwidth=1,
                       focuscolor='none')
    
    def _create_ui(self):
        """Create the main UI structure"""
        # Header
        self._create_header()
        
        # Control panel
        self.control_panel = ControlPanel(
            self.main_frame, 
            self.on_start_game, 
            self.on_next_request
        )
        self.control_panel.pack(fill="x", padx=20, pady=10)
        
        # Stats panel
        self.stats_panel = StatsPanel(self.main_frame)
        self.stats_panel.pack(fill="x", padx=20, pady=10, ipady=10)
        
        # Guess buttons
        self.guess_buttons = GuessButtons(
            self.main_frame,
            lambda: self.on_guess("hit"),
            lambda: self.on_guess("miss")
        )
        self.guess_buttons.pack(fill="x", padx=20, pady=10)
        
        # Canvas area
        self._create_canvas_area()
    
    def _create_header(self):
        """Create application header"""
        header = tk.Frame(self.main_frame, bg=COLORS['bg_secondary'], height=80)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg=COLORS['bg_secondary'])
        title_frame.pack(expand=True, fill="both")
        
        title = tk.Label(
            title_frame, text="🧠 Cache Memory Simulator",
            font=STYLE_CONFIG['title_font'],
            bg=COLORS['bg_secondary'], 
            fg=COLORS['text_primary']
        )
        title.pack(pady=15)
    
    def _create_canvas_area(self):
        """Create the main canvas area"""
        canvas_frame = tk.Frame(
            self.main_frame, bg=COLORS['bg_primary'], 
            relief="sunken", bd=2
        )
        canvas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Calculate dynamic canvas height
        min_height = max(600, 200 + self.game.cache_size * 70)
        self.canvas = tk.Canvas(
            canvas_frame, bg=COLORS['bg_primary'], 
            highlightthickness=0, height=min_height
        )
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _setup_graphics(self):
        """Initialize graphics system"""
        self.graphics = CacheGraphics(self.canvas)
        self.graphics.set_cache_size(self.game.cache_size)
        self.graphics.draw_memory_grid()
        self.graphics.draw_cache_slots()
        self._update_display()
    
    def on_start_game(self):
        """Handle start game button"""
        cache_size = self.control_panel.get_cache_size()
        policy = self.control_panel.get_policy()
        
        # Start new game
        self.game.start_new_game(cache_size, policy)
        
        # Update canvas height for new cache size
        min_height = max(600, 200 + cache_size * 70)
        self.canvas.config(height=min_height)
        
        # Update graphics
        self.graphics.set_cache_size(cache_size)
        self.graphics.draw_cache_slots()
        self._update_display()
        
        # Reset UI state
        self.control_panel.request_display.set_ready_state()
        self.guess_buttons.disable_buttons()
        self.stats_panel.update_stats(self.game.get_stats())
        
        # Force layout update
        self.main_frame.update_idletasks()
        
        # Start game animation
        self.graphics.pulse_cache_area()
    
    def on_next_request(self):
        """Handle next request button"""
        if self.game.is_game_over():
            self._end_game()
            return
        
        # Advance round and generate request
        self.game.advance_round()
        request = self.game.generate_request()
        
        # Update UI
        self.control_panel.request_display.set_request(request)
        self.stats_panel.update_stats(self.game.get_stats())
        self.guess_buttons.enable_buttons()
        
        # Start timer
        self._start_timer()
        
        # Highlight requested memory cell
        self.graphics.highlight_memory_cell(request)
        self.after(2000, self.graphics.reset_memory_highlights)
    
    def on_guess(self, guess):
        """Handle hit/miss guess"""
        self._stop_timer()
        self.guess_buttons.disable_buttons()
        
        # Process guess through game logic
        result = self.game.process_guess(guess)
        
        # Show result message
        if result['result'] == 'hit':
            message = "✅ Correct! Cache HIT!" if result['correct'] else "❌ Wrong! Was Cache HIT"
            if result['slot'] is not None:
                self.graphics.flash_cache_slot(result['slot'], COLORS['cache_hit'])
        else:
            message = "✅ Correct! Cache MISS!" if result['correct'] else "❌ Wrong! Was Cache MISS"
            if result['victim'] is not None:
                # Animate block movement
                self.graphics.animate_memory_to_cache(
                    self.game.current_request,
                    result['slot'] if result['slot'] is not None else len(self.game.cache) - 1,
                    result['victim'],
                    self._update_display
                )
        
        self.control_panel.request_display.set_result_message(message, result['correct'])
        self.stats_panel.update_stats(self.game.get_stats())
        self._update_display()
        self.graphics.reset_memory_highlights()
    
    def _start_timer(self):
        """Start countdown timer"""
        self.seconds_left = TIMER_SECONDS
        self._tick_timer()
    
    def _tick_timer(self):
        """Update timer display"""
        self.control_panel.request_display.update_timer(self.seconds_left)
        
        if self.seconds_left <= 0:
            # Time's up - auto guess miss
            self.guess_buttons.disable_buttons()
            self.on_guess("miss")
            return
        
        self.seconds_left -= 1
        self.timer_after = self.after(1000, self._tick_timer)
    
    def _stop_timer(self):
        """Stop the countdown timer"""
        if self.timer_after:
            self.after_cancel(self.timer_after)
            self.timer_after = None
    
    def _update_display(self):
        """Update graphics display with current cache state"""
        self.graphics.update_cache_display(self.game.cache)
    
    def _end_game(self):
        """Handle game end"""
        stats = self.game.get_stats()
        rating, rating_color = self.game.get_performance_rating()
        
        # Show end game dialog
        EndGameDialog(
            self, stats, rating, rating_color,
            lambda: None  # Just close dialog
        )


def main():
    """Main entry point"""
    app = CacheVisualizerApp()
    app.mainloop()


if __name__ == "__main__":
    main()