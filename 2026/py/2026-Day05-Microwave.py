from abc import ABC, abstractmethod
import re 
from collections import deque

class Button(ABC):
    @abstractmethod
    def press(self, int) -> int:
        pass

    def __str__(self) -> str:
        return self.__repr__()

class OctButton(Button):
    def press(self, input: int) -> int:
        rest = input
        out = 0
        base = 0
        while rest > 0:
            val = rest % 8
            out += val * 10**base
            rest -= val
            rest //= 8
            base += 1
        return out
    
    def __repr__(self) -> str:
        return "[oct]"

class BkspButton(Button):
    def press(self, input: int) -> int:
        return input // 10

    def __repr__(self) -> str:
        return "[bksp]"

class SwapButton(Button):
    def __init__(self, num_from: int, num_to: int):
        self.num_from = num_from
        self.num_to = num_to

    def press(self, input: int) -> int:
        if input == 0 and self.num_from == 0:
            return self.num_to
        rest = input
        out = 0
        base = 0
        while rest > 0:
            dig = rest % 10
            if dig == self.num_from:
                dig = self.num_to
            out += dig * 10**base
            rest //= 10
            base += 1
        return out

    def __repr__(self) -> str:
        return f"[{self.num_from}->{self.num_to}]"

class AppendButton(Button):
    def __init__(self, num: int):
        self.num = num

    def press(self, input: int) -> int:
        return input * 10 + self.num

    def __repr__(self) -> str:
        return f"[{self.num}]"

class MultButton(Button):
    def __init__(self, num: int):
        self.num = num

    def press(self, input: int) -> int:
        return input * self.num

    def __repr__(self) -> str:
        return f"[*{self.num}]"

class DivideButton(Button):
    def __init__(self, num: int):
        self.num = num

    def press(self, input: int) -> int:
        return input // self.num

    def __repr__(self) -> str:
        return f"[/{self.num}]"

def parse_button(code: str) -> Button:
    if code == 'oct':
        return OctButton()
    elif code == 'bksp':
        return BkspButton()
    elif code.startswith('*'):
        return MultButton(int(code[1:]))
    elif code.startswith('/'):
        return DivideButton(int(code[1:]))
    elif '->' in code:
        left, _, right = code.partition('->')
        return SwapButton(int(left), int(right))
    elif code.isdigit():
        return AppendButton(int(code))
    else:
        raise ValueError(f"Invalid button code: {code}")

def parse_buttons(input: str) -> list[Button]:
    buttons = []
    pattern = re.compile(r'\[([^]]+)\]')
    for match in pattern.finditer(input):
        code = match.group(1)
        buttons.append(parse_button(code))        
    return buttons


def part1(buttons: list[Button], max_depth: int) -> int:
    cache = dict[int, (int, str)]()
    def rec(value: int, depth: int, frompath: str) -> int:
        nonlocal cache
        for button in buttons:
            path = frompath + str(button)
            next_value = button.press(value)
            if next_value not in cache:
                cache[next_value] = (depth, path)
            else:
                prev_depth, _ = cache[next_value]
                if prev_depth <= depth:
                    continue
                cache[next_value] = (depth, path)
            if depth < max_depth:
                rec(next_value, depth + 1, path)
        return value
    cache[0] = (0, "")
    rec(0, 1, "")
    return sum(cache.keys())

def part2(buttons: list[Button], max_value: int) -> int:
    cache = dict[int, (int, str)]()
    cache[0] = (0, "")
    queue = deque[int, str, int]([])
    queue.append((0, "", 1))
    
    while queue:
        value, frompath, depth = queue.popleft()
        for button in buttons:
            path = frompath + str(button)
            next_value = button.press(value)
            if next_value > max_value:
                continue
            if next_value not in cache:
                cache[next_value] = (depth, path)
            else:
                prev_depth, _ = cache[next_value]
                if prev_depth <= depth:
                    continue
                cache[next_value] = (depth, path)
            queue.append((next_value, path, depth + 1))

    return sum(cache.keys())

def main():
    testinput = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
    print("Part 1 test", part1(testinput, 3))
    print("Part 2 test", part2(testinput, 9999))
    input = parse_buttons("[1->9] [oct] [*9] [3] [0->9] [bksp] [/2] [*8] [7]")
    print("Part 1", part1(input, 3))
    print("Part 2", part2(input, 9999))

if __name__ == '__main__':
    main()