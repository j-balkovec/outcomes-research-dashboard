CUSTOMER_TYPE_DISCOUNT = {"premium": 0.90, "VIP": 0.80}

CUPONS = {"SAVE10": 10, "SAVE20": 20}

TAX_MULTIPLIER = 0.2

ELECTRONICS = 0.95
BOOKS = 0.9
CLOTHING = 0.85


def apply_discount(total, customer_type):
    if customer_type == "premium":
        total *= CUSTOMER_TYPE_DISCOUNT["premium"]
    elif customer_type == "vip":
        total *= CUSTOMER_TYPE_DISCOUNT["VIP"]

    return total


def apply_coupon(total, coupon):
    if coupon == "SAVE10":
        total -= CUPONS["SAVE10"]
    elif coupon == "SAVE20":
        total -= CUPONS["SAVE20"]

    return total


def apply_tax(total):
    total = max(0, total)
    tax = total * TAX_MULTIPLIER
    return tax, total + tax


def process_items(items):
    total = 0
    result = []

    for i in range(len(items)):
        item = items[i]

        if item["price"] < 0 or item["quantity"] < 0:
            raise ValueError("Invalid item")

        p = item["price"] * item["quantity"]

        if item["category"] == "electronics":
            p *= ELECTRONICS
        elif item["category"] == "books":
            p *= BOOKS
        elif item["category"] == "clothing":
            p *= CLOTHING

        total += p

        result.append({"name": item["name"], "subtotal": round(p, 2)})

    return total, result


def process_cart(items, customer_type, coupon):

    total, result = process_items(items)
    total = apply_discount(total, customer_type)
    total = apply_coupon(total, coupon)
    tax, final = apply_tax(total)

    return {
        "items": result,
        "subtotal": round(total, 2),
        "tax": round(tax, 2),
        "total": round(final, 2),
    }


def run_tests():
    cart = [
        {"name": "Laptop", "price": 1000, "quantity": 1, "category": "electronics"},
        {"name": "Book", "price": 30, "quantity": 2, "category": "books"},
    ]

    a = process_cart(cart, "regular", "NONE")
    assert a["total"] == 1204.80

    b = process_cart(cart, "premium", "SAVE10")
    assert b["total"] == 1072.32

    c = process_cart([], "vip", "SAVE20")
    assert c["total"] == 0

    try:
        process_cart(
            [{"name": "Bad", "price": -5, "quantity": 1, "category": "other"}],
            "regular",
            "NONE",
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass

    print("All tests passed!")


if __name__ == "__main__":
    run_tests()
