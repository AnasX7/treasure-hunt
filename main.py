"""
Main entry point for Treasure Hunt: Pathfinding Showdown.

This module contains:
- Game state machine (MAIN_MENU, RUNNING, GAME_OVER)
- Main game loop
- Event handling
- Grid and entity rendering
"""

import sys
from enum import Enum, auto
from typing import Optional

import pygame

from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    GRID_ROWS, GRID_COLS, CELL_SIZE,
    FPS,
    COLOR_EMPTY, COLOR_WALL, COLOR_SWAMP, COLOR_TREASURE,
    COLOR_PLAYER_START, COLOR_AI_START,
    COLOR_GRID_LINE, COLOR_BACKGROUND
)
from grid import Grid, TileType, generate_random_map, generate_predefined_map
from entities import Player, AIPlayer
from ui import (
    render_main_menu,
    render_hud,
    render_game_over,
    render_search_visualization,
    render_legend
)
from utils import grid_to_pixel


class GameState(Enum):
    """Game state machine states."""
    MAIN_MENU = auto()
    RUNNING = auto()
    GAME_OVER = auto()


class Game:
    """
    Main game class that manages the game loop and state.
    
    Handles:
    - Pygame initialization
    - Event processing
    - State transitions
    - Rendering
    """
    
    def __init__(self) -> None:
        """Initialize pygame and game state."""
        pygame.init()
        pygame.font.init()
        
        # Display setup
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Treasure Hunt: Pathfinding Showdown")
        
        # Clock for FPS control
        self.clock = pygame.time.Clock()
        
        # Game state
        self.state: GameState = GameState.MAIN_MENU
        self.selected_algorithm: int = 4  # Default to A*
        
        # Grid and entities (will be initialized on game start)
        self.grid: Optional[Grid] = None
        self.player: Optional[Player] = None
        self.ai: Optional[AIPlayer] = None
        
        # Game result
        self.winner: str = ""
        
        # Track if we're using random or predefined map
        self.use_random_map: bool = True
        
        # Running flag
        self.running: bool = True
    
    def start_game(self) -> None:
        """Initialize a new game with the selected settings."""
        # Generate map
        if self.use_random_map:
            self.grid = generate_random_map(GRID_ROWS, GRID_COLS)
        else:
            self.grid = generate_predefined_map()
        
        # Create entities at their starting positions
        self.player = Player(self.grid.player_start)
        self.ai = AIPlayer(self.grid.ai_start, self.selected_algorithm)
        
        # Compute initial path for AI
        self.ai.compute_path(self.grid, self.grid.treasure_pos)
        
        # Reset winner and change state
        self.winner = ""
        self.state = GameState.RUNNING
    
    def restart_game(self) -> None:
        """Restart the current level with same settings."""
        if self.grid:
            # Reset entities to starting positions
            if self.player:
                self.player.reset(self.grid.player_start)
            if self.ai:
                self.ai.reset(self.grid.ai_start)
                self.ai.compute_path(self.grid, self.grid.treasure_pos)
            
            self.winner = ""
            self.state = GameState.RUNNING
    
    def handle_events(self) -> None:
        """Process all pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
    
    def _handle_keydown(self, key: int) -> None:
        """
        Handle a key press event.
        
        Args:
            key: Pygame key constant.
        """
        # Global keys
        if key == pygame.K_ESCAPE:
            if self.state == GameState.RUNNING:
                self.state = GameState.MAIN_MENU
            else:
                self.running = False
            return
        
        # State-specific handling
        if self.state == GameState.MAIN_MENU:
            self._handle_menu_input(key)
        elif self.state == GameState.RUNNING:
            self._handle_game_input(key)
        elif self.state == GameState.GAME_OVER:
            self._handle_game_over_input(key)
    
    def _handle_menu_input(self, key: int) -> None:
        """Handle key input in the main menu."""
        # Algorithm selection with number keys (1-5)
        if key == pygame.K_1:
            self.selected_algorithm = 1
        elif key == pygame.K_2:
            self.selected_algorithm = 2
        elif key == pygame.K_3:
            self.selected_algorithm = 3
        elif key == pygame.K_4:
            self.selected_algorithm = 4
        elif key == pygame.K_5:
            self.selected_algorithm = 5
        
        # Arrow key navigation through algorithms
        elif key in (pygame.K_UP, pygame.K_w):
            self.selected_algorithm -= 1
            if self.selected_algorithm < 1:
                self.selected_algorithm = 5  # Wrap to bottom
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.selected_algorithm += 1
            if self.selected_algorithm > 5:
                self.selected_algorithm = 1  # Wrap to top
        
        # Map type selection
        elif key == pygame.K_g:
            self.use_random_map = True
        elif key == pygame.K_p:
            self.use_random_map = False
        
        # Start game
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start_game()
    
    def _handle_game_input(self, key: int) -> None:
        """Handle key input during gameplay."""
        if self.player is None or self.grid is None:
            return
        
        # Player movement
        direction: Optional[str] = None
        if key in (pygame.K_UP, pygame.K_w):
            direction = 'up'
        elif key in (pygame.K_DOWN, pygame.K_s):
            direction = 'down'
        elif key in (pygame.K_LEFT, pygame.K_a):
            direction = 'left'
        elif key in (pygame.K_RIGHT, pygame.K_d):
            direction = 'right'
        
        if direction:
            self.player.move(direction, self.grid)
            self._check_win_condition()
        
        # Other controls
        if key == pygame.K_r:
            self.restart_game()
        elif key == pygame.K_m:
            self.state = GameState.MAIN_MENU
        elif key == pygame.K_g:
            self.use_random_map = True
            self.start_game()
        elif key == pygame.K_p:
            self.use_random_map = False
            self.start_game()
    
    def _handle_game_over_input(self, key: int) -> None:
        """Handle key input on game over screen."""
        if key == pygame.K_r:
            self.restart_game()
        elif key == pygame.K_g:
            self.use_random_map = True
            self.start_game()
        elif key == pygame.K_m:
            self.state = GameState.MAIN_MENU
    
    def _check_win_condition(self) -> None:
        """Check if either player or AI has reached the treasure."""
        if self.grid is None or self.player is None or self.ai is None:
            return
        
        player_at_treasure = self.player.position == self.grid.treasure_pos
        ai_at_treasure = self.ai.position == self.grid.treasure_pos
        
        if player_at_treasure and ai_at_treasure:
            self.winner = "Draw"
            self.state = GameState.GAME_OVER
        elif player_at_treasure:
            self.winner = "Player"
            self.state = GameState.GAME_OVER
        elif ai_at_treasure:
            self.winner = "AI"
            self.state = GameState.GAME_OVER
    
    def update(self) -> None:
        """Update game state for the current frame."""
        if self.state != GameState.RUNNING:
            return
        
        if self.ai is None or self.grid is None:
            return
        
        # Update AI movement
        new_pos = self.ai.update()
        if new_pos is not None:
            self._check_win_condition()
    
    def render(self) -> None:
        """Render the current frame."""
        if self.state == GameState.MAIN_MENU:
            render_main_menu(self.screen, self.selected_algorithm)
        
        elif self.state == GameState.RUNNING:
            self._render_game()
        
        elif self.state == GameState.GAME_OVER:
            # First render the game state behind the overlay
            self._render_game()
            # Then render the game over overlay
            if self.ai:
                render_game_over(
                    self.screen,
                    self.winner,
                    self.ai.algorithm_name,
                    self.ai.path_cost,
                    self.ai.nodes_expanded
                )
        
        pygame.display.flip()
    
    def _render_game(self) -> None:
        """Render the main game view with grid, entities, and HUD."""
        if self.grid is None or self.player is None or self.ai is None:
            return
        
        # Clear screen
        self.screen.fill(COLOR_BACKGROUND)
        
        # Draw grid tiles
        self._render_grid()
        
        # Draw search visualization (visited nodes and path)
        render_search_visualization(
            self.screen,
            self.ai.visited,
            self.ai.current_path
        )
        
        # Draw grid lines
        self._render_grid_lines()
        
        # Draw entities
        self.player.draw(self.screen)
        self.ai.draw(self.screen)
        
        # Draw legend
        render_legend(self.screen)
        
        # Draw HUD
        render_hud(
            self.screen,
            self.ai.algorithm_name,
            self.ai.path_cost,
            self.ai.nodes_expanded,
            self.ai.has_path
        )
    
    def _render_grid(self) -> None:
        """Render all grid tiles."""
        if self.grid is None:
            return
        
        # Tile type to color mapping
        tile_colors = {
            TileType.EMPTY: COLOR_EMPTY,
            TileType.WALL: COLOR_WALL,
            TileType.SWAMP: COLOR_SWAMP,
            TileType.PLAYER_START: COLOR_PLAYER_START,
            TileType.AI_START: COLOR_AI_START,
            TileType.TREASURE: COLOR_TREASURE,
        }
        
        for row in range(self.grid.rows):
            for col in range(self.grid.cols):
                tile = self.grid.get_tile(row, col)
                color = tile_colors.get(tile, COLOR_EMPTY)
                
                x, y = grid_to_pixel(row, col)
                pygame.draw.rect(
                    self.screen,
                    color,
                    (x, y, CELL_SIZE, CELL_SIZE)
                )
                
                # Add special rendering for treasure
                if tile == TileType.TREASURE:
                    # Draw a star/diamond shape on treasure
                    center_x = x + CELL_SIZE // 2
                    center_y = y + CELL_SIZE // 2
                    size = CELL_SIZE // 4
                    
                    # Simple star points
                    points = [
                        (center_x, center_y - size),
                        (center_x + size // 2, center_y - size // 2),
                        (center_x + size, center_y),
                        (center_x + size // 2, center_y + size // 2),
                        (center_x, center_y + size),
                        (center_x - size // 2, center_y + size // 2),
                        (center_x - size, center_y),
                        (center_x - size // 2, center_y - size // 2),
                    ]
                    pygame.draw.polygon(self.screen, (255, 140, 0), points)
    
    def _render_grid_lines(self) -> None:
        """Render grid lines over the tiles."""
        # Vertical lines
        for col in range(self.grid.cols + 1):  # type: ignore
            x = col * CELL_SIZE
            pygame.draw.line(
                self.screen,
                COLOR_GRID_LINE,
                (x, 0),
                (x, WINDOW_HEIGHT),
                1
            )
        
        # Horizontal lines
        for row in range(self.grid.rows + 1):  # type: ignore
            y = row * CELL_SIZE
            pygame.draw.line(
                self.screen,
                COLOR_GRID_LINE,
                (0, y),
                (WINDOW_WIDTH, y),
                1
            )
    
    def run(self) -> None:
        """Main game loop."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


def main() -> None:
    """Entry point for the game."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
