# config.py - Configuration and Constants

# Window dimensions
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Game settings
DEFAULT_CACHE_SIZE = 4
MIN_CACHE_SIZE = 3
MAX_CACHE_SIZE = 8
TOTAL_ROUNDS = 15
TIMER_SECONDS = 5
MEMORY_ITEMS = list(range(1, 21))

# Scoring system
CORRECT_GUESS_SCORE = 10
STREAK_BONUS_SCORE = 20
STREAK_BONUS_INTERVAL = 3
WRONG_GUESS_PENALTY = -5

# UI Layout constants
CACHE_SLOT_WIDTH = 140
CACHE_SLOT_HEIGHT = 55
CACHE_SLOT_GAP = 15
CACHE_START_X = 80
CACHE_START_Y = 100

MEMORY_CELL_WIDTH = 65
MEMORY_CELL_HEIGHT = 65
MEMORY_CELL_GAP = 8
MEMORY_START_X = 550
MEMORY_START_Y = 100
MEMORY_GRID_COLUMNS = 5

# Animation settings
ANIMATION_STEPS = 25
ANIMATION_DELAY = 20
FLASH_DURATION = 150
PULSE_COUNT = 3

# Color scheme
COLORS = {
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

# Style configurations
STYLE_CONFIG = {
    'title_font': ("Segoe UI", 20, "bold"),
    'header_font': ("Segoe UI", 14, "bold"),
    'label_font': ("Segoe UI", 12, "bold"),
    'text_font': ("Segoe UI", 10, "bold"),
    'small_font': ("Segoe UI", 8),
    'stats_font': ("Segoe UI", 11, "bold"),
    'end_game_title_font': ("Segoe UI", 18, "bold"),
    'end_game_rating_font': ("Segoe UI", 14, "bold")
}