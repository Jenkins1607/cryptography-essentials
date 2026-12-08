from polynomials.galua_operations import GaluaOperations

galuaOps = GaluaOperations()

class GaussGalua:
    def __init__(self):
        pass

    def gauss_galois(
        self,
        A: list[list[list[int]]], 
        b: list[list[int]], 
        f: list[int], 
        p: int
    ) -> list[list[int]]:
        """
        Метод Гаусса для поля разложения GF(p^k).
        
        A: матрица коэффициентов (список списков многочленов)
        b: вектор свободных членов (список многочленов)
        f: неприводимый многочлен (модуль поля)
        p: характеристика поля
        
        Возвращает вектор решений x.
        """
        k = len(f) - 1  # степень расширения
        n = len(A)
        
        # Создаём расширенную матрицу [A | b]
        M = [row[:] + [b[i]] for i, row in enumerate(A)]
        
        # Прямой ход
        for col in range(n):
            # Ищем ненулевой элемент в столбце
            pivot_row = -1
            for row in range(col, n):
                if galuaOps.polyTrim(M[row][col]) != []:
                    pivot_row = row
                    break
            
            if pivot_row == -1:
                raise ValueError("Матрица вырождена")
            
            # Меняем строки
            if pivot_row != col:
                M[col], M[pivot_row] = M[pivot_row], M[col]
            
            # Нормализация: делаем ведущий элемент = 1
            pivot = M[col][col]
            pivot_inv = galuaOps.polyFastPow(pivot, p**k - 2, f, p)
            
            for j in range(n + 1):
                M[col][j] = galuaOps.polyMod(galuaOps.polyMul(M[col][j], pivot_inv, p), f, p)
            
            # Обнуляем элементы ниже диагонали
            for row in range(col + 1, n):
                if galuaOps.polyTrim(M[row][col]) != []:
                    factor = M[row][col]
                    for j in range(n + 1):
                        prod = galuaOps.polyMul(factor, M[col][j], p)
                        # Правильное вычитание с проверкой обоих индексов
                        max_len = max(len(M[row][j]), len(prod))
                        result = []
                        for i in range(max_len):
                            val_a = M[row][j][i] if i < len(M[row][j]) else 0
                            val_b = prod[i] if i < len(prod) else 0
                            result.append((val_a - val_b) % p)
                        M[row][j] = galuaOps.polyTrim(result)
                        M[row][j] = galuaOps.polyMod(M[row][j], f, p)
        # Обратный ход
        for col in range(n - 1, -1, -1):
            for row in range(col - 1, -1, -1):
                if galuaOps.polyTrim(M[row][col]) != []:
                    factor = M[row][col]
                    prod = galuaOps.polyMul(factor, M[col][n], p)
                    max_len = max(len(M[row][n]), len(prod))
                    result = []
                    for i in range(max_len):
                        val_a = M[row][n][i] if i < len(M[row][n]) else 0
                        val_b = prod[i] if i < len(prod) else 0
                        result.append((val_a - val_b) % p)
                    M[row][n] = galuaOps.polyTrim(result)
                    M[row][n] = galuaOps.polyMod(M[row][n], f, p)
            
        # Извлекаем решения
        return [M[i][n] for i in range(n)]