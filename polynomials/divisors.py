import math


def getPrimeDivisors(n: int) -> list[int]:
    """Возвращает уникальные простые делители числа n."""
    if n < 2:
        return []

    divisors: list[int] = []

    # 1. Быстро выносим двойки и тройки
    if n % 2 == 0:
        divisors.append(2)
        while n % 2 == 0:
            n //= 2

    if n % 3 == 0:
        divisors.append(3)
        while n % 3 == 0:
            n //= 3

    # 2. Перебираем только кандидатов вида 6k - 1 и 6k + 1
    d = 5
    step = 2
    limit = math.isqrt(n)

    while d <= limit:
        if n % d == 0:
            divisors.append(d)
            while n % d == 0:
                n //= d
            limit = math.isqrt(n)  # резко сужаем границу поиска после каждого найденного делителя!
        d += step
        step = 6 - step

    if n > 1:
        divisors.append(n)

    return divisors
