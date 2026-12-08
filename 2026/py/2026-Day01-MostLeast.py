from collections import Counter
from math import prod

def read_input(file):
    with open(file, 'r') as f:
        return [int(x.strip()) for x in f.readlines() if x.strip() != '']

def part1(input: list[int]) -> int:
    counter = Counter(input)
    top3 = counter.most_common(3)
    return prod(x[0] for x in top3)

def part2(input: list[int]) -> int:
    counter = Counter(input)
    bottom3 = counter.most_common()[-3:]
    print(bottom3)
    return prod(x[0] for x in bottom3)

def main():
    testinput = read_input('2026-Day01-test.txt')
    print("Test part1:", part1(testinput))
    print("Test part2:", part2(testinput))
    input = read_input('2026-Day01.txt')
    print("Part1:", part1(input))
    print("Part2:", part2(input))

if __name__ == '__main__':
    main()