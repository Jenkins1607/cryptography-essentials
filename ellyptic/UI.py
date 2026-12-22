"""Интерфейс для вывода результатов заданий по эллиптическим кривым."""


class UI:
    """Статический класс для форматированного вывода."""

    @staticmethod
    def header(title: str):
        print(f"\n{'='*50}")
        print(f"{title:^50}")
        print(f"{'='*50}")

    @staticmethod
    def info(label: str, value):
        print(f"{label}: {value}")

    @staticmethod
    def canonical_form(A: int, B: int):
        print(f"Канонический вид: Y^2 = X^3 + {A}X + {B}")

    @staticmethod
    def gf2_params(a: int, b: int):
        print(f"a = {a} (t^3+t^2+1)")
        print(f"b = {b} (t^2+t)")

    @staticmethod
    def error(msg: str):
        print(f"\nError: {msg}")

    @staticmethod
    def success(msg: str):
        print(f"\nGood Job: {msg}")