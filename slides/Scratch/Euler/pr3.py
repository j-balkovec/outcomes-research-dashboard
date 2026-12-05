# A number is a perfect square, or a square number, if it is the square of a positive
# intiger. For example, 25 is a square number becasue 5^2 = 5 x 5 = 25; it is also an
# odd square
#
# The first 5 square numbers are: 1, 4, 9, 16, 25, and the sum of those odd squares
# is 1 + 9 + 25 = 35
#
# Among the first 606 thousand sqwuare numbers, what is the sum of all the odd squares

# notes:
# find the sum of all odd squares up to 606000
# find all squares (list), then check if odd or even, finally sum and print

from functools import reduce

LIMIT = 606000


def is_odd(num):
    return num % 2 != 0


def square(num):
    return num**2


def find_squares(limit):
    return [square(sq) for sq in range(0, limit) if is_odd(square(sq))]


def sum_squares(limit=LIMIT):
    squares = find_squares(LIMIT)
    return reduce(lambda result, current: result + current, squares)


def main():
    sum = sum_squares(LIMIT)
    print(f"Sum of all squares up to: {LIMIT}")
    print(f"Sum: {sum}")


if __name__ == "__main__":
    main()
