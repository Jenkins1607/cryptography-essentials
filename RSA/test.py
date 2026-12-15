from ellyptic.UI import UI
from RSA.rsa import RSA

if __name__ == "__main__":
    name = "Тарасов Максим Валерьевич"
    bits = 2048
    e = 65537
    
    print(f"bits: {bits}")
    print(f"public exponent: {e}")

    print()

    print("Генерация ключей...")
    rsa = RSA(bits=bits, e=e)

    UI.info("Открытый ключ (e)", rsa.pub["e"])
    UI.info("Модуль n", rsa.pub["n"])

    cipher = rsa.encrypt(name)
    UI.info("Шифртекст (блоки)", cipher)

    restored = rsa.decrypt(cipher, len(name))
    UI.info("Расшифровано", restored)

    assert restored == name.upper(), "Ошибка: расшифровка не совпала!"