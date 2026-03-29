# symboltable.py
class SymbolTable:
    def __init__(self):
        self.symbols = {}

    def add(self, label, address):
        self.symbols[label] = address

    def get(self, label):
        return self.symbols.get(label)

    def contains(self, label):
        return label in self.symbols

    def all(self):
        return self.symbols.items()

    def save_to_txt(self, filename):
        """
        Sembol tablosunu verilen dosya adına (txt) kaydeder.
        Her satır: LABEL ADDRESS formatında olur.
        """
        with open(filename, 'w', encoding='utf-8') as f:
            for label, address in self.symbols.items():
                f.write(f"{label} {address:04X}\n")
