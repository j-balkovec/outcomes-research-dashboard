# The number 13521270961 is the first number that has exactly 25
# divisors and the sum of those divisors is divisible by 25.

# Find the sum of all numbers less than 10^15 that have exactly
# 25 divisors and the sum of those divisors is divisible by 25

# approach:
# find divisors for the num
#   for loop (n and then n) where if mod n = 0, add to list
#
# check list size; if 25 continue, if not exclude
#
# compute sum of the list
#   if div by 25 (mod = 0), then append to final list
#   else exclude

# assume first index in the list is the number
from collections import defaultdict

from tqdm import tqdm

LIMIT = 10**5
MAGIC_NUMBER = 25


def find_divisors(limit=LIMIT):
    div_pairs = defaultdict(list)  # n: divs[] --> 1: [], 6: [1, 2, 3]
    divs = []

    for i in tqdm(range(1, limit + 1)):
        for j in range(1, i + 1):
            if i % j == 0:
                div_pairs[i].append(j)

    return div_pairs


def is_divisible_25(num):
    return num % MAGIC_NUMBER == 0


def is_size_25(list):
    return len(list) == MAGIC_NUMBER


def check_lists(div_dict):
    passed = defaultdict(list)
    for num, div_list in div_dict.items():
        if is_size_25(div_list):
            passed[num] = div_list

    return passed


def find_sum(list):
    sum = 0
    for num in list:
        sum += num
    return sum


def find_sums(divs_dict):
    sum_dict = defaultdict.fromkeys(divs_dict)
    for k, v in divs_dict.items():
        sum_dict[k] = find_sum(v)

    return sum_dict


def find_div_by_25_sums(sum_dict):
    passed_sum_dict = defaultdict.fromkeys(sum_dict)
    for k, v in sum_dict.items():
        if is_divisible_25(v):
            passed_sum_dict[k] = True
        else:
            passed_sum_dict.pop(k)

    return passed_sum_dict


def print_dict(divs_dict):
    if not divs_dict:
        print("\t[N / A]")

    for k, v in divs_dict.items():
        print(f"{k} :\t{v}")


div_dict = find_divisors()
passed = check_lists(div_dict)
sums = find_sums(passed)
passed_sums = find_div_by_25_sums(sums)

print(f"[1] All possible divisors for a number {LIMIT}:\n")
print_dict(div_dict)
print()

print(
    f"[2] All possible divisors for a number {LIMIT} when size of list = {MAGIC_NUMBER}"
)
print_dict(passed)
print()

print(f"[3] All sums of lists in [2]")
print_dict(sums)
print()

print(f"[4] All [3] that are divisible by {MAGIC_NUMBER}")
print_dict(passed_sums)
print()
