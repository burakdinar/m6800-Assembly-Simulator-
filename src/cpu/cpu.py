from .instruction_decoder import decode_opcode
from .cpu_handlers import CPUHandlers
from src.assembler.instruction_set import INSTRUCTION_SET

class CPU6800:
    """
    MC6800 CPU emülatörü. Bellek, registerlar ve flagler ile temel CPU state'ini tutar.
    Komut yürütme işlemini step() ile yapar. Komut handler'ları ayrı bir sınıfta (CPUHandlers) bulunur.
    """
    def __init__(self):
        self.RAM_SIZE = 0xFFF1  # 0x0000 - 0xFFF0 dahil
        self.memory = [0x00] * self.RAM_SIZE
        self.A = 0x00
        self.B = 0x00
        self.X = 0x0000
        self.SP = 0x0000
        self.PC = 0x0000
        self.H = 0  # Half-carry
        self.I = 0  # Interrupt mask
        self.N = 0
        self.Z = 0
        self.V = 0
        self.C = 0
        self.halted = False
        self.handlers = CPUHandlers(self)

    def reset(self):
        """Tüm register ve bellekleri sıfırlar."""
        self.__init__()

    def load_program(self, program_bytes, start_address=0x0000):
        """Makine kodunu belleğe yükler ve PC'yi başa alır."""
        for i, byte in enumerate(program_bytes):
            if start_address + i < self.RAM_SIZE:
                self.memory[start_address + i] = byte
        self.PC = start_address

    def set_nz_flags(self, value):
        """Negatif ve sıfır flaglerini günceller."""
        self.N = 1 if (value & 0x80) else 0
        self.Z = 1 if (value == 0) else 0

    def step(self):
        """Bir adım çalıştır: PC'deki opcode'u oku ve uygula."""
        if self.halted:
            return
        opcode = self.memory[self.PC]
        mnemonic, addressing = decode_opcode(opcode)
        if mnemonic is None:
            self.PC += 1
            return
        handler = getattr(self.handlers, f"handle_{mnemonic}", None)
        if handler:
            handler(addressing)
        else:
            raise NotImplementedError(f"Handler bulunamadı: {mnemonic} ({hex(opcode)})")

    def _get_addr(self, addressing):
        """Adresleme moduna göre adres döndürür."""
        if addressing == 'direct':
            return self.memory[self.PC + 1]
        elif addressing == 'extended':
            return (self.memory[self.PC + 1] << 8) | self.memory[self.PC + 2]
        elif addressing == 'indexed':
            offset = self.memory[self.PC + 1]
            return (self.X + offset) & 0xFFFF
        return 0

    def _get_value(self, addressing):
        """Adresleme moduna göre değeri döndürür."""
        if addressing == 'immediate':
            return self.memory[self.PC + 1]
        elif addressing == 'direct':
            addr = self.memory[self.PC + 1]
            return self.memory[addr]
        elif addressing == 'extended':
            addr = (self.memory[self.PC + 1] << 8) | self.memory[self.PC + 2]
            return self.memory[addr]
        elif addressing == 'indexed':
            offset = self.memory[self.PC + 1]
            addr = (self.X + offset) & 0xFFFF
            return self.memory[addr]
        return 0

    def _advance_pc(self, addressing):
        """Adresleme moduna göre PC'yi uygun miktarda artırır."""
        self.PC += {'immediate': 2, 'direct': 2, 'indexed': 2, 'extended': 3, 'inherent': 1}[addressing]

    def _handle_load(self, reg, addressing):
        value = self._get_value(addressing)
        if reg == 'A':
            self.A = value
            self.set_nz_flags(self.A)
        elif reg == 'B':
            self.B = value
            self.set_nz_flags(self.B)
        elif reg == 'X':
            self.X = value
            self.set_nz_flags(self.X)
        self._advance_pc(addressing)

    def _handle_store(self, reg, addressing):
        value = getattr(self, reg)
        addr = self._get_addr(addressing)
        self.memory[addr] = value & 0xFF
        self._advance_pc(addressing)

    def _handle_add(self, reg, addressing):
        value = self._get_value(addressing)
        if reg == 'A':
            result = self.A + value
            self.H = 1 if ((self.A & 0x0F) + (value & 0x0F)) > 0x0F else 0
            self.C = 1 if result > 0xFF else 0
            self.A = result & 0xFF
            self.set_nz_flags(self.A)
        elif reg == 'B':
            result = self.B + value
            self.H = 1 if ((self.B & 0x0F) + (value & 0x0F)) > 0x0F else 0
            self.C = 1 if result > 0xFF else 0
            self.B = result & 0xFF
            self.set_nz_flags(self.B)
        self._advance_pc(addressing)

    def _handle_sub(self, reg, addressing):
        value = self._get_value(addressing)
        if reg == 'A':
            result = self.A - value
            self.C = 1 if self.A < value else 0
            self.A = result & 0xFF
            self.set_nz_flags(self.A)
        elif reg == 'B':
            result = self.B - value
            self.C = 1 if self.B < value else 0
            self.B = result & 0xFF
            self.set_nz_flags(self.B)
        self._advance_pc(addressing)

    def get_registers(self):
        """Registerların mevcut değerlerini bir sözlük olarak döndürür."""
        return {
            'A': self.A,
            'B': self.B,
            'X': self.X,
            'SP': self.SP,
            'PC': self.PC
        }

    def get_flags(self):
        """Flaglerin mevcut değerlerini bir sözlük olarak döndürür."""
        return {
            'H': self.H,
            'I': self.I,
            'N': self.N,
            'Z': self.Z,
            'V': self.V,
            'C': self.C,
        }

    def find_instruction_by_opcode(self, opcode):
        """Opcode'dan mnemonic ve addressing mode döndürür."""
        return decode_opcode(opcode)