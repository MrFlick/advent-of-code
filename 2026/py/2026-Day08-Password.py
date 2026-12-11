from math import floor, sqrt

def part1(seed: str, start: int, length: int) -> str:
    pwd = seed
    i = 0
    while len(pwd) < (start + length):
        if i > 0:
            new = pwd[(2*i):(i-1):-1]
        else:
            new = pwd[0]
        pwd += new
        i += 1
    return pwd[(start-1):start+length-1]

def resolvedigit(seed: str, pos: int) -> str:
    p = pos
    while p > len(seed):
        p = p - len(seed)
        n = floor((-1+sqrt(8*p))/2)
        t = (n+1)*n // 2
        p = 2 * n - (p - t) + 2
    return seed[p-1]

def part2(seed, start, length):
    return "".join(resolvedigit(seed, x) for x in range(start, start + length))


print(part1("abcde", 60,8))
print(part1("njdpgsrw", 1342,16))

print(part2("abcde", 60+100000000000000,8))
print(part2("njdpgsrw", 1342+100000000000000,16))

