from dataclasses import dataclass
from collections import deque

@dataclass(frozen=True)
class Point:
    row: int
    col: int

    def shift(self, delta: (int, int)) -> 'Point':
        return Point(self.row + delta[0], self.col + delta[1])

    def delta(self, other: 'Point') -> (int, int):
        return (other.row - self.row, other.col - self.col)

def read_input(file) -> list[Point]:
    with open(file, 'r') as f:
        return parse_input(f.readlines())

def read_tests(file) -> list[tuple[int, int, list[Point]]]:
    result = list[tuple[int, int, list[Point]]]()
    mode = "empty"
    lines = []
    expected = 0
    part = 0
    with open(file, 'r') as f:
        for line in (x.strip() for x in f.readlines()):
            if line.startswith("----"):
                if mode == "empty":
                    mode = "header"
                elif mode == "header":
                    mode = "board"
                else:
                    raise ValueError(f"Invalid mode: {mode}")
            elif mode == "header":
                if line.startswith("part:"):
                    part = int(line.split(":")[1].strip())
                elif line.startswith("expected:"):
                    expected = int(line.split(":")[1].strip())
            elif mode == "board":
                if (len(line)>0):
                    lines.append(line)
                else:
                    result.append((part, expected, parse_input(lines)))
                    mode = "empty"
                    lines = []
                    expected = 0
                    part = 0
    return result

def parse_input(lines: list[str]) -> list[Point]:
    points = list[Point]()
    row = 0
    for line in (x.strip() for x in lines):
        
        if len(line)<1: break
        for pos, value in enumerate(line):
            if value == "#":
                points.append(Point(row, pos))
        row += 1
    return points

def printtest(desc: str, result: int, expected: int):
    if result == expected:
        print(f"Test {desc} passed: ", result)
    else:
        print(f"Test {desc} failed: {result} != {expected}")

def part1(points: list[Point]) -> int:
    count = 0
    points = deque[Point](points)  
    allpoints = set[Point](points)
    while len(points) and (anchor := points.popleft()):
        i = 0
        while i < len(points) and points[i].row == anchor.row:
            corner = points[i]
            edge_len = corner.col - anchor.col
            delta = (edge_len, 0)
            if (anchor.shift(delta) in allpoints) and (corner.shift(delta) in allpoints):
                count += 1
            i += 1
    return count

def part2(points: list[Point]) -> int:
    count = 0
    points = deque[Point](points)  
    allpoints = set[Point](points)
    while len(points) and (anchor := points.popleft()):
        for corner in ( x for x in points if x.col > anchor.col ):
            delta = anchor.delta(corner)
            step = (delta[1], -delta[0])
            if (anchor.shift(step) in allpoints) and (corner.shift(step) in allpoints):
                count += 1
    return count

def main():
    tests = read_tests("2026-Day03-tests.txt")
    for part, expected, input in tests:
        result = part1(input) if part == 1 else part2(input)
        printtest(f"part{part}", result, expected)
    input = read_input('2026-Day03.txt')
    print("Part1:", part1(input))
    print("Part2:", part2(input))

if __name__ == '__main__':
    main()