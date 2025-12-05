"""
UI rendering for Treasure Hunt: Pathfinding Showdown.

This module provides functions for rendering:
- Main menu
- In-game HUD
- Game over screen
- Search visualization (visited nodes and path)
"""

from typing import Optional

import pygame

from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    CELL_SIZE,
    COLOR_BACKGROUND, COLOR_TEXT, COLOR_TEXT_HIGHLIGHT, COLOR_TEXT_SECONDARY,
    COLOR_OVERLAY, COLOR_VISITED, COLOR_PATH,
    ALGORITHM_NAMES,
    FONT_SIZE_LARGE, FONT_SIZE_MEDIUM, FONT_SIZE_SMALL
)
from utils import grid_to_pixel


# Font cache to avoid recreating fonts every frame
_fonts: dict[int, pygame.font.Font] = {}


def get_font(size: int) -> pygame.font.Font:
    """
    Get or create a font of the specified size.
    
    Caches fonts for reuse.
    
    Args:
        size: Font size in pixels.
    
    Returns:
        Pygame font object.
    """
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont("Arial", size)
    return _fonts[size]


def render_main_menu(
    surface: pygame.Surface,
    selected_algorithm: int
) -> None:
    """
    Render the main menu screen.
    
    Shows title, instructions, algorithm selection, and start prompt.
    
    Args:
        surface: Pygame surface to draw on.
        selected_algorithm: Currently selected algorithm number (1-5).
    """
    # Fill background
    surface.fill(COLOR_BACKGROUND)
    
    # Fonts
    font_large = get_font(FONT_SIZE_LARGE)
    font_medium = get_font(FONT_SIZE_MEDIUM)
    font_small = get_font(FONT_SIZE_SMALL)
    
    # Title
    title_text = font_large.render("Treasure Hunt", True, COLOR_TEXT_HIGHLIGHT)
    subtitle_text = font_medium.render("Pathfinding Showdown", True, COLOR_TEXT)
    
    title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 80))
    subtitle_rect = subtitle_text.get_rect(center=(WINDOW_WIDTH // 2, 130))
    
    surface.blit(title_text, title_rect)
    surface.blit(subtitle_text, subtitle_rect)
    
    # Description
    desc_lines = [
        "Race against an AI to reach the treasure!",
        "Navigate through walls and swamps to win.",
        "",
        "The AI uses pathfinding algorithms to find its way."
    ]
    
    y = 190
    for line in desc_lines:
        text = font_small.render(line, True, COLOR_TEXT_SECONDARY)
        rect = text.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text, rect)
        y += 25
    
    # Algorithm selection header
    algo_header = font_medium.render("Select AI Algorithm:", True, COLOR_TEXT)
    algo_rect = algo_header.get_rect(center=(WINDOW_WIDTH // 2, 320))
    surface.blit(algo_header, algo_rect)
    
    # Algorithm options
    y = 370
    for key, name in ALGORITHM_NAMES.items():
        # Highlight selected algorithm
        if key == selected_algorithm:
            color = COLOR_TEXT_HIGHLIGHT
            prefix = "> "
            suffix = " <"
        else:
            color = COLOR_TEXT_SECONDARY
            prefix = "  "
            suffix = "  "
        
        text = font_small.render(f"{prefix}{key}: {name}{suffix}", True, color)
        rect = text.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text, rect)
        y += 30
    
    # Controls section
    controls_header = font_medium.render("Controls:", True, COLOR_TEXT)
    controls_rect = controls_header.get_rect(center=(WINDOW_WIDTH // 2, 560))
    surface.blit(controls_header, controls_rect)
    
    control_lines = [
        "Arrow Keys / WASD: Move player",
        "1-5: Select algorithm",
        "R: Restart level | M: Main menu",
        "G: Generate new map | P: Predefined map",
        "ESC: Quit game"
    ]
    
    y = 600
    for line in control_lines:
        text = font_small.render(line, True, COLOR_TEXT_SECONDARY)
        rect = text.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text, rect)
        y += 25
    
    # Start prompt
    start_text = font_medium.render("Press ENTER or SPACE to Start", True, COLOR_TEXT_HIGHLIGHT)
    start_rect = start_text.get_rect(center=(WINDOW_WIDTH // 2, 750))
    surface.blit(start_text, start_rect)


def render_hud(
    surface: pygame.Surface,
    algorithm_name: str,
    path_cost: float,
    nodes_expanded: int,
    path_found: bool
) -> None:
    """
    Render the in-game HUD overlay.
    
    Shows algorithm info, path stats, and controls hint.
    
    Args:
        surface: Pygame surface to draw on.
        algorithm_name: Name of the current AI algorithm.
        path_cost: Total cost of the AI's path.
        nodes_expanded: Number of nodes the AI explored.
        path_found: Whether a valid path exists.
    """
    font = get_font(FONT_SIZE_SMALL)
    
    # Create semi-transparent background for HUD
    hud_height = 30
    hud_surface = pygame.Surface((WINDOW_WIDTH, hud_height), pygame.SRCALPHA)
    hud_surface.fill((0, 0, 0, 180))
    surface.blit(hud_surface, (0, WINDOW_HEIGHT - hud_height))
    
    # Left side: Algorithm info
    if path_found:
        info_text = f"AI: {algorithm_name} | Cost: {path_cost:.1f} | Nodes: {nodes_expanded}"
    else:
        info_text = f"AI: {algorithm_name} | No path found!"
    
    info_render = font.render(info_text, True, COLOR_TEXT)
    surface.blit(info_render, (10, WINDOW_HEIGHT - 25))
    
    # Right side: Controls hint
    controls_text = "Arrows: Move | R: Restart | M: Menu"
    controls_render = font.render(controls_text, True, COLOR_TEXT_SECONDARY)
    controls_rect = controls_render.get_rect(right=WINDOW_WIDTH - 10, top=WINDOW_HEIGHT - 25)
    surface.blit(controls_render, controls_rect)


def render_game_over(
    surface: pygame.Surface,
    winner: str,
    algorithm_name: str,
    path_cost: float,
    nodes_expanded: int
) -> None:
    """
    Render the game over overlay.
    
    Shows winner, stats, and restart options.
    
    Args:
        surface: Pygame surface to draw on.
        winner: Either "Player", "AI", or "Draw".
        algorithm_name: Name of the AI algorithm used.
        path_cost: Total cost of the AI's path.
        nodes_expanded: Number of nodes the AI explored.
    """
    # Semi-transparent overlay
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_OVERLAY)
    surface.blit(overlay, (0, 0))
    
    # Fonts
    font_large = get_font(FONT_SIZE_LARGE)
    font_medium = get_font(FONT_SIZE_MEDIUM)
    font_small = get_font(FONT_SIZE_SMALL)
    
    # Winner message
    if winner == "Player":
        message = "You Win!"
        color = (50, 205, 50)  # Green
    elif winner == "AI":
        message = "AI Wins!"
        color = (220, 20, 60)  # Red
    else:
        message = "It's a Draw!"
        color = COLOR_TEXT_HIGHLIGHT
    
    winner_text = font_large.render(message, True, color)
    winner_rect = winner_text.get_rect(center=(WINDOW_WIDTH // 2, 250))
    surface.blit(winner_text, winner_rect)
    
    # Stats
    stats_lines = [
        f"AI Algorithm: {algorithm_name}",
        f"AI Path Cost: {path_cost:.1f}",
        f"Nodes Expanded: {nodes_expanded}"
    ]
    
    y = 340
    for line in stats_lines:
        text = font_small.render(line, True, COLOR_TEXT_SECONDARY)
        rect = text.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text, rect)
        y += 30
    
    # Options
    options_lines = [
        "R: Restart Level",
        "G: New Random Map",
        "M: Main Menu",
        "ESC: Quit"
    ]
    
    y = 480
    for line in options_lines:
        text = font_medium.render(line, True, COLOR_TEXT)
        rect = text.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text, rect)
        y += 40


def render_search_visualization(
    surface: pygame.Surface,
    visited: list[tuple[int, int]],
    path: list[tuple[int, int]]
) -> None:
    """
    Render the AI's search visualization.
    
    Shows visited nodes with a light overlay and the final path
    with a highlighted color.
    
    Args:
        surface: Pygame surface to draw on.
        visited: List of nodes visited during search.
        path: Final path from AI to treasure.
    """
    # Create a surface with alpha for transparency
    viz_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    
    # Draw visited nodes (light blue overlay)
    viz_surface.fill(COLOR_VISITED)
    for (row, col) in visited:
        if (row, col) not in path:  # Don't overlay path cells
            x, y = grid_to_pixel(row, col)
            surface.blit(viz_surface, (x, y))
    
    # Draw path (green overlay)
    path_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    path_surface.fill(COLOR_PATH)
    for (row, col) in path:
        x, y = grid_to_pixel(row, col)
        surface.blit(path_surface, (x, y))


def render_legend(surface: pygame.Surface) -> None:
    """
    Render a small legend showing tile meanings.
    
    Positioned in the top-right corner.
    
    Args:
        surface: Pygame surface to draw on.
    """
    font = get_font(14)
    
    # Legend items: (color, label)
    from config import (
        COLOR_EMPTY, COLOR_WALL, COLOR_SWAMP, COLOR_TREASURE,
        COLOR_PLAYER, COLOR_AI
    )
    
    legend_items = [
        (COLOR_EMPTY, "Empty"),
        (COLOR_WALL, "Wall"),
        (COLOR_SWAMP, "Swamp (cost 3)"),
        (COLOR_TREASURE, "Treasure"),
        (COLOR_PLAYER, "Player (You)"),
        (COLOR_AI, "AI"),
    ]
    
    # Background for legend
    legend_width = 130
    legend_height = len(legend_items) * 18 + 10
    legend_x = WINDOW_WIDTH - legend_width - 5
    legend_y = 5
    
    bg_surface = pygame.Surface((legend_width, legend_height), pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 150))
    surface.blit(bg_surface, (legend_x, legend_y))
    
    y = legend_y + 5
    for color, label in legend_items:
        # Color swatch
        pygame.draw.rect(surface, color, (legend_x + 5, y, 12, 12))
        pygame.draw.rect(surface, (200, 200, 200), (legend_x + 5, y, 12, 12), 1)
        
        # Label
        text = font.render(label, True, COLOR_TEXT)
        surface.blit(text, (legend_x + 22, y - 1))
        
        y += 18
