from polynomials.poly_irreducible_search import IrreducibleSearch
from polynomials.galua_operations import GaluaOperations
import time

galuaOps = GaluaOperations()
irreducibleSearch = IrreducibleSearch()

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

def test_poly_sum_mod_p():
    """
    Проверка сложения с взятием коэффициентов по модулю p + f_mod
    """
    a = [8, 9]
    b = [5, 4]
    p = 7
    f_mod = [1, 2]
    res = galuaOps.polySum(a, b, p, f_mod=f_mod)
    print(f"TEST SUM MOD P + F_MOD\na = {a}\nb = {b}\np = {p}\nf_mod={f_mod}\nRESULT:{res}")

def test_poly_mul_with_fmod():
    """Проверка умножения + f_mod"""
    # В GF(2): (x+1)*(x+1) mod (x^2+x+1) = x^2+1 mod (x^2+x+1) = x
    a = [1, 1]         
    b = [1, 1]         
    p = 2
    f_mod = [1, 1, 1]  # x^2 + x + 1
    res = galuaOps.polyMul(a, b, p, f_mod)
    print(f"TEST MUL WITH FMOD\na = {a}\nb = {b}\np = {p}\nf_mod={f_mod}\nRESULT:{res}")
    # Ожидается: [0, 1] (то есть x)

def test_fast_pow() -> None:
    # поиск неприводимого многочлена по двум критериям
    n: int = 5
    p: int = 13
    
    f_mod=[1, 0, 0, 0, 1] # многочлен-модуль
    exp = 10_000_000

    start = time.time()
    f: list[int] = irreducibleSearch.polyIrreducibleSearch(n=n, p=p) # нашли неприводимый многочлен

    # запуск быстрого возведения в степень (poly)
    f_exp_mod = galuaOps.polyFastPow(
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

def test_operations() -> None:
    """
    Тестирует операции в поле Галуа
    """
    test_poly_sum_mod_p()
    print() 
    test_poly_mul_with_fmod()

if __name__ == '__main__':
    test_fast_pow()
    print()
    test_operations()
