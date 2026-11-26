"""Lists, dicts, sets, tuples, and comprehensions."""

from collections import Counter


def main() -> None:
    fruits = ["apple", "banana", "cherry", "apple"]  # list (ordered, mutable)
    point = (3, 4)  # tuple (ordered, immutable)
    prices = {"apple": 1.2, "banana": 0.5}  # dict (key -> value)
    unique_fruits = set(fruits)  # set (no duplicates)

    x, y = point  # tuple unpacking
    print(f"point: x={x}, y={y}")
    print("unique:", sorted(unique_fruits))
    print("cherry price:", prices.get("cherry", "unknown"))

    # Comprehensions: build collections in one readable line
    lengths = [len(f) for f in fruits]
    upper = {f: f.upper() for f in unique_fruits}
    print("lengths:", lengths)
    print("upper:", upper)

    print("counts:", Counter(fruits))


if __name__ == "__main__":
    main()
