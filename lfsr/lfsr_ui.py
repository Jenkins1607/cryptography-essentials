class lfsrUI:
    """Класс для форматированного вывода результатов."""

    @staticmethod
    def header(title: str):
        print(f"\n{'='*50}")
        print(f"{title:^50}")
        print(f"{'='*50}")

    @staticmethod
    def info(label: str, value):
        print(f"{label}: {value}")

    @staticmethod
    def list_items(title: str, items: list):
        print(f"\n{title}:")
        for i, item in enumerate(items):
            print(f"  {i+1}. {item}")

    @staticmethod
    def success(msg: str):
        print(f"\n {msg}")

    @staticmethod
    def error(msg: str):
        print(f"\n{msg}")