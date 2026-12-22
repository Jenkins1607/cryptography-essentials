"""RSA: шифрование и расшифрование ФИО с использованием безопасных простых чисел."""

import math
from primitive_elements import generateSafePrimeTwist


class RSA:
    """Класс для работы с RSA на базе безопасных простых чисел."""

    ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    BASE = len(ALPHABET) + 1  # 34 (включая пробел)
    SPACE_CODE = BASE - 1     # 33

    def __init__(self, bits: int = 512, e: int = 65537):
        """Генерация ключей при создании экземпляра."""
        self.e = e
        self.pub: dict | None = None
        self.priv: dict | None = None
        self.block_size = 0
        self.gen_keys(bits)

    def _char_to_code(self, ch: str) -> int:
        if ch == " ":
            return self.SPACE_CODE
        idx = self.ALPHABET.find(ch.upper())
        if idx == -1:
            raise ValueError(f"Недопустимый символ: '{ch}'")
        return idx

    def _code_to_char(self, code: int) -> str:
        if code == self.SPACE_CODE:
            return " "
        return self.ALPHABET[code]

    def _text_to_number(self, text: str) -> int:
        num = 0
        for ch in text:
            num = num * self.BASE + self._char_to_code(ch)
        return num

    def _number_to_text(self, num: int, length: int) -> str:
        chars = []
        for _ in range(length):
            chars.append(self._code_to_char(num % self.BASE))
            num //= self.BASE
        return "".join(reversed(chars))

    def _max_block_size(self, n: int) -> int:
        k = 0
        while self.BASE ** (k + 1) <= n:
            k += 1
        return k

    def gen_keys(self, bits: int):
        """Генерация пары ключей через безопасные простые числа."""
        p = generateSafePrimeTwist(bits, verbose=True)
        q = generateSafePrimeTwist(bits, verbose=True)

        n = p * q
        phi = (p - 1) * (q - 1)

        print(f"p = {p}")
        print(f"q = {q}")

        if math.gcd(self.e, phi) != 1:
            raise ValueError(f"e={self.e} не взаимно просто с φ(n)")

        d = pow(self.e, -1, phi)
        self.pub = {"e": self.e, "n": n}
        self.priv = {"d": d, "p": p, "q": q, "n": n}
        self.block_size = self._max_block_size(n)

    def encrypt(self, text: str) -> list[int]:
        """Блочное шифрование текста."""
        if not self.pub:
            raise RuntimeError("Ключи не сгенерированы")

        blocks = []
        for i in range(0, len(text), self.block_size):
            chunk = text[i : i + self.block_size]
            m = self._text_to_number(chunk)
            blocks.append(pow(m, self.pub["e"], self.pub["n"]))
        return blocks

    def decrypt(self, blocks: list[int], total_len: int) -> str:
        """Расшифрование блоков в исходный текст."""
        if not self.priv:
            raise RuntimeError("Ключи не сгенерированы")

        result = []
        for i, c in enumerate(blocks):
            m = pow(c, self.priv["d"], self.priv["n"])
            length = min(self.block_size, total_len - i * self.block_size)
            result.append(self._number_to_text(m, length))
        return "".join(result)
