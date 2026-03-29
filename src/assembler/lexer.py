# lexer.py
import re

class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

def lex_line(line, line_num):
    """
    Bir satırı etiket, mnemonic, operand ve yorum olarak ayrıştırır.
    """
    label = None
    mnemonic = None
    operand = None
    comment = None

    # Yorumları ayır
    if ';' in line:
        line, comment = line.split(';', 1)
        comment = comment.strip()
    line = line.strip()
    if not line:
        return []

    # Etiket var mı?
    label_match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):', line)
    if label_match:
        label = label_match.group(1)
        line = line[label_match.end():].strip()

    # Mnemonic ve operand
    if line:
        parts = line.split(None, 1)
        mnemonic = parts[0].upper()
        if len(parts) > 1:
            operand = parts[1].strip()

    tokens = []
    if label:
        tokens.append(Token('LABEL', label, line_num))
    if mnemonic:
        tokens.append(Token('MNEMONIC', mnemonic, line_num))
    if operand:
        tokens.append(Token('OPERAND', operand, line_num))
    if comment:
        tokens.append(Token('COMMENT', comment, line_num))
    return tokens
