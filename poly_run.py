from polynomials.poly_irreducible_search import polyIrreducibleSearch
from polynomials.poly_fast_pow import polyFastPow
import time

def showPrints(
        n: int,
        p: int,
        f: list[int],
        f_mod: list[int],
        exp: int, 
        f_exp_mod: list[int],
        time_of_work: float
):
    print("Вводные данные:\n")
    print(f"n={n} (степень многочлена)")
    print(f"p={p} (характеристика поля)")
    print(f"f={f} (неприводимый многочлен)")
    print(f"f_mod={f_mod} (многочлен-модуль)")
    print(f"exp={exp} (натуральная степень)")

    print("РЕЗУЛЬТАТ БЫСТРОГО ВОЗВЕДЕНИЯ В СТЕПЕНЬ:")
    print(f_exp_mod)
    print()
    print("Время работы алгоритма:")
    print(f"{time_of_work:.6f}")

def main() -> None:
    # поиск неприводимого многочлена по двум критериям
    n: int = 5
    p: int = 13
    
    f_mod=[1, 0, 0, 0, 1] # многочлен-модуль
    exp = 10_000_000

    start = time.time()
    f: list[int] = polyIrreducibleSearch(n=n, p=p) # нашли неприводимый многочлен

    # запуск быстрого возведения в степень (poly)
    f_exp_mod = polyFastPow(
        base=f, 
        exp=exp, 
        f_mod=f_mod, 
        p=p
        )

    end = time.time()

    time_of_work = end - start 

    showPrints(
        n,
        p,
        f,
        f_mod,
        exp,
        f_exp_mod,
        time_of_work
    )

if __name__ == '__main__':
    main()