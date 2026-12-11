from dataclasses import dataclass
from heapq import heappush, heappop
from functools import lru_cache

Pos = tuple[int, int]
Grid = list[list[str]]

@dataclass
class Puzzle:
    robots: list[Pos]
    shelters: list[Pos]
    grid: Grid

def process_grid(grid: Grid) -> Puzzle:
    robots: list[Pos] = []
    shelters: list[Pos] = []
    for r, row in enumerate(grid):
        for c, col in enumerate(row):
            if col == '@':
                robots.append((r, c))
                grid[r][c] = '.'
            elif col == 'S':
                shelters.append((r, c))
                grid[r][c] = '.'
    return Puzzle(robots, shelters, tuple(tuple(row) for row in grid))

def read_input(file: str) -> list[Puzzle]:
    grids: list[Grid] = []
    grid: Grid = []
    with open(file, 'r') as f:
        for line in (line.strip() for line in f):
            if line == '':
                grids.append(grid)
                grid = []
            else:
                grid.append(list(line))
    if grid:
        grids.append(grid)
    return [process_grid(grid) for grid in grids]

def print_grid(grid: Grid):
    for row in grid:
        print(''.join(row))

def print_grids(puzzles: list[Puzzle]):
    for puzzle in puzzles:
        print_grid(puzzle.grid)
        print()

def dist(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def multidist(puzzle: Puzzle, positions: tuple[Pos]) -> int:
    # look at all the fields
    # find the number of moves for the longest (optimal) path to the shelter
    # that's the minimum number of moves for all the robots to reach the shelter
    return max(astar(puzzle.grid, positions[i], puzzle.shelters[i]) for i in range(len(positions)))

@lru_cache(maxsize=None)
def astar(grid: Grid, start: Pos, end: Pos) -> int:
    queue = [(dist(start, end), 0, start)]
    best = {start: 0}
    _, steps, pos = heappop(queue)
    while pos != end: 
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = pos[0] + dx, pos[1] + dy
            if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]) and grid[nx][ny] != '#':
                nextpos = (nx, ny)
                if nextpos not in best or steps + 1 < best[nextpos]:
                    best[nextpos] = steps + 1
                    heappush(queue, (steps + dist(nextpos, end), steps + 1, nextpos))
        _, steps, pos = heappop(queue)
    return steps

def canmove(grid: Grid, pos: Pos) -> bool:
    return 0 <= pos[0] < len(grid) and 0 <= pos[1] < len(grid[0]) and grid[pos[0]][pos[1]] != '#'

def multiastar(puzzle: Puzzle) -> input:
    end = tuple(puzzle.shelters)
    start = tuple(puzzle.robots)
    queue = [(multidist(puzzle, start), 0, start)]
    best = {start: 0}
    _, steps, pos = heappop(queue)
    while pos != end:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            prosposed = [(p[0] + dx, p[1] + dy) for p in pos]
            nextpos = tuple(p if canmove(puzzle.grid, p) else o for o,p in zip(pos, prosposed ))
            if nextpos not in best or steps + 1 < best[nextpos]:
                best[nextpos] = steps + 1
                heappush(queue, (steps + multidist(puzzle, nextpos), steps + 1, nextpos))
        _, steps, pos = heappop(queue)
    return steps

def part1(input: list[Puzzle]) -> int:
    result = 1
    for puzzle in input:
        presult = 0
        for i in range(len(puzzle.robots)):
            score = astar(puzzle.grid, puzzle.robots[i], puzzle.shelters[i])
            presult += score
        result *= presult
    return result

def part2(input: list[Puzzle]) -> int:
    result = 1
    for puzzle in input:
        presult = multiastar(puzzle)
        result *= presult
    return result

def main():
    input = read_input('2026-Day10-test.txt')
    print_grids(input)
    print("Part 1 test:", part1(input))
    print("Part 2 test:", part2(input))

    input = read_input('2026-Day10.txt')
    print("Part 1:", part1(input))
    print("Part 2:", part2(input))

if __name__ == '__main__':
    main()