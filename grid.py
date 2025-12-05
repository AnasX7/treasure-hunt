"""
Grid system for Treasure Hunt: Pathfinding Showdown.

This module provides:
- TileType enum for different terrain types
- Grid class for the game map with pathfinding support
- Map generation functions (random and predefined)
"""

import random
from enum import Enum, auto
from typing import Optional

from config import (
    GRID_ROWS, GRID_COLS,
    COST_EMPTY, COST_SWAMP, COST_WALL,
    WALL_PROBABILITY, SWAMP_PROBABILITY,
    MAX_MAP_GENERATION_ATTEMPTS
)


class TileType(Enum):
    """Represents the different types of tiles in the game grid."""
    EMPTY = auto()
    WALL = auto()
    SWAMP = auto()
    PLAYER_START = auto()
    AI_START = auto()
    TREASURE = auto()


class Grid:
    """
    Represents the game grid with tiles and provides pathfinding support.
    
    Attributes:
        rows: Number of rows in the grid.
        cols: Number of columns in the grid.
        tiles: 2D list of TileType values.
        player_start: Starting position for the player (row, col).
        ai_start: Starting position for the AI (row, col).
        treasure_pos: Position of the treasure (row, col).
    """
    
    def __init__(self, rows: int = GRID_ROWS, cols: int = GRID_COLS) -> None:
        """
        Initialize an empty grid.
        
        Args:
            rows: Number of rows in the grid.
            cols: Number of columns in the grid.
        """
        self.rows = rows
        self.cols = cols
        self.tiles: list[list[TileType]] = [
            [TileType.EMPTY for _ in range(cols)] for _ in range(rows)
        ]
        self.player_start: tuple[int, int] = (0, 0)
        self.ai_start: tuple[int, int] = (0, 0)
        self.treasure_pos: tuple[int, int] = (0, 0)
    
    def get_tile(self, row: int, col: int) -> TileType:
        """Get the tile type at the specified position."""
        if not self.is_in_bounds(row, col):
            return TileType.WALL
        return self.tiles[row][col]
    
    def set_tile(self, row: int, col: int, tile_type: TileType) -> None:
        """Set the tile type at the specified position."""
        if self.is_in_bounds(row, col):
            self.tiles[row][col] = tile_type
    
    def is_in_bounds(self, row: int, col: int) -> bool:
        """Check if the given position is within grid bounds."""
        return 0 <= row < self.rows and 0 <= col < self.cols
    
    def is_walkable(self, row: int, col: int) -> bool:
        """
        Check if a tile can be walked on.
        
        Args:
            row: Grid row.
            col: Grid column.
        
        Returns:
            True if the tile is walkable, False otherwise.
        """
        if not self.is_in_bounds(row, col):
            return False
        tile = self.tiles[row][col]
        return tile != TileType.WALL
    
    def get_cost(self, row: int, col: int) -> float:
        """
        Get the movement cost to enter a tile.
        
        Args:
            row: Grid row.
            col: Grid column.
        
        Returns:
            Movement cost as a float. Returns infinity for walls.
        """
        if not self.is_in_bounds(row, col):
            return COST_WALL
        
        tile = self.tiles[row][col]
        if tile == TileType.WALL:
            return COST_WALL
        elif tile == TileType.SWAMP:
            return COST_SWAMP
        else:
            return COST_EMPTY
    
    def neighbors(self, row: int, col: int) -> list[tuple[int, int]]:
        """
        Get walkable neighboring positions (4-directional movement).
        
        Args:
            row: Current row.
            col: Current column.
        
        Returns:
            List of (row, col) tuples for walkable neighbors.
        """
        result = []
        # Up, Down, Left, Right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if self.is_walkable(new_row, new_col):
                result.append((new_row, new_col))
        
        return result
    
    def copy(self) -> 'Grid':
        """Create a deep copy of the grid."""
        new_grid = Grid(self.rows, self.cols)
        new_grid.tiles = [[tile for tile in row] for row in self.tiles]
        new_grid.player_start = self.player_start
        new_grid.ai_start = self.ai_start
        new_grid.treasure_pos = self.treasure_pos
        return new_grid


def _is_path_exists(grid: Grid, start: tuple[int, int], goal: tuple[int, int]) -> bool:
    """
    Check if a path exists between start and goal using BFS.
    
    This is a simple connectivity check used during map generation.
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
    
    Returns:
        True if a path exists, False otherwise.
    """
    from collections import deque
    
    if start == goal:
        return True
    
    visited: set[tuple[int, int]] = set()
    queue: deque[tuple[int, int]] = deque([start])
    visited.add(start)
    
    while queue:
        current = queue.popleft()
        
        for neighbor in grid.neighbors(*current):
            if neighbor == goal:
                return True
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    
    return False


def generate_random_map(rows: int = GRID_ROWS, cols: int = GRID_COLS) -> Grid:
    """
    Generate a random map with guaranteed path from both starts to treasure.
    
    Creates a grid with random walls and swamps while ensuring that both
    the player and AI can reach the treasure.
    
    Args:
        rows: Number of rows in the grid.
        cols: Number of columns in the grid.
    
    Returns:
        A Grid object with a valid random map.
    """
    for attempt in range(MAX_MAP_GENERATION_ATTEMPTS):
        grid = Grid(rows, cols)
        
        # Generate random tiles
        for r in range(rows):
            for c in range(cols):
                rand_val = random.random()
                if rand_val < WALL_PROBABILITY:
                    grid.tiles[r][c] = TileType.WALL
                elif rand_val < WALL_PROBABILITY + SWAMP_PROBABILITY:
                    grid.tiles[r][c] = TileType.SWAMP
                else:
                    grid.tiles[r][c] = TileType.EMPTY
        
        # Place player start (bottom-left region)
        player_start = (rows - 2, 1)
        grid.tiles[player_start[0]][player_start[1]] = TileType.PLAYER_START
        grid.player_start = player_start
        
        # Place AI start (bottom-right region)
        ai_start = (rows - 2, cols - 2)
        grid.tiles[ai_start[0]][ai_start[1]] = TileType.AI_START
        grid.ai_start = ai_start
        
        # Place treasure (top-center region)
        treasure_pos = (1, cols // 2)
        grid.tiles[treasure_pos[0]][treasure_pos[1]] = TileType.TREASURE
        grid.treasure_pos = treasure_pos
        
        # Clear a small area around start positions
        for pos in [player_start, ai_start, treasure_pos]:
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    r, c = pos[0] + dr, pos[1] + dc
                    if grid.is_in_bounds(r, c):
                        tile = grid.get_tile(r, c)
                        if tile == TileType.WALL:
                            grid.tiles[r][c] = TileType.EMPTY
        
        # Restore the special tiles after clearing
        grid.tiles[player_start[0]][player_start[1]] = TileType.PLAYER_START
        grid.tiles[ai_start[0]][ai_start[1]] = TileType.AI_START
        grid.tiles[treasure_pos[0]][treasure_pos[1]] = TileType.TREASURE
        
        # Verify paths exist
        player_can_reach = _is_path_exists(grid, player_start, treasure_pos)
        ai_can_reach = _is_path_exists(grid, ai_start, treasure_pos)
        
        if player_can_reach and ai_can_reach:
            return grid
    
    # Fallback to predefined map if random generation fails
    return generate_predefined_map()


def generate_predefined_map() -> Grid:
    """
    Generate a predefined map for testing.
    
    Layout uses these characters:
    - '.' = EMPTY
    - '#' = WALL
    - '~' = SWAMP
    - 'P' = PLAYER_START
    - 'A' = AI_START
    - 'T' = TREASURE
    
    Returns:
        A Grid object with the predefined map.
    """
    # 25x25 predefined map
    map_layout = [
        "#########################",
        "#.....#.......#.........#",
        "#.###.#.#####.#.#######.#",
        "#.#.....#~~~#.#.#.....#.#",
        "#.#.###.#~~~#.#.#.###.#.#",
        "#.#...#.#~~~#...#.#T#.#.#",
        "#.###.#.#####.###.#.#.#.#",
        "#.....#.......#...#.#...#",
        "#####.#######.#.###.###.#",
        "#.....#.....#.#.........#",
        "#.###.#.###.#.#########.#",
        "#...#.#...#.#...........#",
        "#.#.#.###.#.###########.#",
        "#.#.#.....#...~~~~~...#.#",
        "#.#.#####.###.~~~~~.#.#.#",
        "#.#.......#...~~~~~.#.#.#",
        "#.#######.#.#######.#.#.#",
        "#.........#.#.......#.#.#",
        "#.#########.#.#####.#.#.#",
        "#...........#.....#.#.#.#",
        "#.###########.###.#.#.#.#",
        "#.#...........#...#.#...#",
        "#.#.###########.###.###.#",
        "#P#...........#.......#A#",
        "#########################",
    ]
    
    rows = len(map_layout)
    cols = len(map_layout[0])
    grid = Grid(rows, cols)
    
    char_to_tile = {
        '.': TileType.EMPTY,
        '#': TileType.WALL,
        '~': TileType.SWAMP,
        'P': TileType.PLAYER_START,
        'A': TileType.AI_START,
        'T': TileType.TREASURE,
    }
    
    for r, row in enumerate(map_layout):
        for c, char in enumerate(row):
            tile_type = char_to_tile.get(char, TileType.EMPTY)
            grid.tiles[r][c] = tile_type
            
            if tile_type == TileType.PLAYER_START:
                grid.player_start = (r, c)
            elif tile_type == TileType.AI_START:
                grid.ai_start = (r, c)
            elif tile_type == TileType.TREASURE:
                grid.treasure_pos = (r, c)
    
    return grid
