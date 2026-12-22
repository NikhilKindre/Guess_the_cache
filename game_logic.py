# game_logic.py - Core Game Logic

import random
from config import (
    DEFAULT_CACHE_SIZE, TOTAL_ROUNDS, MEMORY_ITEMS,
    CORRECT_GUESS_SCORE, STREAK_BONUS_SCORE, STREAK_BONUS_INTERVAL, WRONG_GUESS_PENALTY
)


class CacheGame:
    """Core game logic for cache simulation"""
    
    def __init__(self):
        self.reset_game()
    
    def reset_game(self):
        """Reset all game state to initial values"""
        self.cache_size = DEFAULT_CACHE_SIZE
        self.cache = []
        self.order = []  # for LRU/FIFO tracking
        self.freq = {}   # for LFU (future use)
        self.policy = "LRU"
        self.round = 0
        self.score = 0
        self.hits = 0
        self.misses = 0
        self.streak = 0
        self.best_streak = 0
        self.current_request = None
        self.history = []  # for request generation patterns
    
    def start_new_game(self, cache_size, policy="LRU"):
        """Initialize a new game with specified parameters"""
        self.cache_size = cache_size
        self.policy = policy
        self.cache = random.sample(MEMORY_ITEMS, self.cache_size)
        self.order = self.cache.copy()
        self.freq = {block: 1 for block in self.cache}
        self.round = 0
        self.score = 0
        self.hits = 0
        self.misses = 0
        self.streak = 0
        self.best_streak = 0
        self.history = []
    
    def generate_request(self):
        """Generate next memory request with realistic patterns"""
        # 60% chance to reuse recent requests (temporal locality)
        if self.history and random.random() < 0.6:
            pool = self.history[-5:]  # Recent requests
            request = random.choice(pool)
        else:
            request = random.choice(MEMORY_ITEMS)
        
        self.history.append(request)
        self.current_request = request
        return request
    
    def is_cache_hit(self, request=None):
        """Check if request results in cache hit"""
        if request is None:
            request = self.current_request
        return request in self.cache
    
    def process_guess(self, guess, request=None):
        """Process user's hit/miss guess and return result"""
        if request is None:
            request = self.current_request
        
        actual_result = "hit" if self.is_cache_hit(request) else "miss"
        correct_guess = (guess == actual_result)
        
        if actual_result == "hit":
            self.hits += 1
            self._update_cache_on_hit(request)
        else:
            self.misses += 1
            victim = self._update_cache_on_miss(request)
            return {
                'result': actual_result,
                'correct': correct_guess,
                'victim': victim,
                'slot': self.cache.index(request) if request in self.cache else None
            }
        
        self._update_score(correct_guess)
        
        return {
            'result': actual_result,
            'correct': correct_guess,
            'slot': self.cache.index(request) if request in self.cache else None,
            'victim': None
        }
    
    def _update_cache_on_hit(self, request):
        """Update cache state when hit occurs"""
        if self.policy == "LRU":
            # Move to end (most recently used)
            try:
                self.order.remove(request)
                self.order.append(request)
            except ValueError:
                pass
    
    def _update_cache_on_miss(self, request):
        """Update cache state when miss occurs and return victim"""
        victim = None
        
        if len(self.cache) < self.cache_size:
            # Cache not full, just add
            self.cache.append(request)
            self.order.append(request)
        else:
            # Cache full, need replacement
            victim = self._choose_victim()
            victim_slot = self.cache.index(victim)
            
            # Replace victim with new request
            self.cache[victim_slot] = request
            
            # Update order tracking
            try:
                self.order.remove(victim)
            except ValueError:
                pass
            
            if request not in self.order:
                self.order.append(request)
        
        return victim
    
    def _choose_victim(self):
        """Choose victim based on replacement policy"""
        if not self.cache:
            return None
            
        if self.policy == "FIFO":
            return self.order[0] if self.order else self.cache[0]
        elif self.policy == "LRU":
            return self.order[0] if self.order else self.cache[0]
        elif self.policy == "RANDOM":
            return random.choice(self.cache)
        else:
            return self.order[0] if self.order else self.cache[0]
    
    def _update_score(self, correct_guess):
        """Update score based on guess correctness"""
        if correct_guess:
            self.score += CORRECT_GUESS_SCORE
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            
            # Streak bonus
            if self.streak % STREAK_BONUS_INTERVAL == 0:
                self.score += STREAK_BONUS_SCORE
        else:
            self.score += WRONG_GUESS_PENALTY
            self.streak = 0
    
    def advance_round(self):
        """Advance to next round"""
        self.round += 1
        return self.round
    
    def is_game_over(self):
        """Check if game is finished"""
        return self.round >= TOTAL_ROUNDS
    
    def get_stats(self):
        """Get current game statistics"""
        total_guesses = max(1, self.hits + self.misses)
        hit_ratio = (self.hits / total_guesses) * 100
        
        return {
            'score': self.score,
            'hits': self.hits,
            'misses': self.misses,
            'hit_ratio': hit_ratio,
            'round': self.round,
            'total_rounds': TOTAL_ROUNDS,
            'streak': self.streak,
            'best_streak': self.best_streak,
            'policy': self.policy
        }
    
    def get_performance_rating(self):
        """Get performance rating based on hit ratio"""
        stats = self.get_stats()
        ratio = stats['hit_ratio']
        
        if ratio >= 80:
            return "🌟 Excellent!", "#10b981"
        elif ratio >= 60:
            return "👍 Good Job!", "#f59e0b"
        else:
            return "🤔 Keep Practicing!", "#ef4444"