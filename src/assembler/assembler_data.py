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


class LocationCounter:
    def __init__(self, start_address=0x0000):
        self.value = start_address

    def set(self, address):
        self.value = address

    def get(self):
        return self.value

    def increment(self, amount=1):
        self.value += amount


class ForwardReferenceTable:
    def __init__(self):
        self.references = []

    def add(self, label, address_offset):
        self.references.append((label, address_offset))

    def all(self):
        return self.references

    def clear(self):
        self.references.clear()
