# Configuration constants for Treasure Hunt: Pathfinding Showdown
"""
This module contains all game configuration constants including:
- Window and grid settings
- Color definitions
- Movement costs
- Game parameters
"""

from typing import Final

# =============================================================================
# Window & Grid Settings
# =============================================================================
WINDOW_WIDTH: Final[int] = 800
WINDOW_HEIGHT: Final[int] = 800

GRID_COLS: Final[int] = 25
GRID_ROWS: Final[int] = 25
CELL_SIZE: Final[int] = 32  # 25 * 32 = 800px

# =============================================================================
# Color Definitions (RGB)
# =============================================================================

# Tile colors
COLOR_EMPTY: Final[tuple[int, int, int]] = (240, 240, 240)  # Light gray
COLOR_WALL: Final[tuple[int, int, int]] = (40, 40, 40)      # Dark gray/black
COLOR_SWAMP: Final[tuple[int, int, int]] = (139, 69, 19)    # Brown/mud
COLOR_TREASURE: Final[tuple[int, int, int]] = (255, 215, 0) # Gold

# Start position markers
COLOR_PLAYER_START: Final[tuple[int, int, int]] = (100, 149, 237)  # Cornflower blue
COLOR_AI_START: Final[tuple[int, int, int]] = (255, 99, 71)        # Tomato red

# Entity colors
COLOR_PLAYER: Final[tuple[int, int, int]] = (30, 144, 255)   # Dodger blue
COLOR_AI: Final[tuple[int, int, int]] = (220, 20, 60)        # Crimson

# Grid line color
COLOR_GRID_LINE: Final[tuple[int, int, int]] = (200, 200, 200)

# Visualization colors
COLOR_VISITED: Final[tuple[int, int, int, int]] = (173, 216, 230, 150)  # Light blue, semi-transparent
COLOR_PATH: Final[tuple[int, int, int, int]] = (50, 205, 50, 200)       # Lime green, semi-transparent
COLOR_FRONTIER: Final[tuple[int, int, int, int]] = (255, 182, 193, 150) # Light pink, semi-transparent

# UI colors
COLOR_BACKGROUND: Final[tuple[int, int, int]] = (30, 30, 30)
COLOR_TEXT: Final[tuple[int, int, int]] = (255, 255, 255)
COLOR_TEXT_HIGHLIGHT: Final[tuple[int, int, int]] = (255, 215, 0)
COLOR_TEXT_SECONDARY: Final[tuple[int, int, int]] = (180, 180, 180)
COLOR_OVERLAY: Final[tuple[int, int, int, int]] = (0, 0, 0, 180)

# =============================================================================
# Movement Costs
# =============================================================================
COST_EMPTY: Final[int] = 1
COST_SWAMP: Final[int] = 3
COST_WALL: Final[float] = float('inf')  # Impassable

# =============================================================================
# Game Parameters
# =============================================================================
FPS: Final[int] = 60

# AI movement speed (frames between each step)
AI_MOVE_DELAY: Final[int] = 10  # AI moves every 10 frames

# Map generation parameters
WALL_PROBABILITY: Final[float] = 0.20  # 20% chance for walls
SWAMP_PROBABILITY: Final[float] = 0.15  # 15% chance for swamps
MAX_MAP_GENERATION_ATTEMPTS: Final[int] = 100

# =============================================================================
# Algorithm Names
# =============================================================================
ALGORITHM_NAMES: Final[dict[int, str]] = {
    1: "BFS",
    2: "DFS",
    3: "UCS",
    4: "A*",
    5: "Greedy Best-First"
}

# Font settings
FONT_SIZE_LARGE: Final[int] = 48
FONT_SIZE_MEDIUM: Final[int] = 28
FONT_SIZE_SMALL: Final[int] = 18
