# Treasure Hunt: Pathfinding Showdown

A 2D grid-based game where you race against an AI to reach the treasure! The AI uses various pathfinding algorithms, and you can watch it search for the optimal path in real-time.

![Game Screenshot](screenshot.png)

## Features

- 🎮 **Human vs AI gameplay** - Race to the treasure!
- 🧠 **5 pathfinding algorithms** - BFS, DFS, UCS, A\*, and Greedy Best-First
- 🗺️ **Random & predefined maps** - Different challenges every time
- 👁️ **Search visualization** - See the AI's thought process
- 🌿 **Terrain costs** - Swamps slow you down!

## Requirements

- Python 3.10 or higher
- pygame

## Installation

1. Clone or download this project
2. Install dependencies:

```bash
pip install -r requirements.txt
```

Or install pygame directly:

```bash
pip install pygame
```

## Running the Game

```bash
python main.py
```

## Controls

### Main Menu

| Key         | Action              |
| ----------- | ------------------- |
| 1-5         | Select AI algorithm |
| G           | Use random map      |
| P           | Use predefined map  |
| Enter/Space | Start game          |
| ESC         | Quit                |

### During Gameplay

| Key               | Action              |
| ----------------- | ------------------- |
| Arrow Keys / WASD | Move player         |
| R                 | Restart level       |
| G                 | New random map      |
| P                 | Load predefined map |
| M                 | Return to menu      |
| ESC               | Return to menu      |

### Game Over

| Key | Action         |
| --- | -------------- |
| R   | Restart level  |
| G   | New random map |
| M   | Return to menu |
| ESC | Quit           |

## Tile Types

| Tile     | Color      | Cost | Description          |
| -------- | ---------- | ---- | -------------------- |
| Empty    | Light Gray | 1    | Normal walkable tile |
| Wall     | Dark Gray  | ∞    | Impassable obstacle  |
| Swamp    | Brown      | 3    | Walkable but slower  |
| Treasure | Gold       | -    | The goal!            |

## Pathfinding Algorithms

### 1. Breadth-First Search (BFS)

Explores nodes level by level in order of distance from the start. **Guarantees the shortest path** in terms of number of steps, but ignores terrain costs.

### 2. Depth-First Search (DFS)

Explores as deep as possible before backtracking. Fast but **does not guarantee** the shortest or optimal path. May find very long paths.

### 3. Uniform Cost Search (UCS)

Expands nodes in order of their actual cost from the start. **Guarantees the optimal path** considering terrain costs. The AI will prefer paths through empty tiles over swamps.

### 4. A\* Search (Default)

Combines the actual cost from start (g) with a heuristic estimate to the goal (h), using f(n) = g(n) + h(n). Uses Manhattan distance as the heuristic. **Guarantees the optimal path** while typically exploring fewer nodes than UCS.

### 5. Greedy Best-First Search

Uses only the heuristic estimate (h) to decide which node to explore next. Very fast but **does not guarantee** the optimal path. May walk straight through swamps.

## How Terrain Costs Affect AI

When using **cost-aware algorithms** (UCS and A\*):

- The AI will prefer longer paths through empty tiles over shorter paths through swamps
- A path through 4 empty tiles (cost 4) is preferred over a path through 2 swamps (cost 6)

When using **non-cost-aware algorithms** (BFS, DFS, Greedy):

- The AI ignores terrain costs
- It may walk through swamps even when there's a cheaper alternative

## Project Structure

```
ai-python-project/
├── main.py          # Entry point and game loop
├── config.py        # Constants and settings
├── grid.py          # Grid and map generation
├── search.py        # Pathfinding algorithms
├── entities.py      # Player and AI classes
├── ui.py            # UI rendering
├── utils.py         # Helper functions
├── requirements.txt # Dependencies
└── README.md        # This file
```

## Visualization

During gameplay, you can see:

- **Light blue overlay**: Nodes visited during the AI's search
- **Green overlay**: The final path the AI is following

This visualization helps you understand how different algorithms explore the map differently!

## Tips for Winning

1. **Watch the AI's path** - If it's going through swamps, you can beat it with a smarter route
2. **Use walls strategically** - Sometimes a longer path around walls is actually faster
3. **Algorithm matters** - DFS and Greedy AI might take suboptimal paths you can exploit

## License

This project is provided for educational purposes.
