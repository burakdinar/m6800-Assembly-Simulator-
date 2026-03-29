import re
from .lexer import lex_line
from .parser import parse_assembly
from .symboltable import SymbolTable

class Assembler6800:
    def __init__(self, instruction_set):
        self.instruction_set = instruction_set
        self.symbol_table = SymbolTable()
        self.machine_code = []
        self.line_map = []

    def parse(self, code):
        self.symbol_table = SymbolTable()
        self.machine_code = []
        self.line_map = []
        parsed_lines = parse_assembly(code)
        address = 0
        start_address = 0x0000
        found_org = False
        # Pass 1: Sembolleri çöz ve adresleri ata
        for pline in parsed_lines:
            if pline.label:
                self.symbol_table.add(pline.label, address)
            if pline.mnemonic == 'ORG' and pline.operand and not found_org:
                org_val = pline.operand.replace('$', '').strip()
                address = int(org_val, 16)
                start_address = address
                found_org = True
                continue
            if pline.mnemonic in self.instruction_set:
                addressing = self.detect_addressing(pline.operand, pline.mnemonic)
                if addressing in self.instruction_set[pline.mnemonic]:
                    address += self.instruction_set[pline.mnemonic][addressing]["length"]
                elif pline.mnemonic in ['END', 'EQU']:
                    continue
                else:
                    address += 1
        # Pass 2: Makine kodunu üret
        address = start_address
        for pline in parsed_lines:
            original = f"{pline.label+': ' if pline.label else ''}{pline.mnemonic or ''}{' ' + pline.operand if pline.operand else ''}{' ;'+pline.comment if pline.comment else ''}"
            if not pline.mnemonic:
                self.line_map.append((original, '', ''))
                continue
            if pline.mnemonic == 'ORG' and pline.operand:
                org_val = pline.operand.replace('$', '').strip()
                address = int(org_val, 16)
                self.line_map.append((original, '', pline.mnemonic))
                continue
            if pline.mnemonic in self.instruction_set:
                addressing = self.detect_addressing(pline.operand, pline.mnemonic)
                if addressing in self.instruction_set[pline.mnemonic]:
                    opcode = self.instruction_set[pline.mnemonic][addressing]["opcode"]
                    code_bytes = [f"{opcode:02X}"]
                    if pline.operand:
                        try:
                            operand_val = self.operand_to_bytes(pline.operand, addressing, address, self.symbol_table)
                            code_bytes.extend(operand_val)
                        except Exception:
                            self.line_map.append((original, '??', 'ERROR'))
                            address += self.instruction_set[pline.mnemonic][addressing]["length"]
                            continue
                    mc_str = ' '.join(code_bytes)
                    self.machine_code.append(mc_str)
                    self.line_map.append((original, mc_str, addressing))
                    address += self.instruction_set[pline.mnemonic][addressing]["length"]
                elif pline.mnemonic in ['END', 'EQU']:
                    self.line_map.append((original, '', pline.mnemonic))
                else:
                    self.line_map.append((original, '??', 'ERROR'))
            else:
                self.line_map.append((original, '??', 'ERROR'))
        # Sembol tablosunu otomatik kaydet
        self.symbol_table.save_to_txt('symboltable.txt')
        return self.line_map, start_address

    def detect_addressing(self, operand, mnemonic):
        if not operand:
            return 'inherent'
        operand = operand.strip()
        if operand.startswith('#'):
            return 'immediate'
        elif operand.endswith(',X'):
            return 'indexed'
        elif mnemonic in ['BRA', 'BEQ', 'BNE', 'BCC', 'BCS', 'BMI', 'BPL', 'BVS', 'BVC']:
            return 'relative'
        elif re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', operand):
            return 'direct'
        elif re.match(r'^\$[0-9A-Fa-f]{4}$', operand):
            return 'extended'
        elif re.match(r'^\$[0-9A-Fa-f]{2}$', operand):
            return 'direct'
        else:
            return 'direct'

    def operand_to_bytes(self, operand, addressing, current_address=None, symbol_table=None):
        operand = operand.strip()
        if addressing == 'immediate':
            val = operand[1:]
            return [f"{int(val[1:], 16):02X}"] if val.startswith('$') else [f"{int(val):02X}"]
        elif addressing == 'indexed':
            val = operand.replace(',X', '').replace(' ', '')
            return [f"{int(val[1:], 16):02X}"] if val.startswith('$') else [f"{int(val):02X}"]
        elif addressing == 'extended':
            val = operand.replace('$', '')
            if re.match(r'^[0-9A-Fa-f]{4}$', val):
                v = int(val, 16)
            elif symbol_table and symbol_table.contains(val):
                v = symbol_table.get(val)
            else:
                raise ValueError(f"Invalid extended operand: {operand}")
            return [f"{(v >> 8) & 0xFF:02X}", f"{v & 0xFF:02X}"]
        elif addressing == 'direct':
            val = operand.replace('$', '')
            if re.match(r'^[0-9A-Fa-f]{2}$', val):
                v = int(val, 16)
            elif symbol_table and symbol_table.contains(val):
                v = symbol_table.get(val) & 0xFF
            else:
                raise ValueError(f"Invalid direct operand: {operand}")
            return [f"{v:02X}"]
        elif addressing == 'relative':
            if symbol_table and current_address is not None:
                target_addr = symbol_table.get(operand)
                if target_addr is None:
                    raise ValueError(f"Label not found: {operand}")
                next_instr_addr = current_address + 2
                offset = target_addr - next_instr_addr
                if not -128 <= offset <= 127:
                    raise ValueError(f"Branch offset out of range: {offset}")
                return [f"{offset & 0xFF:02X}"]
            else:
                return ['00']
        else:
            return []
