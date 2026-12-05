# If we list all the natural numbers below 10 that are multiples of 3 or 5,
# we get 3, 5, 6 and 9. The sum of these multiples is 23. Find the sum of
# all the multiples of 3 or 5 below 1000.


ans_10 = []
ans_1000 = []

NUM_1 = 10
NUM_2 = 1000


def is_div(num):
    if num % 3 == 0:
        return True
    if num % 5 == 0:
        return True
    return False


def aggregate(arr):
    sum = 0
    for i in arr:
        sum += i

    return sum


def bins(NUM, ans):
    for i in range(NUM):
        if is_div(i) == True:
            ans.append(i)
        else:
            continue


def main():
    bins(NUM_1, ans_10)
    sum = aggregate(ans_10)
    print(f"sum for {NUM_1} natural numbs = {sum}")

    bins(NUM_2, ans_1000)
    sum2 = aggregate(ans_1000)
    print(f"sum for {NUM_2} natural numbs = {sum2}")


if __name__ == "__main__":
    main()
