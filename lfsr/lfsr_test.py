"""Интерфейс и тесты для анализа линейных регистров сдвига (LFSR)."""

from polynomials.poly_irreducible_search import IrreducibleSearch
from lfsr.lfsr_sequence_operations import SequenceOperations
from lfsr.lfsr_root import RootSearch
from lfsr.formula import Formula
from lfsr.lfsr_ui import lfsrUI

# Инициализация модулей
seq_ops = SequenceOperations()
formula_calc = Formula()
root_search = RootSearch()
irred_search = IrreducibleSearch()
UI = lfsrUI

class Test:
    """Логика тестирования LFSR."""

    def __init__(self, a: list[int], p_list: list[int], s_init: list[int]):
        """
        a: коэффициенты обратной связи;
        p_list: список модулей полей;
        s_init: вектор инициализации.
        """
        self.a = a
        self.p_list = p_list
        self.s_init = s_init

    def test_reducible(self):
        """Тест для приводимых многочленов (по заданию)."""
        n = 2021
        k = len(self.a)

        for p in self.p_list:
            UI.header(f"ЗАПУСК ДЛЯ p = {p}")

            # 1. Прямое вычисление
            result = seq_ops.find_S_n(self.a, self.s_init, p, n)
            UI.info(f"S_{n} (прямое)", result)

            # 2. Характеристический многочлен
            f_char = seq_ops.build_characteristic_polynomial(self.a, p)
            UI.info("Характеристический многочлен", f_char)

            # 3. Проверка неприводимости
            is_irred = irred_search.check_characteristic_polynomial(f=f_char, p=p)

            if is_irred:
                UI.info("Статус", "НЕПРИВОДИМ")
                period = seq_ops.get_sequence_period(f=f_char, p=p)
                UI.info("Период", period)
            else:
                UI.info("Статус", "ПРИВОДИМ")
                root = root_search.find_root(f_char, p)
                UI.info("Найден корень", root)

    def test_irreducible(self):
        """Тест для случайно сгенерированного неприводимого многочлена."""
        N = 2021
        p = self.p_list[0]
        k = len(self.s_init)

        UI.header(f"ТЕСТ НЕПРИВОДИМОГО МНОГОЧЛЕНА (p={p}, k={k})")

        # 1. Генерация
        f = irred_search.polyIrreducibleSearch(n=k, p=p)
        UI.info("Неприводимый многочлен", f)

        # 2. Коэффициенты
        coeffs = seq_ops.get_feedback_coeffs(f=f, p=p)
        UI.info("Коэфф. обратной связи", coeffs)

        # 3. Вектор инициализации
        s_init = [0] * (k - 1) + [1]
        UI.info("Вектор инициализации", s_init)

        # 4. Прямое вычисление
        S_direct = seq_ops.find_S_n(n=N, s_init=s_init, a=coeffs, p=p)
        UI.info(f"S_{N} (прямое)", S_direct)

        # 5. Период
        period = seq_ops.get_sequence_period(f=f, p=p)
        UI.info("Период последовательности", period)

        # 6. Явная формула
        UI.header("ПУНКТ 5: ЯВНАЯ ФОРМУЛА")
        
        roots, betas = formula_calc.get_explicit_formula(f=f, s_init=s_init, p=p)
        
        UI.list_items("Корни в GF(p^k)", roots)
        UI.list_items("Коэффициенты β", betas)

        # 7. Вычисление по формуле
        S_explicit = formula_calc.compute_S_n_explicit(roots, betas, N, f, p)
        UI.info(f"S_{N} (явная формула)", S_explicit)

        # 8. Сравнение
        UI.header("ФИНАЛЬНОЕ СРАВНЕНИЕ")
        UI.info("Прямое вычисление", S_direct)
        UI.info("Явная формула", S_explicit)

        if S_direct == S_explicit:
            UI.success("РЕЗУЛЬТАТЫ СОВПАДАЮТ")
        else:
            UI.error("РЕЗУЛЬТАТЫ НЕ СОВПАДАЮТ")


def main() -> None:
    # Параметры из задания: a=44, b=2, c=26, d=9 p* = 12097171; д**) 10461401807
    a = [9, 26, 2, 44]
    # p_list = [43, 101, 2017]
    # p_list = [12097171]
    p_list = [10461401807]
    s_init = [0, 0, 0, 1]

    test = Test(a=a, p_list=p_list, s_init=s_init)
    
    # Запуск тестов
    print("==================================================")
    print("ТЕСТ ПРИВОДИМЫХ")
    print("==================================================")
    test.test_reducible()
    print()
    print("==================================================")
    print("ТЕСТ НЕПРИВОДИМЫХ")
    print("==================================================")
    test.test_irreducible()


if __name__ == '__main__':
    main()