"""Поиск корня характеристического многочлена перебором элементов GF(p)"""

class RootSearch():
    def find_root(self, f: list[int], p: int, verbose: bool=True) -> int | None:
        """
        Находит корень многочлена в поле GF(p) перебором.
        Возвращает корень или None, если корней нет.

        f: list[int] - многочлен, корень которого ищем;
        p: int - характеристика поля. 
        """
        if verbose:
            print(f"Ищем корень многочлена {f} в GF({p})...\n")
        
        for x in range(p):
            # Вычисляем f(x) mod p
            result = 0
            for i, coeff in enumerate(f):
                result = (result + coeff * pow(x, i, p)) % p
            
            if result == 0:
                if verbose:
                    print(f"Найден корень: x = {x}")
                    print(f"Проверка: f({x}) = {result}")
                    return x
        if verbose:
            print("Корней в GF(p) не найдено")
        return None