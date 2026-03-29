import unittest
from src.assembler.assembler import Assembler6800
from src.assembler.instruction_set import INSTRUCTION_SET

class TestAssembler6800(unittest.TestCase):
    def setUp(self):
        self.assembler = Assembler6800(INSTRUCTION_SET)

    def test_simple_lda(self):
        code = """
        LDAA #10h
        STAA $20
        """
        result, start_address = self.assembler.parse(code)
        # Kontrol: Makine kodu doğru mu?
        machine_codes = [mc for _, mc, _ in result if mc and mc != '??']
        self.assertIn('86 10', machine_codes)  # LDAA immediate
        self.assertIn('B7 20', machine_codes)  # STAA direct

    def test_label_and_branch(self):
        code = """
        START:  LDAA #01h
                 BEQ END
                 INCA
        END:     STAA $30
        """
        result, start_address = self.assembler.parse(code)
        # Kontrol: Label çözümlenmiş mi?
        labels = self.assembler.symbol_table.table
        self.assertIn('START', labels)
        self.assertIn('END', labels)

    def test_invalid_instruction(self):
        code = "FOO #10h"
        result, start_address = self.assembler.parse(code)
        # Hatalı satırda '??' makine kodu olmalı
        self.assertTrue(any(mc == '??' for _, mc, _ in result))

if __name__ == "__main__":
    unittest.main()
