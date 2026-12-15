class GF2_8:
    """Арифметика в поле GF(2^8) с неприводимым многочленом x^8 + x^4 + x^3 + x + 1 (0x11B)."""
    
    MOD = 0x11B  # Неприводимый многочлен
    
    @staticmethod
    def add(a: int, b: int) -> int:
        """Сложение в GF(2^8) — это XOR."""
        return a ^ b
    
    @staticmethod
    def mul(a: int, b: int) -> int:
        """Умножение в GF(2^8) — умножение многочленов по модулю MOD."""
        result = 0
        while b > 0:
            if b & 1:
                result ^= a
            a <<= 1
            if a & 0x100:  # Если степень >= 8, редуцируем
                a ^= GF2_8.MOD
            b >>= 1
        return result
    
    @staticmethod
    def pow(base: int, exp: int) -> int:
        """Быстрое возведение в степень в GF(2^8)."""
        result = 1
        base = base % 256
        while exp > 0:
            if exp & 1:
                result = GF2_8.mul(result, base)
            base = GF2_8.mul(base, base)
            exp >>= 1
        return result
    
    @staticmethod
    def sqrt(a: int) -> int | None:
        """Квадратный корень в GF(2^8): a^(2^7) = a^128."""
        # В GF(2^n) квадратный корень всегда существует и равен a^(2^(n-1))
        root = GF2_8.pow(a, 128)
        # Проверяем: root^2 должно равняться a
        if GF2_8.mul(root, root) == a:
            return root
        return None