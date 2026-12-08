from collections import defaultdict
from math import sqrt
from typing import Generator

Connections = dict[int, set[int]]
Grid = list[list[int]]
Pos = tuple[int, int]
ExpPos = tuple[int, Pos]

def read_input(file: str) -> Connections:
    result = defaultdict[int, set](set)
    with open(file, 'r') as f:
        for line in f:
            left, _ , right = line.strip().partition('-')
            start = int(left)
            ends = [int(x) for x in right.split(',')]
            for end in ends:
                result[start].add(end)
                result[end].add(start)
    return result

def resolve_grid(input: Connections) -> Grid:
    corners = set[int](x for x in input if len(input[x]) == 2)
    edges = set[int](x for x in input if len(input[x]) == 3)
    unplaced = set[int](x for x in input.keys())
    n = int(sqrt(len(input)))

    grid: Grid = [[0 for _ in range(n)] for _ in range(n)]

    grid[0][0] = corners.pop()
    unplaced.remove(grid[0][0])
    for i in range(1, n):
        next_row_cell = [x for x in input[grid[0][i-1]] if x in edges or x in corners][0]
        grid[0][i] = next_row_cell
        edges.remove(next_row_cell) if next_row_cell in edges else corners.remove(next_row_cell)
        unplaced.remove(next_row_cell)
        next_col_cell = [x for x in input[grid[i-1][0]] if x in edges or x in corners][0]
        grid[i][0] = next_col_cell
        edges.remove(next_col_cell) if next_col_cell in edges else corners.remove(next_col_cell)
        unplaced.remove(next_col_cell)

    for i in range(1, n):
        for j in range(1, n):
            next_cell = input[grid[i-1][j]] & input[grid[i][j-1]] & unplaced
            grid[i][j] = next_cell.pop()
            unplaced.remove(grid[i][j])
    return grid

def part1(input: Connections) -> int:
    grid = resolve_grid(input)
    return grid[len(grid)//2][len(grid[0])//2]

class GridView:
    def __init__(self, rot: int, fliprows: bool, flipcols: bool):
        self.rot = rot
        self.fliprows = fliprows
        self.flipcols = flipcols
        self.offset = (0, 0)

    def get(self, grid: Grid, pos: Pos) -> int | None:
        row, col = pos[0] - self.offset[0], pos[1] - self.offset[1]
        n = len(grid)-1
        rot = self.rot
        while rot > 0:
            row, col = n-col, row
            rot -= 1
        if self.fliprows:
            row = n - row
        if self.flipcols:
            col = n - col
        if row < 0 or col < 0 or row > n or col > n:
            return None
        return grid[row][col]

    def find(self, grid: Grid, value: int) -> Pos:
        for i in range(len(grid)):
            for j in range(len(grid[i])):
                pos = (i + self.offset[0], j + self.offset[1])
                if self.get(grid, pos) == value:
                    return pos
        return None

    def setoffset(self, offset: Pos) -> None:
        self.offset = offset

    def draw(self, grid: Grid) -> str:
        for row in range(len(grid)):
            print("-".join(str(self.get(grid, (row, col))) for col in range(len(grid[row]))))

def iterateviews() -> Generator[GridView, None, None]:
    for rot in range(4):
        for fliprows in [False, True]:
            for flipcols in [False, True]:
                yield GridView(rot, fliprows, flipcols)

def findview(grid: Grid, expected: list[ExpPos]) -> GridView:
    expval = expected[0][0]
    exppos = expected[0][1]
    for view in iterateviews():
        start = view.find(grid, expval)
        view.setoffset((exppos[0]- start[0],  exppos[1]- start[1]))
        tests = [ view.get(grid, exp[1]) == exp[0] for exp in expected ]
        if all(tests):
            return view

def part2(input: Connections, expected: list[ExpPos], find: int) -> int:
    grid = resolve_grid(input)
    view = findview(grid, expected)
    if view is None:
        raise ValueError("View not found")
    return view.find(grid, find)


def main():
    testinput = read_input("2026-Day06-test.txt")
    testexp = [(1, (11, 20)), (2, (10, 22)), (3, (12, 20))]
    print("Part 1 test", part1(testinput))
    print("Part 2 test", part2(testinput, testexp, 7))
    input = read_input("2026-Day06.txt")
    
    inputexp = [(1, (47, 30)), (2, (29, 59)), (3, (56, 35))]
    print("Part 1", part1(input))
    print("Part 2", part2(input, inputexp, 2026))

if __name__ == '__main__':
    main()