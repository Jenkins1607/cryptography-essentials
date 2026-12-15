"""
Операции в полях Галуа
"""
class GaluaOperations():
    def __init__(self):
        pass

    def polyMonic(self, a: list[int], p: int) -> list[int]:
        """Делит многочлен на старший коэффициент -> старший коэффициент = 1.
        Обратный элемент: c^(-1) = c^(p-2) (mod p) (малая теорема Ферма, быстрая степень)."""
        if not a:
            return a
        inv = pow(a[-1], p - 2, p)
        return [c * inv % p for c in a]


    def polyMod(self, a: list[int], b: list[int], p: int) -> list[int]:
        """
        Возвращает остаток от деления многочленов (a делить на b).
        Ограничения: a_length > b_length else return a.

        a: list[int] - многочлен;
        b: list[int] - многочлен.
        """

        a_length = len(a)
        b_length = len(b)

        if a_length < b_length:
            return a

        r = a[:] # безопасно копируем а
        inv_elem = pow(b[-1], p - 2, p)

        while len(r) >= len(b):
            coef = (r[-1] * inv_elem) % p # на что домножить f, чтобы убить старший член r
            shift = len(r) - len(b) # сдвиг 

            for i, f_i in enumerate(b):
                r[shift + i] = (r[shift + i] - coef * f_i) % p

            r = self.polyTrim(r)

        return r

    def polySum(self, a: list[int], b: list[int], p: int, f_mod: list[int] | None = None) -> list[int]:
        """Возвращает сумму многочленов a + b (mod p)."""
        len_a, len_b = len(a), len(b)
        min_len = min(len_a, len_b)

        # Складываем общие коэффициенты
        result = [(a[i] + b[i]) % p for i in range(min_len)]

        # Добавляем хвост более длинного многочлена
        if len_a > len_b:
            result += [x % p for x in a[min_len:]]
        elif len_b > len_a:
            result += [x % p for x in b[min_len:]]

        if f_mod is not None:
            result = self.polyMod(a=result, b=f_mod, p=p)
        
        result = self.polyTrim(result)
        
        return result

    def polySub(self, a: list[int], b: list[int], p: int) -> list[int]:
        """Возвращает разность многочленов a - b (mod p)."""
        max_len = max(len(a), len(b))
        result = []
        
        for i in range(max_len):
            val_a = a[i] if i < len(a) else 0
            val_b = b[i] if i < len(b) else 0
            result.append((val_a - val_b) % p)
            
        return self.polyTrim(result) # Убираем ведущие нули

    def polyMul(self, f1: list[int], f2: list[int], p: int, f_mod: list[int] | None = None) -> list[int]:
        """
        Возвращает произведение многочленов.
        f1: list[int] - многочлен;
        f2: list[int] - многочлен.
        p: int - модуль.
        """

        LEN_F1 = len(f1)
        LEN_F2 = len(f2)
        RESULT_LENGTH = (LEN_F1 + LEN_F2) - 1

        product = [0] * RESULT_LENGTH

        for i in range(LEN_F1):
            for j in range(LEN_F2):
                product[i + j] = (product[i + j] + f1[i] * f2[j]) % p

        
        product = self.polyTrim(product)
        # берем результат по модулю многочлена f_mod
        if f_mod is not None:
            product = self.polyMod(a=product, b=f_mod, p=p)

        return product 

    def polyTrim(self, f: list[int]) -> list[int]:
        """
        Убирает нули из конца массива (многочлена f).
        f: list[int] - многочлен степени n
        """
        n = len(f)
        while n and f[n - 1] == 0:
            n -= 1
        return f[:n]

    def polyFastPow(self, base: list[int], exp: int, f_mod: list[int], p: int) -> list[int]:
        """
        Быстрое возведение 
        многочлена base в степень 
        exp по модулю многочлена f.
        
        base: list[int] - многочлен;
        exp: int - степень для base;
        f_mod: list[int] - многочлен (модуль);
        p: int - характеристика поля.
        """

        result = [1]
        current_exp = exp
        current_base = self.polyMod(a=base,b=f_mod,p=p)
        
        if current_exp & 1:
            result = current_base
        
        current_exp >>= 1

        while current_exp > 0:
            current_base_mult = self.polyMul(f1=current_base, f2=current_base, p=p)
            current_base = self.polyMod(a=current_base_mult, b=f_mod, p=p)

            if current_exp & 1:
                next_mult = self.polyMul(f1=result, f2=current_base, p=p)
                result = self.polyMod(a=next_mult, b=f_mod, p=p)

            current_exp >>= 1

        return result

    def polyGCD(self, f: list[int], f_derivative: list[int], p: int) -> list[int]:
        """
        Возвращает НОД многочленов (проверка неприводимости).
        Критерий: if GCD(f, f', mod=p) > 1 => многочлен неприводим.

        f: list[int] - кандидат на неприводимый многочлен;
        f_derivative: list[int] - производная от f
        p: int - модуль.
        """

        while f_derivative:
            f, f_derivative = f_derivative, self.polyMod(a=f, b=f_derivative, p=p)

        coeffs: list[int] = self.polyMonic(f, p)

        return coeffs