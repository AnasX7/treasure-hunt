"""
Search algorithms for Treasure Hunt: Pathfinding Showdown.

This module implements various pathfinding algorithms:
- BFS (Breadth-First Search)
- DFS (Depth-First Search)
- UCS (Uniform Cost Search)
- A* Search
- Greedy Best-First Search

All algorithms share a common SearchResult interface for consistency.
"""

import heapq
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Optional

from grid import Grid


@dataclass
class SearchResult:
    """
    Result of a pathfinding search operation.
    
    Attributes:
        path: List of positions from start to goal (inclusive).
        visited_order: Order in which nodes were expanded during search.
        cost: Total cost of the final path.
        success: Whether a path was found.
    """
    path: list[tuple[int, int]] = field(default_factory=list)
    visited_order: list[tuple[int, int]] = field(default_factory=list)
    cost: float = 0.0
    success: bool = False


def manhattan_distance(pos1: tuple[int, int], pos2: tuple[int, int]) -> float:
    """
    Calculate Manhattan distance between two grid positions.
    
    This is an admissible heuristic for grid-based pathfinding with
    4-directional movement, as it never overestimates the true distance.
    
    Args:
        pos1: First position (row, col).
        pos2: Second position (row, col).
    
    Returns:
        Manhattan distance as a float.
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def _reconstruct_path(
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]],
    current: tuple[int, int]
) -> list[tuple[int, int]]:
    """
    Reconstruct the path from start to current by following came_from links.
    
    Args:
        came_from: Dictionary mapping each position to its predecessor.
        current: The goal position to trace back from.
    
    Returns:
        List of positions from start to goal (inclusive).
    """
    path = [current]
    while came_from.get(current) is not None:
        current = came_from[current]  # type: ignore
        path.append(current)
    path.reverse()
    return path


def run_bfs(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int]
) -> SearchResult:
    """
    Breadth-First Search algorithm.
    
    BFS explores nodes level by level, guaranteeing the shortest path
    in terms of number of steps (not considering edge costs).
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
    
    Returns:
        SearchResult with path and search statistics.
    """
    if start == goal:
        return SearchResult(path=[start], cost=0.0, success=True)
    
    # Queue stores positions to explore
    queue: deque[tuple[int, int]] = deque([start])
    
    # Track visited nodes and their predecessors
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
    visited_order: list[tuple[int, int]] = []
    
    while queue:
        current = queue.popleft()
        visited_order.append(current)
        
        # Check if we reached the goal
        if current == goal:
            path = _reconstruct_path(came_from, current)
            # Calculate actual path cost
            cost = sum(grid.get_cost(r, c) for r, c in path[1:])
            return SearchResult(
                path=path,
                visited_order=visited_order,
                cost=cost,
                success=True
            )
        
        # Explore neighbors
        for neighbor in grid.neighbors(*current):
            if neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)
    
    # No path found
    return SearchResult(visited_order=visited_order, success=False)


def run_dfs(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int]
) -> SearchResult:
    """
    Depth-First Search algorithm.
    
    DFS explores as far as possible along each branch before backtracking.
    It does not guarantee the shortest path.
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
    
    Returns:
        SearchResult with path and search statistics.
    """
    if start == goal:
        return SearchResult(path=[start], cost=0.0, success=True)
    
    # Stack stores positions to explore (LIFO order)
    stack: list[tuple[int, int]] = [start]
    
    # Track visited nodes and their predecessors
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
    visited_order: list[tuple[int, int]] = []
    
    while stack:
        current = stack.pop()
        
        # Skip if already expanded (needed because we add to stack before checking)
        if current in [v for v in visited_order]:
            continue
            
        visited_order.append(current)
        
        # Check if we reached the goal
        if current == goal:
            path = _reconstruct_path(came_from, current)
            cost = sum(grid.get_cost(r, c) for r, c in path[1:])
            return SearchResult(
                path=path,
                visited_order=visited_order,
                cost=cost,
                success=True
            )
        
        # Explore neighbors (reverse order so first neighbor is processed last)
        for neighbor in reversed(grid.neighbors(*current)):
            if neighbor not in came_from:
                came_from[neighbor] = current
                stack.append(neighbor)
    
    # No path found
    return SearchResult(visited_order=visited_order, success=False)


def run_ucs(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int]
) -> SearchResult:
    """
    Uniform Cost Search algorithm.
    
    UCS expands nodes in order of their path cost from the start.
    It guarantees the optimal path when all edge costs are non-negative.
    
    Uses a priority queue ordered by g(n) = cost from start to n.
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
    
    Returns:
        SearchResult with path and search statistics.
    """
    if start == goal:
        return SearchResult(path=[start], cost=0.0, success=True)
    
    # Priority queue: (cost, counter, position)
    # Counter is used to break ties and ensure FIFO order for equal costs
    counter = 0
    open_set: list[tuple[float, int, tuple[int, int]]] = [(0.0, counter, start)]
    
    # Track best known cost to each node
    cost_so_far: dict[tuple[int, int], float] = {start: 0.0}
    
    # Track predecessors for path reconstruction
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
    
    visited_order: list[tuple[int, int]] = []
    closed_set: set[tuple[int, int]] = set()
    
    while open_set:
        current_cost, _, current = heapq.heappop(open_set)
        
        # Skip if already processed with better cost
        if current in closed_set:
            continue
        
        closed_set.add(current)
        visited_order.append(current)
        
        # Check if we reached the goal
        if current == goal:
            path = _reconstruct_path(came_from, current)
            return SearchResult(
                path=path,
                visited_order=visited_order,
                cost=current_cost,
                success=True
            )
        
        # Explore neighbors
        for neighbor in grid.neighbors(*current):
            if neighbor in closed_set:
                continue
            
            # Calculate new cost to reach neighbor
            move_cost = grid.get_cost(*neighbor)
            new_cost = current_cost + move_cost
            
            # Update if this is a better path
            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                came_from[neighbor] = current
                counter += 1
                heapq.heappush(open_set, (new_cost, counter, neighbor))
    
    # No path found
    return SearchResult(visited_order=visited_order, success=False)


def run_astar(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int],
    heuristic: Callable[[tuple[int, int], tuple[int, int]], float] = manhattan_distance
) -> SearchResult:
    """
    A* Search algorithm.
    
    A* combines the actual cost from start (g) with a heuristic estimate
    to the goal (h). It expands nodes in order of f(n) = g(n) + h(n).
    
    With an admissible heuristic (like Manhattan distance), A* guarantees
    the optimal path while typically expanding fewer nodes than UCS.
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
        heuristic: Function that estimates cost from a position to the goal.
    
    Returns:
        SearchResult with path and search statistics.
    """
    if start == goal:
        return SearchResult(path=[start], cost=0.0, success=True)
    
    # Priority queue: (f_score, counter, position)
    counter = 0
    initial_h = heuristic(start, goal)
    open_set: list[tuple[float, int, tuple[int, int]]] = [(initial_h, counter, start)]
    
    # Track best known g-score (actual cost from start)
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    
    # Track predecessors for path reconstruction
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
    
    visited_order: list[tuple[int, int]] = []
    closed_set: set[tuple[int, int]] = set()
    
    while open_set:
        _, _, current = heapq.heappop(open_set)
        
        # Skip if already processed
        if current in closed_set:
            continue
        
        closed_set.add(current)
        visited_order.append(current)
        
        # Check if we reached the goal
        if current == goal:
            path = _reconstruct_path(came_from, current)
            return SearchResult(
                path=path,
                visited_order=visited_order,
                cost=g_score[current],
                success=True
            )
        
        # Explore neighbors
        for neighbor in grid.neighbors(*current):
            if neighbor in closed_set:
                continue
            
            # Calculate new g-score
            move_cost = grid.get_cost(*neighbor)
            tentative_g = g_score[current] + move_cost
            
            # Update if this is a better path
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                
                # f = g + h
                f_score = tentative_g + heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(open_set, (f_score, counter, neighbor))
    
    # No path found
    return SearchResult(visited_order=visited_order, success=False)


def run_greedy(
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int],
    heuristic: Callable[[tuple[int, int], tuple[int, int]], float] = manhattan_distance
) -> SearchResult:
    """
    Greedy Best-First Search algorithm.
    
    Greedy search expands nodes based only on the heuristic estimate
    to the goal, ignoring the actual cost from start. It's faster but
    does not guarantee the optimal path.
    
    Args:
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
        heuristic: Function that estimates cost from a position to the goal.
    
    Returns:
        SearchResult with path and search statistics.
    """
    if start == goal:
        return SearchResult(path=[start], cost=0.0, success=True)
    
    # Priority queue: (h_score, counter, position)
    counter = 0
    initial_h = heuristic(start, goal)
    open_set: list[tuple[float, int, tuple[int, int]]] = [(initial_h, counter, start)]
    
    # Track visited nodes
    came_from: dict[tuple[int, int], Optional[tuple[int, int]]] = {start: None}
    cost_so_far: dict[tuple[int, int], float] = {start: 0.0}
    
    visited_order: list[tuple[int, int]] = []
    closed_set: set[tuple[int, int]] = set()
    
    while open_set:
        _, _, current = heapq.heappop(open_set)
        
        # Skip if already processed
        if current in closed_set:
            continue
        
        closed_set.add(current)
        visited_order.append(current)
        
        # Check if we reached the goal
        if current == goal:
            path = _reconstruct_path(came_from, current)
            return SearchResult(
                path=path,
                visited_order=visited_order,
                cost=cost_so_far[current],
                success=True
            )
        
        # Explore neighbors
        for neighbor in grid.neighbors(*current):
            if neighbor in closed_set:
                continue
            
            if neighbor not in came_from:
                came_from[neighbor] = current
                cost_so_far[neighbor] = cost_so_far[current] + grid.get_cost(*neighbor)
                
                # Use only heuristic for priority
                h_score = heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(open_set, (h_score, counter, neighbor))
    
    # No path found
    return SearchResult(visited_order=visited_order, success=False)


def run_search(
    algorithm: int,
    grid: Grid,
    start: tuple[int, int],
    goal: tuple[int, int]
) -> SearchResult:
    """
    Run the specified search algorithm.
    
    This is a convenience function that dispatches to the appropriate
    algorithm based on the algorithm number.
    
    Args:
        algorithm: Algorithm number (1=BFS, 2=DFS, 3=UCS, 4=A*, 5=Greedy).
        grid: The game grid.
        start: Starting position (row, col).
        goal: Goal position (row, col).
    
    Returns:
        SearchResult from the selected algorithm.
    """
    if algorithm == 1:
        return run_bfs(grid, start, goal)
    elif algorithm == 2:
        return run_dfs(grid, start, goal)
    elif algorithm == 3:
        return run_ucs(grid, start, goal)
    elif algorithm == 4:
        return run_astar(grid, start, goal, manhattan_distance)
    elif algorithm == 5:
        return run_greedy(grid, start, goal, manhattan_distance)
    else:
        # Default to A*
        return run_astar(grid, start, goal, manhattan_distance)
