"""Запуск всех заданий по эллиптическим кривым."""

from ellyptic.ellyptic_operations import EllypticOperations
from ellyptic.UI import UI


def task1(a1: int, a2: int, a3: int, a4: int, a6: int, p: int):
    """Приведение к каноническому виду над GF(p)."""
    ops = EllypticOperations()
    A, B = ops.to_canonical_gf(a1=a1, a2=a2, a3=a3, a4=a4, a6=a6, p=p)
    UI.canonical_form(A, B)
    return A, B


def task2(A: int, B: int, p: int):
    """Проверка сингулярности и подсчёт точек над GF(p)."""
    ops = EllypticOperations()
    is_ok = ops.is_nonsingular(A, B, p)
    count, points = ops.find_points_gf(A, B, p)
    UI.info("Несингулярная", is_ok)
    UI.info("Количество точек", count)
    return count, points


def task3(A: int, B: int, p: int):
    """Поиск элемента наибольшего порядка над GF(p)."""
    ops = EllypticOperations()
    pt, max_ord = ops.find_max_order_element(A=A, B=B, p=p)
    UI.info("Элемент наибольшего порядка", pt)
    UI.info("Порядок", max_ord)
    return pt, max_ord


def task4(a_gf2: int, b_gf2: int):
    """Кривая над GF(2^8): проверка сингулярности и подсчёт точек."""
    ops = EllypticOperations()
    is_ok = ops.is_nonsingular_char2(a_gf2, b_gf2)
    count, points = ops.find_points_gf2_8(a_gf2, b_gf2)
    UI.gf2_params(a_gf2, b_gf2)
    UI.info("Несингулярная", is_ok)
    UI.info("Количество точек", count)
    return count, points


def main():
    # ПАРАМЕТРЫ
    P_GF17 = 17
    A1, A2, A3, A4, A6 = 5, 5, -7, -4, 6
    
    A_GGF2 = 0b1101   # t^3 + t^2 + 1
    B_GGF2 = 0b0110   # t^2 + t

    # ЗАПУСК РЕШЕНИЯ ВСЕХ ПУНКТОВ
    UI.header("ЗАДАЧА 1: Приведение к каноническому виду")
    A, B = task1(A1, A2, A3, A4, A6, P_GF17)

    UI.header("ЗАДАЧА 2: Сингулярность и количество точек GF(17)")
    count, pts = task2(A, B, P_GF17)

    UI.header("ЗАДАЧА 3: Элемент наибольшего порядка GF(17)")
    pt, order = task3(A, B, P_GF17)

    UI.header("ЗАДАЧА 4: Кривая над GF(2^8)")
    count2, pts2 = task4(A_GGF2, B_GGF2)



if __name__ == "__main__":
    main()