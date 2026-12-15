from ellyptic.gf2_8 import GF2_8

Point = tuple[int, int] | str  # Точка (x, y) или "O" (бесконечность)

class EllypticOperations():
    def __init__(self):
        pass

    def to_canonical_gf(
            self,
            a1: int, 
            a2: int, 
            a3: int, 
            a4: int, 
            a6: int, 
            p: int
            ) -> tuple[int, int]:
        # Обратные элементы по модулю p (замена делению на 2, 3, 4 и 27)
        inv2 = pow(2, -1, p)
        inv3 = pow(3, -1, p)
        inv4 = pow(4, -1, p)
        inv27 = pow(27, -1, p)

        # 1. Выделяем квадрат по y
        b2 = (a2 + (a1 ** 2) * inv4) % p
        b4 = (a4 + a1 * a3 * inv2) % p
        b6 = (a6 + (a3 ** 2) * inv4) % p

        # 2. Выделяем куб по x
        A = (b4 - (b2 ** 2) * inv3) % p
        B = (b6 - b2 * b4 * inv3 + 2 * (b2 ** 3) * inv27) % p

        return A, B

    def is_nonsingular(self, A: int, B: int, p: int) -> bool:
        """
        Проверяет, является ли кривая y^2 = x^3 + Ax + B гладкой (несингулярной) над GF(p).
        Условие: 4*A^3 + 27*B^2 != 0 (mod p).
        """
        discriminant = (4 * (A ** 3) + 27 * (B ** 2)) % p

        nonsingular = discriminant != 0

        return nonsingular

    def find_points_gf(self, A: int, B: int, p: int) -> tuple[int, list[tuple[int, int] | str]]:
        """
        Проверяет кривую на гладкость, находит все её точки над GF(p)
        и возвращает (количество_точек, список_точек).
        """
        if not self.is_nonsingular(A, B, p):
            raise ValueError("Кривая сингулярна (Δ ≡ 0 mod p), она не является эллиптической.")

        # Начинаем список с бесконечно удалённой точки O (нейтральный элемент группы)
        points: list[tuple[int, int] | str] = ["O"]

        # Предвычисляем таблицу квадратов: {y^2 mod p : [список всех y]}
        squares: dict[int, list[int]] = {}
        for y in range(p):
            sq = (y * y) % p
            squares.setdefault(sq, []).append(y)

        # Подставляем каждый x от 0 до p-1 в правую часть уравнения
        for x in range(p):
            rhs = (x ** 3 + A * x + B) % p
            # Если значение правой части есть среди квадратов, добавляем все подходящие пары (x, y)
            if rhs in squares:
                for y in squares[rhs]:
                    points.append((x, y))

        return len(points), points

    # ================= ЗАДАЧА 3 (Поле GF(p), p > 3) =================

    def add_points_gf(self, P: Point, Q: Point, A: int, p: int) -> Point:
        """Сложение двух точек P и Q на кривой y^2 = x^3 + Ax + B над GF(p)."""
        if P == "O":
            return Q
        if Q == "O":
            return P

        x1, y1 = P
        x2, y2 = Q

        # Если точки симметричны (P = -Q), их сумма равна бесконечно удалённой точке O
        if x1 == x2 and (y1 + y2) % p == 0:
            return "O"

        # Вычисляем угловой коэффициент касательной (если P == Q) или секущей (если P != Q)
        if P == Q:
            # производная уравнения кривой
            num = (3 * (x1 ** 2) + A) % p
            den = (2 * y1) % p
        else:
            num = (y2 - y1) % p
            den = (x2 - x1) % p

        lam = (num * pow(den, -1, p)) % p

        x3 = (lam ** 2 - x1 - x2) % p
        y3 = (lam * (x1 - x3) - y1) % p

        return (x3, y3)

    def point_order_gf(self, P: Point, A: int, p: int) -> int:
        """Находит порядок точки P (минимальное k >= 1, такое что k*P = O)."""
        if P == "O":
            return 1
        current = P
        order = 1
        while current != "O":
            current = self.add_points_gf(current, P, A, p)
            order += 1
        return order

    def find_max_order_element(self, A: int, B: int, p: int) -> tuple[Point, int]:
        """Находит точку наибольшего порядка на кривой y^2 = x^3 + Ax + B над GF(p)."""
        # Находим все точки кривой
        points: list[Point] = ["O"]
        for x in range(p):
            rhs = (x ** 3 + A * x + B) % p
            for y in range(p):
                if (y * y) % p == rhs:
                    points.append((x, y))

        best_point: Point = "O"
        max_order = 1

        for pt in points:
            order = self.point_order_gf(pt, A, p)
            if order > max_order:
                max_order = order
                best_point = pt

        return best_point, max_order

    # ================= ЗАДАЧА 4 GF(2^8) =================
    def is_nonsingular_char2(self, a: int, b: int) -> bool:
        """
        Проверка сингулярности для кривой y^2 + y = x^3 + ax + b над GF(2^8).
        Кривая несингулярна тогда и только тогда, когда коэффициент при y (здесь = 1) != 0.
        """
        # В уравнении y^2 + a3*y = ... коэффициент a3 = 1
        # Для char 2 условие несингулярности: a3 != 0
        return True  # a3 = 1 всегда != 0
    
    def find_points_gf2_8(self, a: int, b: int) -> tuple[int, list[tuple[int, int] | str]]:
        """
        Находит все точки на кривой y^2 + y = x^3 + ax + b над GF(2^8).
        Использует предвычисленную таблицу для решения y^2+y=c.
        """
        # Предвычисляем таблицу: {c : [y1, y2]} для всех c in GF(2^8)
        solve_table: dict[int, list[int]] = {}
        for y in range(256):
            c = GF2_8.add(GF2_8.mul(y, y), y)  # c = y^2 + y
            if c not in solve_table:
                solve_table[c] = []
            solve_table[c].append(y)
        
        points: list[tuple[int, int] | str] = ["O"]
        
        for x in range(256):
            # Правая часть: x^3 + a*x + b
            rhs = GF2_8.add(
                GF2_8.add(GF2_8.mul(x, GF2_8.mul(x, x)), GF2_8.mul(a, x)),
                b
            )
            
            # Ищем решения в таблице
            if rhs in solve_table:
                for y in solve_table[rhs]:
                    points.append((x, y))
        
        return len(points), points
    
if __name__ == '__main__':
    ops = EllypticOperations()
    p = 17
    # Проверка на Задаче 1 из файла (p = 17, y^2 + 5xy - 7y = x^3 + 5x^2 - 4x + 6):
    A, B = ops.to_canonical_gf(a1=5, a2=5, a3=-7, a4=-4, a6=6, p=p)
    print(f"Y^2 = X^3 + {A}X + {B}")  # Выведет: Y^2 = X^3 + 16X + 3 (совпадает с ответом в файле!)
    print("Несингулярная:", ops.is_nonsingular(A, B, p))  # True
    count, pts = ops.find_points_gf(A, B, p)
    print(f"Количество точек: {count}")  # 15
    print("Точки:", pts)
    # Проверка Задачи 3: кривая y^2 = x^3 + 16x + 3 над GF(17)
    pt, max_ord = ops.find_max_order_element(A=16, B=3, p=17)
    print(f"Задача 3 -> Элемент наибольшего порядка: {pt}, его порядок: {max_ord}")

    # === ЗАДАЧА 4 ===
    # a = t^3 + t^2 + 1 = 0b00001101 = 13
    # b = t^2 + t = 0b00000110 = 6
    a_gf2 = 0b1101   # t^3 + t^2 + 1
    b_gf2 = 0b0110   # t^2 + t
    
    print(f"\n{'='*50}")
    print("ЗАДАЧА 4: Кривая над GF(2^8)")
    print(f"{'='*50}")
    print(f"a = {a_gf2} (t^3+t^2+1)")
    print(f"b = {b_gf2} (t^2+t)")
    
    nonsing = ops.is_nonsingular_char2(a_gf2, b_gf2)
    print(f"Несингулярная: {nonsing}")
    
    count, pts = ops.find_points_gf2_8(a_gf2, b_gf2)
    print(f"Количество точек: {count}")