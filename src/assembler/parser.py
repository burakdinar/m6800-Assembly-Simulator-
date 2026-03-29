# parser.py
from .lexer import lex_line

class ParsedLine:
    def __init__(self, label, mnemonic, operand, comment, line_num):
        self.label = label
        self.mnemonic = mnemonic
        self.operand = operand
        self.comment = comment
        self.line_num = line_num

def parse_assembly(assembly_code):
    parsed_lines = []
    for i, line in enumerate(assembly_code.splitlines()):
        tokens = lex_line(line, i+1)
        label = mnemonic = operand = comment = None
        for t in tokens:
            if t.type == 'LABEL':
                label = t.value
            elif t.type == 'MNEMONIC':
                mnemonic = t.value
            elif t.type == 'OPERAND':
                operand = t.value
            elif t.type == 'COMMENT':
                comment = t.value
        parsed_lines.append(ParsedLine(label, mnemonic, operand, comment, i+1))
    return parsed_lines
