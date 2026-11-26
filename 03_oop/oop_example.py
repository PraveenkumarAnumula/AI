"""Classes, inheritance, and dataclasses."""

from dataclasses import dataclass


class Animal:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return "..."

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.name!r})"


class Dog(Animal):  # Dog inherits from Animal
    def speak(self) -> str:
        return f"{self.name} says Woof!"


@dataclass
class Book:
    """A dataclass writes __init__, __repr__ and __eq__ for you."""

    title: str
    author: str
    pages: int = 0


def main() -> None:
    pets = [Animal("Generic"), Dog("Rex")]
    for pet in pets:
        print(repr(pet), "->", pet.speak())

    book = Book("Fluent Python", "Luciano Ramalho", 1000)
    print(book)
    print(book == Book("Fluent Python", "Luciano Ramalho", 1000))  # True


if __name__ == "__main__":
    main()
