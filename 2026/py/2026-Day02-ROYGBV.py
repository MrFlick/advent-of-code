from collections import Counter

SEQ = list('roygbv')

def read_input(file) -> list[str]:
    with open(file, 'r') as f:
        return parse_input(f.readline())

def parse_input(input: str) -> list[str]:
    return list(input.strip())

def part1(input: list[str]) -> int:
    seq_index = 0
    steps = 0
    for step in input:
        next_index = SEQ.index(step)
        if next_index > seq_index:
            steps += next_index - seq_index
        else:
            steps += len(SEQ) - seq_index + next_index
        seq_index = next_index
    return steps


def part2(input: list[int]) -> int:
    steps = 0
    seq_index = 0
    cmds = Counter(input)
    if seq_index in cmds:
        steps += cmds[seq_index] * len(SEQ)
        del cmds[seq_index]
    for next_index in [0, 5, 4, 3, 2, 1 ]:
        next_color = SEQ[next_index]
        if next_color in cmds:
            if next_index > seq_index:
                steps += next_index - seq_index
            else:
                steps += len(SEQ) - seq_index + next_index
            steps += (cmds[next_color]-1) * len(SEQ)
            del cmds[seq_index]
            seq_index = next_index
    return steps

def printtest(desc: str, result: int, expected: int):
    if result == expected:
        print(f"Test {desc} passed: ", result)
    else:
        print(f"Test {desc} failed: {result} != {expected}")

def main():
    testinput = read_input('2026-Day02-test.txt')
    printtest("part1 A", part1(parse_input("roygbv")), 11)
    printtest("part1 B", part1(parse_input("vbgyor")), 30)
    printtest("part1 C", part1(parse_input("vvvvvv")), 35)
    printtest("part2 A", part2(parse_input("vrvbvg")), 33)
    printtest("part2 B", part2(parse_input("groovyyoyo")), 55)
    printtest("part2 C", part2(parse_input("roygbvroygbvroygbv")), 103)
    # print("Test part2:", part2(testinput))
    input = read_input('2026-Day02.txt')
    print("Part1:", part1(input))
    print("Part2:", part2(input))

if __name__ == '__main__':
    main()