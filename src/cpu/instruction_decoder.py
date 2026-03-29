# instruction_decoder.py
# MC6800 opcode -> mnemonic ve addressing mode çözümleyici
from ..assembler.instruction_set import INSTRUCTION_SET

def decode_opcode(opcode):
    """
    Verilen opcode için (mnemonic, addressing) döndürür. Bulunamazsa (None, None).
    """
    for mnemonic, modes in INSTRUCTION_SET.items():
        for addressing, info in modes.items():
            if info.get('opcode') == opcode:
                return mnemonic, addressing
    return None, None
