# cpu_handlers.py
# MC6800 instruction handler fonksiyonları

class CPUHandlers:
    """
    MC6800 instruction handler fonksiyonları. Her handler, ilgili komutun CPU üzerindeki etkisini uygular.
    """
    def __init__(self, cpu):
        self.cpu = cpu

    def handle_LDAA(self, addressing):
        self.cpu._handle_load('A', addressing)
    def handle_LDAB(self, addressing):
        self.cpu._handle_load('B', addressing)
    def handle_STAA(self, addressing):
        self.cpu._handle_store('A', addressing)
    def handle_STAB(self, addressing):
        self.cpu._handle_store('B', addressing)
    def handle_ADDA(self, addressing):
        self.cpu._handle_add('A', addressing)
    def handle_ADDB(self, addressing):
        self.cpu._handle_add('B', addressing)
    def handle_SUBA(self, addressing):
        self.cpu._handle_sub('A', addressing)
    def handle_SUBB(self, addressing):
        self.cpu._handle_sub('B', addressing)

    def handle_JMP(self, addressing):
        if addressing == 'direct':
            addr = self.cpu.memory[self.cpu.PC + 1]
            self.cpu.PC = addr
        elif addressing == 'extended':
            addr = (self.cpu.memory[self.cpu.PC + 1] << 8) | self.cpu.memory[self.cpu.PC + 2]
            self.cpu.PC = addr
        elif addressing == 'indexed':
            offset = self.cpu.memory[self.cpu.PC + 1]
            addr = (self.cpu.X + offset) & 0xFFFF
            self.cpu.PC = addr

    def handle_JSR(self, addressing):
        # Henüz implemente edilmedi
        self.cpu._advance_pc(addressing)
    def handle_NOP(self, addressing):
        self.cpu._advance_pc('inherent')
    def handle_RTS(self, addressing):
        self.cpu.halted = True

    def handle_CLR(self, addressing):
        if addressing == 'inherent':
            self.cpu.A = 0
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            self.cpu.memory[addr] = 0
            self.cpu.set_nz_flags(0)
            self.cpu._advance_pc(addressing)

    def handle_INC(self, addressing):
        if addressing == 'inherent':
            self.cpu.A = (self.cpu.A + 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            self.cpu.memory[addr] = (self.cpu.memory[addr] + 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)

    def handle_DEC(self, addressing):
        if addressing == 'inherent':
            self.cpu.A = (self.cpu.A - 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            self.cpu.memory[addr] = (self.cpu.memory[addr] - 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)

    def handle_AND(self, addressing):
        value = self.cpu._get_value(addressing)
        self.cpu.A = self.cpu.A & value
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu._advance_pc(addressing)
    def handle_ORA(self, addressing):
        value = self.cpu._get_value(addressing)
        self.cpu.A = self.cpu.A | value
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu._advance_pc(addressing)
    def handle_EORA(self, addressing):
        value = self.cpu._get_value(addressing)
        self.cpu.A = self.cpu.A ^ value
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu._advance_pc(addressing)

    def handle_LSR(self, addressing):
        if addressing == 'inherent':
            self.cpu.C = self.cpu.A & 0x01
            self.cpu.A = (self.cpu.A >> 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            self.cpu.C = self.cpu.memory[addr] & 0x01
            self.cpu.memory[addr] = (self.cpu.memory[addr] >> 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)
    def handle_ASL(self, addressing):
        if addressing == 'inherent':
            self.cpu.C = (self.cpu.A >> 7) & 0x01
            self.cpu.A = (self.cpu.A << 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            self.cpu.C = (self.cpu.memory[addr] >> 7) & 0x01
            self.cpu.memory[addr] = (self.cpu.memory[addr] << 1) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)
    def handle_ROL(self, addressing):
        if addressing == 'inherent':
            old_c = self.cpu.C
            self.cpu.C = (self.cpu.A >> 7) & 0x01
            self.cpu.A = ((self.cpu.A << 1) | old_c) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            old_c = self.cpu.C
            self.cpu.C = (self.cpu.memory[addr] >> 7) & 0x01
            self.cpu.memory[addr] = ((self.cpu.memory[addr] << 1) | old_c) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)
    def handle_ROR(self, addressing):
        if addressing == 'inherent':
            old_c = self.cpu.C
            self.cpu.C = self.cpu.A & 0x01
            self.cpu.A = ((self.cpu.A >> 1) | (old_c << 7)) & 0xFF
            self.cpu.set_nz_flags(self.cpu.A)
            self.cpu._advance_pc('inherent')
        else:
            addr = self.cpu._get_addr(addressing)
            old_c = self.cpu.C
            self.cpu.C = self.cpu.memory[addr] & 0x01
            self.cpu.memory[addr] = ((self.cpu.memory[addr] >> 1) | (old_c << 7)) & 0xFF
            self.cpu.set_nz_flags(self.cpu.memory[addr])
            self.cpu._advance_pc(addressing)

    def handle_COMA(self, addressing):
        self.cpu.A = (~self.cpu.A) & 0xFF
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu._advance_pc('inherent')
    def handle_COM(self, addressing):
        addr = self.cpu._get_addr(addressing)
        self.cpu.memory[addr] = (~self.cpu.memory[addr]) & 0xFF
        self.cpu.set_nz_flags(self.cpu.memory[addr])
        self.cpu._advance_pc(addressing)

    def handle_CMPA(self, addressing):
        value = self.cpu._get_value(addressing)
        result = self.cpu.A - value
        self.cpu.N = 1 if (result & 0x80) else 0
        self.cpu.Z = 1 if (result & 0xFF) == 0 else 0
        self.cpu.C = 1 if self.cpu.A < value else 0
        self.cpu._advance_pc(addressing)
    def handle_CMPB(self, addressing):
        value = self.cpu._get_value(addressing)
        result = self.cpu.B - value
        self.cpu.N = 1 if (result & 0x80) else 0
        self.cpu.Z = 1 if (result & 0xFF) == 0 else 0
        self.cpu.C = 1 if self.cpu.B < value else 0
        self.cpu._advance_pc(addressing)

    def handle_BRA(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if offset & 0x80:
            offset = -((~offset + 1) & 0xFF)
        self.cpu.PC += 2 + offset
    def handle_BEQ(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.Z == 1:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BNE(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.Z == 0:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BCC(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.C == 0:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BCS(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.C == 1:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BMI(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.N == 1:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BPL(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.N == 0:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BVS(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.V == 1:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2
    def handle_BVC(self, addressing):
        offset = self.cpu.memory[self.cpu.PC + 1]
        if self.cpu.V == 0:
            if offset & 0x80:
                offset = -((~offset + 1) & 0xFF)
            self.cpu.PC += 2 + offset
        else:
            self.cpu.PC += 2

    def handle_TAX(self, addressing):
        self.cpu.X = self.cpu.A
        self.cpu.set_nz_flags(self.cpu.X)
        self.cpu.PC += 1
    def handle_TXA(self, addressing):
        self.cpu.A = self.cpu.X & 0xFF
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu.PC += 1
    def handle_TBA(self, addressing):
        self.cpu.A = self.cpu.B
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu.PC += 1
    def handle_SBA(self, addressing):
        self.cpu.A = (self.cpu.A - self.cpu.B) & 0xFF
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu.PC += 1
    def handle_TBX(self, addressing):
        self.cpu.X = self.cpu.B
        self.cpu.set_nz_flags(self.cpu.X)
        self.cpu.PC += 1
    def handle_TXB(self, addressing):
        self.cpu.B = self.cpu.X & 0xFF
        self.cpu.set_nz_flags(self.cpu.B)
        self.cpu.PC += 1

    def handle_LDX(self, addressing):
        self.cpu._handle_load('X', addressing)
    def handle_STX(self, addressing):
        self.cpu._handle_store('X', addressing)

    def handle_TSX(self, addressing):
        self.cpu.X = self.cpu.SP
        self.cpu.set_nz_flags(self.cpu.X)
        self.cpu.PC += 1
    def handle_TXS(self, addressing):
        self.cpu.SP = self.cpu.X
        self.cpu.PC += 1

    def handle_PSHA(self, addressing):
        self.cpu.memory[self.cpu.SP] = self.cpu.A
        self.cpu.SP = (self.cpu.SP - 1) & 0xFFFF
        self.cpu.PC += 1
    def handle_PULA(self, addressing):
        self.cpu.SP = (self.cpu.SP + 1) & 0xFFFF
        self.cpu.A = self.cpu.memory[self.cpu.SP]
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu.PC += 1
    def handle_PSHX(self, addressing):
        self.cpu.memory[self.cpu.SP] = self.cpu.X & 0xFF
        self.cpu.SP = (self.cpu.SP - 1) & 0xFFFF
        self.cpu.PC += 1
    def handle_PULX(self, addressing):
        self.cpu.SP = (self.cpu.SP + 1) & 0xFFFF
        self.cpu.X = self.cpu.memory[self.cpu.SP]
        self.cpu.set_nz_flags(self.cpu.X)
        self.cpu.PC += 1

    def handle_SBCA(self, addressing):
        value = self.cpu._get_value(addressing)
        result = self.cpu.A - value - self.cpu.C
        self.cpu.C = 1 if self.cpu.A < (value + self.cpu.C) else 0
        self.cpu.A = result & 0xFF
        self.cpu.set_nz_flags(self.cpu.A)
        self.cpu._advance_pc(addressing)
    def handle_SBCB(self, addressing):
        value = self.cpu._get_value(addressing)
        result = self.cpu.B - value - self.cpu.C
        self.cpu.C = 1 if self.cpu.B < (value + self.cpu.C) else 0
        self.cpu.B = result & 0xFF
        self.cpu.set_nz_flags(self.cpu.B)
        self.cpu._advance_pc(addressing)

    def handle_SWI(self, addressing):
        self.cpu.halted = True
        self.cpu._advance_pc('inherent')
