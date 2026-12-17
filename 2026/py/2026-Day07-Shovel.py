from abc import ABC, abstractmethod
from collections import deque, Counter
import re

Pos = tuple[int, int]
Locations = dict[str, Pos]
ResolveResult = tuple[str, Pos]

def add2(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] + b[0], a[1] + b[1])

def inv2(a: tuple[int, int]) -> tuple[int, int]:
    return (-a[0], -a[1])

class Mark(ABC):
    @abstractmethod
    def resolve(self, locations: Locations) -> ResolveResult:
        pass

    @abstractmethod
    def involved(self) -> list[str]:
        pass

    def contains(self, id: str) -> bool:
        return id in self.involved()

    def __str__(self) -> str:
        return self.__repr__()

    def __hash__(self) -> int:
        return hash(self.__repr__())

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Mark):
            return self.__repr__() == other.__repr__()
        return False

class LocationMark(Mark):
    def __init__(self, name: str, x: int, y: int):
        self.name = name
        self.pos = (x, y)

    def resolve(self, locations: Locations) -> ResolveResult:
        return (self.name, self.pos)

    def involved(self):
        return [ self.name ]

    def __repr__(self) -> str:
        return f"{self.name} is at {self.pos[0]},{self.pos[1]}"

class OffsetMark(Mark):
    def __init__(self, name: str, dx: int, dy: int, origin: str):
        self.name = name
        self.offset = (dx, dy)
        self.origin = origin

    def resolve(self, locations: Locations) -> ResolveResult:
        if self.origin in locations:
            pos = locations[self.origin]
            return (self.name, (pos[0] + self.offset[0], pos[1] + self.offset[1]))
        elif self.name in locations:
            pos = locations[self.name]
            return (self.origin, (pos[0] - self.offset[0], pos[1] - self.offset[1]))
        return None, None

    def involved(self):
        return [self.name, self.origin]

    def __repr__(self) -> str:
        return f"{self.name} is {self.offset[0]},{self.offset[1]} from {self.origin}"

class BetweenMark(Mark):
    def __init__(self, name: str, a: str, b: str):
        self.name = name
        self.a = a
        self.b = b

    def resolve(self, locations: Locations) -> ResolveResult:
        if self.a in locations and self.b in locations:
            posa = locations[self.a]
            posb = locations[self.b]
            return (self.name, ((posa[0] + posb[0]) // 2, (posa[1] + posb[1]) // 2))
        elif self.a in locations and self.name in locations:
            posa = locations[self.a]
            posx = locations[self.name]
            return (
                self.b, 
                ((posa[0] - posx[0]) * 2 + posa[0], 
                (posa[1] - posx[1]) * 2 + posa[1])
            )
        elif self.b in locations and self.name in locations:
            posx = locations[self.name]
            posb = locations[self.b]
            return (
                self.a, 
                ((posx[0] - posb[0]) * 2 + posb[0], 
                (posx[1] - posb[1]) * 2 + posb[1])
            )
        return None, None

    def involved(self):
        return [self.name, self.a, self.b]


    def __repr__(self) -> str:
        return f"{self.name} is between {self.a} and {self.b}"

class OffsetChain():
    def __init__(self, mark: OffsetMark):
        self.root = mark.origin
        self.nodes = dict()
        self.nodes[mark.origin] = (0,0)
        self.nodes[mark.name] = mark.offset

    def contains(self, id: str) -> bool:
        return id == self.root or id in self.nodes

    def overlaps(self, other: "OffsetChain") -> bool:
        return bool(set(self.nodes.keys()) & set(other.nodes.keys()))

    def add(self, mark: OffsetMark):
        if mark.origin in self.nodes:
            offset = add2(self.nodes[mark.origin], mark.offset)
            self.nodes[mark.name] = offset
        elif mark.name in self.nodes:
            offset = add2(self.nodes[mark.name], inv2(mark.offset))
            self.nodes[mark.origin] = offset

    def merge(self, other: "OffsetChain"):
        overlap = set(self.nodes.keys()) & set(other.nodes.keys())
        if not overlap:
            return None
        common = overlap.pop()
        offset = add2(inv2(other.nodes[common]),self.nodes[common])
        for node in other.nodes:
            if node not in self.nodes:
                self.nodes[node] = add2(other.nodes[node], offset)

    def __repr__(self) -> str:
        return f"OffsetChain({self.root}, {self.nodes})"

def read_input(file: str) -> list[tuple[str, int, int]]:
    location_re = re.compile(r"(\w+) is at (\d+),(\d+)")
    offset_re = re.compile(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)")
    between_re = re.compile(r"(\w+) is between (\w+) and (\w+)")

    marks = list[Mark]()
    with open(file, "r") as f:
        for line in f:
            line = line.strip()
            if location_re.match(line):
                name, x, y = location_re.match(line).groups()
                marks.append(LocationMark(name, int(x), int(y)))
            elif offset_re.match(line):
                name, dx, dy, origin = offset_re.match(line).groups()
                marks.append(OffsetMark(name, int(dx), int(dy), origin))
            elif between_re.match(line):
                name, a, b = between_re.match(line).groups()
                marks.append(BetweenMark(name, a, b))
            else:
                raise ValueError(f"Invalid line: {line}")
    return marks

def find_locations(marks: list[Mark]) -> tuple[Locations, list[Mark]]:
    walk = marks.copy()
    next_walk: list[Mark] = []
    locations: dict[str, Pos] = {}
    while walk:
        for mark in walk:
            name, pos = mark.resolve(locations)
            if pos is not None:
                locations[name] = pos
            else:
                next_walk.append(mark)
        if len(walk) == len(next_walk):
            print(f"Walk is stuck: {len(next_walk)}")
            return locations, next_walk
        walk = next_walk
        next_walk = []
    return locations, next_walk

def part1(marks: list[Mark]) -> Pos:
    locations, _ = find_locations(marks)
    return locations["SHOVEL"]

def crawl(start: str, inputs: list[Mark], locations: Locations) -> list[Mark]:
    visited = set()
    #q = deque([mark for mark in list if mark.contains(start)])
    q = deque([(start, [])])

    while q:
        node, path = q.popleft()
        visited.add(node)
        marks = [mark for mark in inputs if mark.contains(node)]
        for mark in marks:
            involved = [involved for involved in mark.involved()]
            for dest in involved:
                if dest in locations:
                    print(locations[dest], path)
                    return path
            for involved in mark.involved():
                if involved not in visited:
                    q.append((involved, path + [mark]))
    return None

def findchains(marks: list[Mark]) -> list[OffsetChain]:
    chains = list[OffsetChain]()
    for mark in (m for m in marks if isinstance(m, OffsetMark)):
        for chain in chains:
            if chain.contains(mark.name) or chain.contains(mark.origin):
                chain.add(mark)
                break
        else:
            chains.append(OffsetChain(mark))
    result = []
    while chains and (chain:=chains.pop()):
        for c in result:
            if c!= chain and c.overlaps(chain):
                c.merge(chain)
                break
        else:
            result.append(chain)
    return result

def part2(marks: list[Mark]) -> Pos:
    locations, unresolved = find_locations(marks)    
    chains = findchains(unresolved)
    for between in (b for b in unresolved if isinstance(b, BetweenMark)):
        for chain in chains:
            if sum(chain.contains(x) for x in [between.a, between.b, between.name] ) > 1:
                print(chain.nodes, between)
    betweens = [m for m in unresolved if isinstance(m, BetweenMark)]
    for b in betweens:
        left, center, right = None, None, None
        for i, c in enumerate(chains):
            if c.contains(b.a):
                left = i
            if c.contains(b.b):
                right = i
            if c.contains(b.name):
                center = i
        print(left, center, right, b.name)

    for chain in chains:
        for point in chain.nodes.keys():
            if point in locations:
                print("found", point)


    return (0,0)
    return locations["X"]

def main():
    test = read_input("2026-Day07-test.txt")
    print("Part 1 test", part1(test))

    input = read_input("2026-Day07.txt")
    print("Part 1", part1(input))
    print("Part 2", part2(input))


if __name__ == '__main__':
    main()