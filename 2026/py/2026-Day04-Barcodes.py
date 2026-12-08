from itertools import chain

def parse_input(input: str) -> list[str]:
    return list[str](input.strip())

def read_tests(file) -> list[tuple[str, int]]:
    result = list[tuple[str, int]]()
    with open(file, 'r') as f:
        for line in f.readlines():
            (input, _, rawexp) = line.partition("#")
            result.append((parse_input(input), int(rawexp.strip())))
    return result

def read_input(file) -> list[str]:
    with open(file, 'r') as f:
        return [parse_input(line) for line in f.readlines()]

def min_instructions(input: list[str]) -> int:
    for modsize in range(1, len(input)+1):
        locks = ["?"] * modsize
        for i in range(len(input)):
            obs = input[i]
            seq = i % modsize
            exp = locks[seq]
            if exp == "?":
                locks[seq] = obs
                continue
            elif obs == "?":
                continue
            elif obs != exp: 
                break
        else:
            return modsize
    return 0

def printtest(desc: str, result: int, expected: int):
    if result == expected:
        print(f"Test {desc} passed: ", result)
    else:
        print(f"Test {desc} failed: {result} != {expected}")

def part1(input: list[str]) -> int:
    results = [min_instructions(line) for line in input]
    return sum(results)

def part2(input: list[str]) -> int:
    return min_instructions(list(chain.from_iterable(input)))

def main():
    tests = read_tests("2026-Day04-test.txt")
    for input, expected in tests:
        result = min_instructions(input)
        printtest(f"Test {input}", result, expected)
    input = read_input('2026-Day04.txt')
    print("Part1:", part1(input))
    print("Part2:", part2(input))

if __name__ == '__main__':
    main()