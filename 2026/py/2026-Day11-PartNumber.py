import re
from itertools import chain

class Condition:
    def __init__(self, direction: str, threshold: int):
        self.threshold = threshold
        if direction not in [">", "<"]:
            raise ValueError(f"Invalid direction: {direction}")
        self.direction = direction

    def __call__(self, acc: int) -> bool:
        if self.direction == ">":
            return acc > self.threshold
        elif self.direction == "<":
            return acc < self.threshold

class Action:
    def __init__(self, delta: int, flop: bool, cond: Condition):
        self.delta = delta
        self.flop = flop
        self.cond = cond

    def apply(self, acc: int) -> int:
        if self.cond and not self.cond(acc):
            return acc
        if self.flop:
            return -acc + self.delta
        else:
            return acc + self.delta

    def reverse(self, target:int) -> set[int]:
        if not self.flop:
            inv = target - self.delta
        else:
            inv = self.delta - target
        if not self.cond:
            return {inv}
        results = []
        if not self.cond(target):
            results.append(target)
        if self.cond(inv):
            results.append(inv)
        return set(results)

    def __repr__(self) -> str:
        s = f"acc + {self.delta}" if not self.flop else f"{self.delta} - acc"
        if self.cond:
            s += f" if {self.cond.direction} {self.cond.threshold}"
        return s

    @classmethod
    def from_groups(cls, groups: tuple) -> "Action":
        a = groups[0]
        op = groups[1]
        b = groups[2]
        flop = (op == "-" and b == "acc")
        delta = int([x for x in [a, b] if x != "acc"][0])
        if b != "acc" and op == "-":
            delta = -delta
        if len(groups) == 5:
            cond = Condition(groups[3], int(groups[4]))
        else:
            cond = None
        return cls(delta, flop, cond)

class AccumulateAction(Action):
    def __init__(self, delta: int):
        self.delta = delta

    def apply(self, acc: int) -> int:
        return acc + self.delta

def read_input(file) -> list[Action]:
    result: list[Action] = []
    cond_re = re.compile(r"acc = ([+-]?\d+|acc) ([+-]) ([+-]?\d+|acc) if acc ([><]) ([+-]?\d+)")
    acc_re = re.compile(r"acc = ([+-]?\d+|acc) ([+-]) ([+-]?\d+|acc)")
    with open(file, "r") as f:
        for line in f:
            if cond_re.match(line):
                x = (cond_re.match(line).groups())
            elif acc_re.match(line):
                x = acc_re.match(line).groups()
            else:
                raise ValueError(f"Invalid line: {line}")
            result.append(Action.from_groups(x))
    return result

def main():
    test = read_input("2026-Day11-test.txt")
    x = 2026
    for action in test:
        x = action.apply(x)
    print("part 1 test: ", x)

    input = read_input("2026-Day11.txt")
    x = 2026
    for action in input:
        x = action.apply(x)
    print("part 1: ", x)

    targets = {2026}
    for action in reversed(test):
        print(action)
        targets = set(chain.from_iterable((action.reverse(t) for t in targets)))
        print(targets)
    print("part 2 test: ", len(targets))

    targets = {2026}
    for idx, action in enumerate(reversed(input)):
        print(action)
        targets = set(chain.from_iterable(([action.reverse(t) for t in targets])))
        print(idx, len(targets))
    print(len(targets))
    


if __name__ == "__main__":
    main()