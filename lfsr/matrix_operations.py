import numpy as np

class MatrixOperations:
    def __init__(self):
        pass

    def build_companion_matrix(self, f: list[int], p: int, verbose: bool=True) -> np.ndarray:
        k: int = len(f) - 1
        A: list[list[int]] = [[0]*k for _ in range(k)]

        for i in range(k - 1):
            A[i+1][i] = 1

        for j in range(k):
            A[j][k - 1] = (-f[j]) % p

        if verbose:
            print("\nCompanion-matrix:")
            for row in A:
                print(row)
            print()

        return np.array(A, dtype=np.int64)
    
    def mult_matrix(self, A: np.ndarray, B: np.ndarray, p: int, verbose: bool=True) -> np.ndarray:
        mult = (A @ B) % p
        
        if verbose:
            print("\nРезультат умножения матриц:")
            print(mult)
            print()

        return mult

    def mat_pow(self, A: np.ndarray, exp: int, p: int) -> np.ndarray:
        k = len(A)
        result = np.eye(k, dtype=np.int64)
        base = A.copy()

        while exp > 0:
            if exp % 2 == 1:
                result = self.mult_matrix(result, base, p, verbose=False)
            base = self.mult_matrix(base, base, p, verbose=False)
            exp //= 2

        return result

    def is_identity(self, M: list[list[int]]) -> bool:
        """Проверяет, является ли матрица единичной."""
        k = len(M)
        for i in range(k):
            for j in range(k):
                if i == j and M[i][j] != 1: return False
                if i != j and M[i][j] != 0: return False
        return True
