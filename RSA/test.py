"""Демонстрация работы RSA с безопасными простыми числами."""
import time 
from ellyptic.UI import UI
from RSA.rsa import RSA

# Параметры по умолчанию
DEFAULT_NAME = "Тарасов Максим Валерьевич"
DEFAULT_BITS = 4096
DEFAULT_E = 65537


def run_rsa(name: str = DEFAULT_NAME, bits: int = DEFAULT_BITS, e: int = DEFAULT_E) -> None:
    """
    Генерирует ключи RSA, шифрует ФИО и проверяет корректность расшифровки.
    
    name: исходный текст для шифрования;
    bits: размер модуля n в битах;
    e: открытая экспонента.
    """
    UI.header(f"RSA ({bits} бит)")
    UI.info("Открытая экспонента (e)", e)
    UI.info("Исходный текст", name)
    
    try:
        # Генерация и работа с ключами
        print("\nГенерация простых чисел...")
        rsa = RSA(bits=bits, e=e)
        
        UI.info("Модуль n (бит)", rsa.pub["n"].bit_length())
        
        # Шифрование / Расшифрование
        cipher = rsa.encrypt(name)
        restored = rsa.decrypt(cipher, len(name))
        
        UI.info("Шифртекст (блоков)", len(cipher))
        UI.info("Расшифровано", restored)
        
        # Проверка целостности
        assert restored == name.upper(), "Ошибка: расшифровка не совпала!"
        UI.success("Целостность данных подтверждена")
        
    except ValueError as ve:
        UI.error(f"Ошибка параметров: {ve}")
    except Exception as ex:
        UI.error(f"Критическая ошибка: {ex}")
        raise


if __name__ == "__main__":
    run_rsa()