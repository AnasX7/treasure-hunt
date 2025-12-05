"""
Game entities for Treasure Hunt: Pathfinding Showdown.

This module provides:
- Player class: Human-controlled entity
- AIPlayer class: AI-controlled entity that uses pathfinding
"""

from typing import Optional

import pygame

from config import (
    CELL_SIZE,
    COLOR_PLAYER, COLOR_AI,
    AI_MOVE_DELAY,
    ALGORITHM_NAMES
)
from grid import Grid
from search import SearchResult, run_search
from utils import grid_to_pixel


class Player:
    """
    Human-controlled player entity.
    
    The player moves one tile at a time using keyboard input.
    Movement is blocked by wall tiles.
    
    Attributes:
        row: Current row position on the grid.
        col: Current column position on the grid.
        color: RGB color tuple for rendering.
    """
    
    def __init__(self, start_pos: tuple[int, int]) -> None:
        """
        Initialize the player at the given position.
        
        Args:
            start_pos: Starting position as (row, col).
        """
        self.row: int = start_pos[0]
        self.col: int = start_pos[1]
        self.color: tuple[int, int, int] = COLOR_PLAYER
    
    @property
    def position(self) -> tuple[int, int]:
        """Get current position as (row, col)."""
        return (self.row, self.col)
    
    def move(self, direction: str, grid: Grid) -> bool:
        """
        Attempt to move the player in the specified direction.
        
        Args:
            direction: One of 'up', 'down', 'left', 'right'.
            grid: The game grid to check for valid movement.
        
        Returns:
            True if the move was successful, False if blocked.
        """
        # Calculate new position based on direction
        delta = {
            'up': (-1, 0),
            'down': (1, 0),
            'left': (0, -1),
            'right': (0, 1)
        }
        
        if direction not in delta:
            return False
        
        dr, dc = delta[direction]
        new_row = self.row + dr
        new_col = self.col + dc
        
        # Check if the new position is walkable
        if grid.is_walkable(new_row, new_col):
            self.row = new_row
            self.col = new_col
            return True
        
        return False
    
    def reset(self, start_pos: tuple[int, int]) -> None:
        """Reset the player to the starting position."""
        self.row = start_pos[0]
        self.col = start_pos[1]
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Draw the player on the given surface.
        
        Renders as a filled circle within the cell.
        
        Args:
            surface: Pygame surface to draw on.
        """
        x, y = grid_to_pixel(self.row, self.col)
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 4
        
        # Draw player as a circle
        pygame.draw.circle(surface, self.color, (center_x, center_y), radius)
        
        # Draw a border for visibility
        pygame.draw.circle(surface, (255, 255, 255), (center_x, center_y), radius, 2)


class AIPlayer:
    """
    AI-controlled player that uses pathfinding algorithms.
    
    The AI computes a path to the treasure using a selected algorithm
    and moves along the path step by step.
    
    Attributes:
        row: Current row position on the grid.
        col: Current column position on the grid.
        color: RGB color tuple for rendering.
        algorithm: Current algorithm number (1-5).
        current_path: Computed path to the goal.
        visited: Nodes visited during the last search.
        path_cost: Total cost of the current path.
        path_index: Current position along the path.
        move_timer: Frames until next movement.
    """
    
    def __init__(self, start_pos: tuple[int, int], algorithm: int = 4) -> None:
        """
        Initialize the AI at the given position.
        
        Args:
            start_pos: Starting position as (row, col).
            algorithm: Algorithm number (1=BFS, 2=DFS, 3=UCS, 4=A*, 5=Greedy).
        """
        self.row: int = start_pos[0]
        self.col: int = start_pos[1]
        self.color: tuple[int, int, int] = COLOR_AI
        self.algorithm: int = algorithm
        
        # Pathfinding state
        self.current_path: list[tuple[int, int]] = []
        self.visited: list[tuple[int, int]] = []
        self.path_cost: float = 0.0
        self.path_index: int = 0
        self.has_path: bool = False
        
        # Movement timing
        self.move_timer: int = 0
    
    @property
    def position(self) -> tuple[int, int]:
        """Get current position as (row, col)."""
        return (self.row, self.col)
    
    @property
    def algorithm_name(self) -> str:
        """Get the display name of the current algorithm."""
        return ALGORITHM_NAMES.get(self.algorithm, "Unknown")
    
    @property
    def nodes_expanded(self) -> int:
        """Get the number of nodes expanded in the last search."""
        return len(self.visited)
    
    def compute_path(self, grid: Grid, goal: tuple[int, int]) -> bool:
        """
        Compute a path from current position to the goal.
        
        Uses the currently selected algorithm.
        
        Args:
            grid: The game grid.
            goal: Target position (row, col).
        
        Returns:
            True if a path was found, False otherwise.
        """
        result: SearchResult = run_search(
            self.algorithm,
            grid,
            self.position,
            goal
        )
        
        self.current_path = result.path
        self.visited = result.visited_order
        self.path_cost = result.cost
        self.path_index = 0
        self.has_path = result.success
        
        return result.success
    
    def update(self) -> Optional[tuple[int, int]]:
        """
        Update the AI, potentially moving to the next path position.
        
        Called once per frame. Uses move_timer to control movement speed.
        
        Returns:
            The new position if the AI moved, None otherwise.
        """
        if not self.has_path or not self.current_path:
            return None
        
        # Check if we've reached the end of the path
        if self.path_index >= len(self.current_path):
            return None
        
        # Update move timer
        self.move_timer += 1
        if self.move_timer < AI_MOVE_DELAY:
            return None
        
        self.move_timer = 0
        
        # Move to next position on path
        self.path_index += 1
        if self.path_index < len(self.current_path):
            next_pos = self.current_path[self.path_index]
            self.row = next_pos[0]
            self.col = next_pos[1]
            return next_pos
        
        return None
    
    def reset(self, start_pos: tuple[int, int]) -> None:
        """Reset the AI to the starting position and clear path."""
        self.row = start_pos[0]
        self.col = start_pos[1]
        self.current_path = []
        self.visited = []
        self.path_cost = 0.0
        self.path_index = 0
        self.has_path = False
        self.move_timer = 0
    
    def set_algorithm(self, algorithm: int) -> None:
        """
        Set the pathfinding algorithm.
        
        Args:
            algorithm: Algorithm number (1-5).
        """
        if 1 <= algorithm <= 5:
            self.algorithm = algorithm
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Draw the AI on the given surface.
        
        Renders as a filled diamond/square within the cell.
        
        Args:
            surface: Pygame surface to draw on.
        """
        x, y = grid_to_pixel(self.row, self.col)
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        size = CELL_SIZE // 2 - 4
        
        # Draw AI as a diamond shape
        points = [
            (center_x, center_y - size),  # Top
            (center_x + size, center_y),  # Right
            (center_x, center_y + size),  # Bottom
            (center_x - size, center_y),  # Left
        ]
        pygame.draw.polygon(surface, self.color, points)
        
        # Draw a border for visibility
        pygame.draw.polygon(surface, (255, 255, 255), points, 2)
