"""
Utility functions for Treasure Hunt: Pathfinding Showdown.

Provides coordinate conversion helpers between grid and pixel space.
"""

from config import CELL_SIZE


def grid_to_pixel(row: int, col: int) -> tuple[int, int]:
    """
    Convert grid coordinates to pixel coordinates (top-left corner of cell).
    
    Args:
        row: Grid row index (0-indexed from top).
        col: Grid column index (0-indexed from left).
    
    Returns:
        Tuple of (x, y) pixel coordinates.
    """
    x = col * CELL_SIZE
    y = row * CELL_SIZE
    return x, y


def grid_to_pixel_center(row: int, col: int) -> tuple[int, int]:
    """
    Convert grid coordinates to pixel coordinates (center of cell).
    
    Args:
        row: Grid row index.
        col: Grid column index.
    
    Returns:
        Tuple of (x, y) pixel coordinates at cell center.
    """
    x = col * CELL_SIZE + CELL_SIZE // 2
    y = row * CELL_SIZE + CELL_SIZE // 2
    return x, y


def pixel_to_grid(x: int, y: int) -> tuple[int, int]:
    """
    Convert pixel coordinates to grid coordinates.
    
    Args:
        x: Pixel x coordinate.
        y: Pixel y coordinate.
    
    Returns:
        Tuple of (row, col) grid coordinates.
    """
    row = y // CELL_SIZE
    col = x // CELL_SIZE
    return row, col
