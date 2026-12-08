"""Явная формула для членов последовательности регистра сдвига"""

from polynomials.galua_operations import GaluaOperations
from lfsr.lfsr_gauss_galois import GaussGalua

galuaOps = GaluaOperations()
gaussGalua = GaussGalua()

class Formula:
    def __init__(self):
        pass

    def find_roots_frobenius(self, f: list[int], p: int) -> list[list[int]]:
        """
        Находит корни характеристического многочлена в поле разложения GF(p^k)
        
        Возвращает список корней: [α, α^p, α^(p^2), ..., α^(p^(k-1))]
        """
        k = len(f) - 1
        
        # α — это многочлен x (корень f(x))
        alpha = [0, 1]
        
        roots = []
        current = alpha
        for _ in range(k):
            roots.append(current)
            # current = current^p mod f
            current = galuaOps.polyFastPow(base=current, exp=p, f_mod=f, p=p)
        
        return roots


    def build_vandermonde_matrix(self, roots: list[list[int]], f: list[int], p: int) -> list[list[list[int]]]:
        """
        Строит матрицу Вандермонда из корней.
        V[i][j] = roots[j]^i mod f
        """
        k = len(roots)
        matrix = []
        
        for i in range(k):
            row = []
            for j in range(k):
                if i == 0:
                    row.append([1])  # 1
                else:
                    row.append(galuaOps.polyFastPow(roots[j], i, f, p))
            matrix.append(row)
        
        return matrix


    def solve_vandermonde_system(
        self,
        roots: list[list[int]], 
        s_init: list[int], 
        p: int, 
        f: list[int]
    ) -> list[list[int]]:
        """Решает систему Вандермонда V * β = s_init."""
        k = len(roots)
        
        # Строим матрицу Вандермонда
        V = self.build_vandermonde_matrix(roots=roots,f=f,p=p)
        # Вектор b (s_init как константные многочлены)
        b = [[s_init[i]] for i in range(k)]
        
        # Решаем через Гаусс над полем разложения
        solve = gaussGalua.gauss_galois(V, b, f, p)
        return solve


    def get_explicit_formula(
        self,
        f: list[int], 
        s_init: list[int], 
        p: int
    ) -> tuple[list[list[int]], list[list[int]]]:
        """
        Находит явную формулу для членов последовательности.
        
        Возвращает (roots, betas), где:
        - roots: корни характеристического многочлена
        - betas: коэффициенты β_i
        
        Явная формула: S_n = β_1*α_1^n + β_2*α_2^n + ... + β_k*α_k^n
        """
        roots = self.find_roots_frobenius(f, p)
        betas = self.solve_vandermonde_system(roots, s_init, p, f)
        
        return roots, betas


    def compute_S_n_explicit(
        self,
        roots: list[list[int]], 
        betas: list[list[int]], 
        n: int,
        f: list[int],
        p: int
    ) -> int:
        """
        Вычисляет S_n по явной формуле.
        Возвращает целое число (элемент GF(p)).
        """
        result = [0]
        
        for i in range(len(roots)):
            # β_i * α_i^n
            alpha_n = galuaOps.polyFastPow(roots[i], n, f, p)
            term = galuaOps.polyMod(galuaOps.polyMul(betas[i], alpha_n, p), f, p)
            
            # сложение многочленов
            max_len = max(len(result), len(term))
            new_result = []
            for j in range(max_len):
                val_a = result[j] if j < len(result) else 0
                val_b = term[j] if j < len(term) else 0
                new_result.append((val_a + val_b) % p)
            
            result = galuaOps.polyTrim(new_result)
        
        # Возвращаем свободный член (коэффициент при x^0)
        return result[0] if result else 0
