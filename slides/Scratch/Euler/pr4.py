from math import prod

LIMIT = 2026
MOD = 10**9


def find_primes(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"

    for p in range(2, int(limit**0.5) + 1):
        if sieve[p]:
            sieve[p * p :: p] = b"\x00" * ((limit - p * p) // p + 1)

    return [p for p in range(2, limit + 1) if sieve[p]]


def find_median_prime_list(limit):
    primes = find_primes(limit)
    n = len(primes)

    # dp[i][s] = number of subsets of primes[i:]
    # whose elements sum to s
    dp = [[0] * (limit + 1) for _ in range(n + 1)]
    dp[n][0] = 1

    for i in range(n - 1, -1, -1):
        p = primes[i]
        dp[i][:] = dp[i + 1][:]

        for s in range(p, limit + 1):
            dp[i][s] += dp[i + 1][s - p]

    total = dp[0][limit]

    # Zero-based median index, accounting for even counts
    rank = (total - 1) // 2

    result = []
    remaining = limit
    start = 0

    while remaining > 0:
        for j in range(start, n):
            p = primes[j]

            if p > remaining:
                break

            # Number of valid lists starting with this prime
            count = dp[j + 1][remaining - p]

            if rank >= count:
                rank -= count
            else:
                result.append(p)
                remaining -= p
                start = j + 1
                break
        else:
            raise ValueError("No valid median list found")

    return total, result


if __name__ == "__main__":
    count, median = find_median_prime_list(LIMIT)

    print("Total lists:", count)
    print("Median list:", median)
    print("Sum:", sum(median))
    print("Last nine digits:", prod(median) % MOD)
