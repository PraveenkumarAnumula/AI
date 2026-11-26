"""Variables, control flow, and functions."""


def describe_number(n: int) -> str:
    """Return a short description of a number."""
    if n < 0:
        return f"{n} is negative"
    elif n == 0:
        return "zero"
    elif n % 2 == 0:
        return f"{n} is even"
    else:
        return f"{n} is odd"


def main() -> None:
    name = "Learner"  # str
    age = 30  # int
    height = 1.72  # float
    is_learning = True  # bool

    print(f"Hi {name}! age={age}, height={height}m, learning={is_learning}")

    for n in range(-1, 5):
        print(describe_number(n))


if __name__ == "__main__":
    main()
