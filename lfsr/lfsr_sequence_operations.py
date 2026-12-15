"""Прямое вычисление последовательности"""
from lfsr.matrix_operations import MatrixOperations
from polynomials.divisors import getPrimeDivisors

matrix = MatrixOperations()

class SequenceOperations():
    def __init__(self):
        pass

    def find_S_n(self, a: list[int], s_init: list[int], p: int, n: int) -> int:
        """
        Находит n-й элемент последовательности регистра сдвига.
        
        a: list[int] - коэффициенты обратной связи [a_0, a_1, ..., a_{k-1}]
        s_init: list[int] - вектор инициализации [S_0, S_1, ..., S_{k-1}]
        p: int - модуль поля
        n: int - номер элемента (начиная с 0)
        
        Формула: S_{n+k} = a_{k-1}*S_{n+k-1} + ... + a_0*S_n (mod p)
        """
        k = len(a)
        
        # Если n меньше длины вектора инициализации, возвращаем готовое значение
        if n < k:
            return s_init[n] % p
        
        # Создаем массив последовательности
        sequence = s_init[:]
        
        # Вычисляем элементы до n-го
        for i in range(k, n + 1):
            next_val = 0
            for j in range(k):
                next_val += a[j] * sequence[i - k + j]
            sequence.append(next_val % p)
        
        return sequence[n]

    def get_sequence_period(
        self,
        f: list[int], 
        p: int,
        verbose: bool=True
        ) -> int:
        """Возвращает период последовательности"""
        k = len(f) - 1
        # cчитаем максимально возможный период (главный)
        MAIN_PERIOD = int(pow(p, k) - 1)
        # Строим companion-матрицу
        A = matrix.build_companion_matrix(f, p)
        divisors: list[int] = getPrimeDivisors(MAIN_PERIOD)

        period = MAIN_PERIOD
        for q in divisors:
            while period % q == 0:
                candidate = period // q
                A_cand = matrix.mat_pow(A=A, exp=candidate, p=p)
                if matrix.is_identity(A_cand):
                    period = candidate
                else:
                    break
        if verbose:
            print(f"Главный период: {MAIN_PERIOD}")
            print(f"Минимальная степень (период): {period}")

        return period

    def get_feedback_coeffs(
            self,
            f: list[int],
            p
            ) -> list[int]:
        """
        Возвращает коэффициенты обратной связи 
        для многочлена f
        """
        k = len(f) - 1
        coeffs = [(-f[i]) % p for i in range(k)]

        return coeffs

    def build_characteristic_polynomial(self, a: list[int], p: int) -> list[int]:
            """
            Строит характеристический многочлен из коэффициентов обратной связи.
            
            Формула: f(x) = x^k - a_{k-1}*x^{k-1} - ... - a_1*x - a_0
            
            a: list[int] - коэффициенты обратной связи [a_0, a_1, ..., a_{k-1}]
            p: int - модуль поля
            
            Возвращает массив коэффициентов по возрастанию степеней.
            """
            k = len(a)
            
            # Коэффициенты при x^0, x^1, ..., x^{k-1} (с минусом, по модулю p)
            coeffs = [(-a[i]) % p for i in range(k)]
            
            # # Старший коэффициент при x^k = 1
            # coeffs.append(1)
            
            return coeffs
