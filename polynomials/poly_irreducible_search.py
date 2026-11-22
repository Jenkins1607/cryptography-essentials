"""
Модуль поиска неприводимого многочлена
над полем Галуа GF(p), где p - модуль

2 критерий: если ранг равен степень многочлена - 1) 
"""
import secrets
import numpy as np
from polynomials.poly_gcd import polyTrim, polyGCD
from polynomials.poly_fast_pow import polyFastPow
from gauss import execGaussMethod

def polyIrreducibleSearch(p: int, n: int) -> list[int]:
    """
    Возвращает неприводимый многочлен
    в формате списка коэффициентов.

    Включает две проверки по критерию Баттлера:
    1) GCD(f, f') == 1
    2) Критерий Фронебиуса(?)

    p: int - модуль;
    n: int - степень многочлена
    """
    while True:
        # создаем список длины n
        f: list[int] = [secrets.randbelow(p) for _ in range(n)]
        # нормировка (гарантируем длину n + 1)
        f.append(1)  # Нормировка: старший коэффициент = 1
            
        # Убираем ведущие нули 
        f = polyTrim(f)
        if len(f) != n + 1:
            continue  # Степень не совпадает, генерируем заново

        f_derivative = polyDerivative(f, p)
        gcd = polyGCD(f, f_derivative, p)

        # ПЕРВЫЙ КРИТЕРИЙ
        if len(gcd) > 1:  # НОД != 1, есть кратные корни
            continue

        # ВТОРОЙ КРИТЕРИЙ
        if isIrreducible(f, p):
            print(f"Найден неприводимый многочлен: {f}")
            return f

def polyDerivative(f: list[int], p: int) -> list[int]:
    """
    Возвращает список коэффициентов
    производной.

    Формула: f[i] = c(x_i)^n =>
    f'[i] = n*c*(x_i)^(n-1) mod p

    f: list[int] - многочлен степени n.
    p: int - модуль.
    """
    if len(f) <= 1:
        return [0]
    # список коэффициентов производной
    f_derivative: list[int] = []
    N: int = len(f) # степень многочлена

    for i in range(1, N):
        exp = i
        f_derivative.append(exp*f[i] % p)

    f_derivative = polyTrim(f_derivative)

    return f_derivative

# ===МАТРИЧНЫЕ ПРЕОБРАЗОВАНИЯ (ВТОРОЙ КРИТЕРИЙ)===
def isIrreducible(f: list[int], p: int) -> bool:
    """
    Второй критерий: rank(Q - I) == n - 1  =>  f неприводим.
    Предполагается, что первый критерий пройден.

    f: list[int] - многочлен степени n;
    p: int - модуль (простое число).
    """
    n = len(f) - 1

    # строки матрицы: x^(i*p) mod f, дополненные нулями до длины n
    Q: list[list[int]] = []
    for i in range(n):
        row = polyFastPow(base=[0, 1], exp=i * p, f_mod=f, p=p)
        Q.append(row + [0] * (n - len(row)))

    # M = Q - I (по модулю p)
    M: list[list[int]] = [
        [(Q[i][j] - int(i == j)) % p for j in range(n)]
        for i in range(n)
    ]

    # b - нулевой вектор: система всегда совместна, исключение не возникнет
    E: np.ndarray = execGaussMethod(A=M, b=[0] * n, mod=p)

    # ранг = число строк, в которых осталась ненулевая часть A
    rank = int(np.count_nonzero(np.any(E[:, :-1] != 0, axis=1)))

    return rank == n - 1


if __name__ == "__main__":
    p = 5
    n = 5

    f = polyIrreducibleSearch(p=p, n=n)
    print("Неприводимый многочлен:", f)
    n = 5
    p = 5

# f = polyIrreducibleSearch(n=n, p=p)
# print(f)
# f_mod = [1, 0, 1]
# res = getRankMatrix(f=f, f_mod=f_mod, p=p)

# print(res)