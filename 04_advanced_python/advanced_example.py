"""Decorators, generators, async, typing, and error handling."""

import asyncio
import time
from collections.abc import Callable, Iterator
from functools import wraps


def timed(func: Callable) -> Callable:
    """Decorator: print how long a function took."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.4f}s")
        return result

    return wrapper


def countdown(n: int) -> Iterator[int]:
    """Generator: yields values one at a time instead of building a list."""
    while n > 0:
        yield n
        n -= 1


@timed
def safe_divide(a: float, b: float) -> float | None:
    try:
        return a / b
    except ZeroDivisionError:
        print("Can't divide by zero!")
        return None


async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)  # pretend this is a network call
    return f"{name} done"


async def run_async_demo() -> None:
    # Both 'requests' run at the same time, so this takes ~1s, not 2s
    results = await asyncio.gather(fetch("A", 1), fetch("B", 1))
    print(results)


def main() -> None:
    print(list(countdown(3)))
    print(safe_divide(10, 2))
    print(safe_divide(1, 0))
    asyncio.run(run_async_demo())


if __name__ == "__main__":
    main()
