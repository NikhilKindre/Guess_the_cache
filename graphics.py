# graphics.py - Canvas Graphics and Animations

import tkinter as tk
from config import ( 
    COLORS, STYLE_CONFIG, CACHE_SLOT_WIDTH, CACHE_SLOT_HEIGHT, CACHE_SLOT_GAP,
    CACHE_START_X, CACHE_START_Y, MEMORY_CELL_WIDTH, MEMORY_CELL_HEIGHT,
    MEMORY_CELL_GAP, MEMORY_START_X, MEMORY_START_Y, MEMORY_GRID_COLUMNS,
    ANIMATION_STEPS, ANIMATION_DELAY, FLASH_DURATION, PULSE_COUNT, MEMORY_ITEMS 
    )


class CacheGraphics:
    """Handles all canvas graphics and animations"""
    
    def __init__(self, canvas):
        self.canvas = canvas
        self.mem_pos = {}  # Memory cell positions and references
        self.cache_slots = []  # Cache slot references
        self.cache_size = 4
        self.cache_data = []
        
        # Animation state
        self.animation_queue = []
        self.is_animating = False
    
    def set_cache_size(self, size):
        """Update cache size and redraw if necessary"""
        self.cache_size = size
    
    def draw_memory_grid(self):
        """Draw the main memory grid"""
        self.mem_pos = {}
        
        # Title
        self.canvas.create_text(
            MEMORY_START_X + 2.5 * (MEMORY_CELL_WIDTH + MEMORY_CELL_GAP), 
            60,
            text="💾 Main Memory",
            fill=COLORS['text_primary'],
            font=STYLE_CONFIG['header_font']
        )
        
        # Background area
        grid_width = MEMORY_GRID_COLUMNS * (MEMORY_CELL_WIDTH + MEMORY_CELL_GAP)
        grid_height = 4 * (MEMORY_CELL_HEIGHT + MEMORY_CELL_GAP)
        
        self.canvas.create_rectangle(
            MEMORY_START_X - 20, MEMORY_START_Y - 20,
            MEMORY_START_X + grid_width, MEMORY_START_Y + grid_height + 20,
            fill=COLORS['bg_secondary'], outline=COLORS['bg_tertiary'], width=2
        )
        
        # Draw memory cells
        for i, val in enumerate(MEMORY_ITEMS):
            row, col = divmod(i, MEMORY_GRID_COLUMNS)
            x = MEMORY_START_X + col * (MEMORY_CELL_WIDTH + MEMORY_CELL_GAP)
            y = MEMORY_START_Y + row * (MEMORY_CELL_HEIGHT + MEMORY_CELL_GAP)
            
            # Main cell rectangle
            rect = self.canvas.create_rectangle(
                x, y, x + MEMORY_CELL_WIDTH, y + MEMORY_CELL_HEIGHT,
                fill=COLORS['memory_cell'], outline=COLORS['text_muted'], width=2
            )
            
            # Inner border for depth
            inner_rect = self.canvas.create_rectangle(
                x + 2, y + 2, x + MEMORY_CELL_WIDTH - 2, y + MEMORY_CELL_HEIGHT - 2,
                fill="", outline=COLORS['bg_tertiary'], width=1
            )
            
            # Cell value text
            text = self.canvas.create_text(
                x + MEMORY_CELL_WIDTH / 2, y + MEMORY_CELL_HEIGHT / 2,
                text=str(val), fill=COLORS['text_primary'], 
                font=STYLE_CONFIG['label_font']
            )
            
            self.mem_pos[val] = (x, y, rect, text, inner_rect)
    
    def draw_cache_slots(self):
        """Draw cache memory slots"""
        self.canvas.delete("cache")
        self.cache_slots = []
        
        # Title
        self.canvas.create_text(
            CACHE_START_X + CACHE_SLOT_WIDTH / 2, 60,
            text="⚡ Cache Memory",
            fill=COLORS['text_primary'],
            font=STYLE_CONFIG['header_font'], tags="cache"
        )
        
        # Background area
        cache_height = self.cache_size * (CACHE_SLOT_HEIGHT + CACHE_SLOT_GAP)
        self.canvas.create_rectangle(
            CACHE_START_X - 20, CACHE_START_Y - 20,
            CACHE_START_X + CACHE_SLOT_WIDTH + 20,
            CACHE_START_Y + cache_height + 10,
            fill=COLORS['bg_secondary'], outline=COLORS['accent'], width=3, tags="cache"
        )
        
        # Draw cache slots
        for i in range(self.cache_size):
            x = CACHE_START_X
            y = CACHE_START_Y + i * (CACHE_SLOT_HEIGHT + CACHE_SLOT_GAP)
            
            # Shadow for depth effect
            shadow = self.canvas.create_rectangle(
                x + 3, y + 3, x + CACHE_SLOT_WIDTH + 3, y + CACHE_SLOT_HEIGHT + 3,
                fill="#000000", outline="", tags="cache"
            )
            
            # Main slot rectangle
            rect = self.canvas.create_rectangle(
                x, y, x + CACHE_SLOT_WIDTH, y + CACHE_SLOT_HEIGHT,
                fill=COLORS['cache_slot'], outline=COLORS['bg_tertiary'], 
                width=2, tags="cache"
            )
            
            # Slot number
            slot_num = self.canvas.create_text(
                x + 15, y + CACHE_SLOT_HEIGHT / 2, text=f"#{i+1}",
                fill=COLORS['text_muted'], font=STYLE_CONFIG['small_font'], tags="cache"
            )
            
            # Slot content text
            text = self.canvas.create_text(
                x + CACHE_SLOT_WIDTH / 2 + 10, y + CACHE_SLOT_HEIGHT / 2,
                text="empty", fill=COLORS['text_muted'],
                font=STYLE_CONFIG['label_font'], tags="cache"
            )
            
            self.cache_slots.append((x, y, rect, text, shadow, slot_num))
    
    def update_cache_display(self, cache_data):
        """Update cache slot contents"""
        self.cache_data = cache_data
        
        for i, slot in enumerate(self.cache_slots):
            _, _, rect, text, shadow, slot_num = slot
            
            if i < len(cache_data) and cache_data[i] is not None:
                # Slot has data
                self.canvas.itemconfig(text, text=str(cache_data[i]), 
                                     fill=COLORS['text_primary'])
                self.canvas.itemconfig(rect, fill=COLORS['accent'], 
                                     outline=COLORS['text_primary'])
            else:
                # Empty slot
                self.canvas.itemconfig(text, text="empty"),