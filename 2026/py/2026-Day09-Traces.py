from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import Required



class Dir(Enum):
    N = 1
    E = 2
    S = 3
    W = 4

class Stat(Enum):
    REQ = 1
    NO = 2
    MAYBE = 3

class Spot:
    def __init__(self, connections:dict[Dir, Stat] = None):
        self.connections = connections if connections is not None else {dir: Stat.MAYBE for dir in Dir}
        for dir in Dir:
            if dir not in self.connections:
                self.connections[dir] = Stat.NO

    def get_status(self, dir: Dir) -> Stat:
        return self.connections[dir]

    def is_resolved(self) -> bool:
        return all(x != Stat.MAYBE for x in self.connections.values())

    def set_status(self, dir: Dir, status: Stat = Stat.REQ):
        self.connections[dir] = status
        if sum(x == Stat.REQ for x in self.connections.values())==2:
            for key, value in self.connections.items():
                if value == Stat.MAYBE:
                    self.connections[key] = Stat.NO

    @classmethod
    def from_char(cls, char: str) -> 'Spot':
        if char == '#':
            return Spot({})
        elif char == '|':
            return Spot({Dir.N: Stat.REQ, Dir.S: Stat.REQ})
        elif char == '-':
            return Spot({Dir.E: Stat.REQ, Dir.W: Stat.REQ})
        elif char == 'F':
            return Spot({Dir.S: Stat.REQ, Dir.E: Stat.REQ})
        elif char == '7':
            return Spot({Dir.S: Stat.REQ, Dir.W: Stat.REQ})
        elif char == 'J':
            return Spot({Dir.N: Stat.REQ, Dir.W: Stat.REQ})
        elif char == 'L':
            return Spot({Dir.N: Stat.REQ, Dir.E: Stat.REQ})
        elif char == '.':
            return Spot()
        else:
            raise ValueError(f"Invalid spot character: {char}")

    def __str__(self) -> str:
        if all(x == Stat.NO for x in self.connections.values()):
            return "#"
        if self.connections[Dir.N] == Stat.REQ:
            if self.connections[Dir.S] == Stat.REQ:
                return "|"
            elif self.connections[Dir.W] == Stat.REQ:
                return "J"
            elif self.connections[Dir.E] == Stat.REQ:
                return "L"
        if self.connections[Dir.S] == Stat.REQ:
            if self.connections[Dir.W] == Stat.REQ:
                return "7"
            elif self.connections[Dir.E] == Stat.REQ:
                return "F"
        if self.connections[Dir.W] == Stat.REQ:
            if self.connections[Dir.E] == Stat.REQ:
                return "-"
        return "."

Grid = list[list[Spot]]
        
def read_input(file) -> Grid:
    result = []
    with open(file, 'r') as f:
        for line in f.readlines():
            result.append([Spot.from_char(char) for char in line.strip()])
    return result

def printgrid(grid: Grid):
    for row in grid:
        for spot in row:
            print(spot, end="")
        print()

DIROFF = {Dir.N: (-1, 0), Dir.E: (0, 1), Dir.S: (1, 0), Dir.W: (0, -1)}

def flop(dir: Dir) -> Dir:
    return Dir((dir.value+1) % 4+1)

def neighbors(grid: Grid, x: int, y: int) -> dict[Dir, Stat]:
    result = {}
    for dir in Dir:
        dx, dy = DIROFF[dir]
        if 0 <= x + dx < len(grid) and 0 <= y + dy < len(grid[0]):
            result[dir] = grid[x + dx][y + dy].get_status(flop(dir))
        else:
            result[dir] = Stat.NO
    return result

def sweep(grid: Grid) -> int:
    changes = 0
    for x in range(len(grid)):
        for y in range(len(grid[0])):
            spot = grid[x][y]
            if spot.is_resolved():
                continue
            nei = neighbors(grid, x, y)
            req = [k for k,v in nei.items() if v == Stat.REQ]
            if len(req) == 2:
                spot.set_status(req[0], Stat.REQ)
                spot.set_status(req[1], Stat.REQ)
                changes += 1
                continue
            notno = [k for k,v in nei.items() if v != Stat.NO]
            if len(notno) == 2:
                spot.set_status(notno[0], Stat.REQ)
                spot.set_status(notno[1], Stat.REQ)
                changes += 1
    return changes

def score(grid: Grid) -> int:
    score = 0
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            spot = grid[row][col]
            shape = str(spot)
            if shape == "|":
                base = 2
            elif shape == "-":
                base = 3
            elif shape == "F":
                base = 5
            elif shape == "7":
                base = 7
            elif shape == "L":
                base = 11
            elif shape == "J":
                base = 13
            else:
                base = 0
            factor = 1 + row + col*1000
            score += base * factor
    return score

def main():
    test = read_input("2026-Day09.txt")
    printgrid(test)
    changes = 1
    while changes > 0:
        changes = sweep(test)
    printgrid(test)
    print(score(test))

if __name__ == '__main__':
    main()
