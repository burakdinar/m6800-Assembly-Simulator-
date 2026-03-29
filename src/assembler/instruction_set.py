# MC6800 Komut Seti - Daha okunabilir ve işlenebilir veri yapısı
# Her mnemonic için adresleme modları ve her mod için opcode/uzunluk sözlükleri
# Türkçe açıklamalar eklendi
INSTRUCTION_SET = {
    "LDAA": {  # Accumulator A'ya yükle
        "immediate": {"opcode": 0x86, "length": 2},  # #$XX
        "direct":    {"opcode": 0x96, "length": 2},  # $XX (00-FF arası adres)
        "indexed":   {"opcode": 0xA6, "length": 2},  # $XX,X
        "extended":  {"opcode": 0xB6, "length": 3},  # $XXXX
    },
    "LDAB": {  # Accumulator B'ye yükle
        "immediate": {"opcode": 0xC6, "length": 2},
        "direct":    {"opcode": 0xD6, "length": 2},
        "indexed":   {"opcode": 0xE6, "length": 2},
        "extended":  {"opcode": 0xF6, "length": 3},
    },
    "STAA": {  # Accumulator A'dan belleğe yaz
        "direct":    {"opcode": 0x97, "length": 2},
        "indexed":   {"opcode": 0xA7, "length": 2},
        "extended":  {"opcode": 0xB7, "length": 3},
    },
    "STAB": {
        "direct":    {"opcode": 0xD7, "length": 2},
        "indexed":   {"opcode": 0xE7, "length": 2},
        "extended":  {"opcode": 0xF7, "length": 3},
    },
    "ADDA": {  # Accumulator A'ya ekle
        "immediate": {"opcode": 0x8B, "length": 2},
        "direct":    {"opcode": 0x9B, "length": 2},
        "indexed":   {"opcode": 0xAB, "length": 2},
        "extended":  {"opcode": 0xBB, "length": 3},
    },
    "ADDB": {
        "immediate": {"opcode": 0xCB, "length": 2},
        "direct":    {"opcode": 0xDB, "length": 2},
        "indexed":   {"opcode": 0xEB, "length": 2},
        "extended":  {"opcode": 0xFB, "length": 3},
    },
    "SUBA": {  # Accumulator A'dan çıkar
        "immediate": {"opcode": 0x80, "length": 2},
        "direct":    {"opcode": 0x90, "length": 2},
        "indexed":   {"opcode": 0xA0, "length": 2},
        "extended":  {"opcode": 0xB0, "length": 3},
    },
    "SUBB": {
        "immediate": {"opcode": 0xC0, "length": 2},
        "direct":    {"opcode": 0xD0, "length": 2},
        "indexed":   {"opcode": 0xE0, "length": 2},
        "extended":  {"opcode": 0xF0, "length": 3},
    },
    "JMP": {  # Sıçrama
        "direct":    {"opcode": 0x0E, "length": 2},
        "indexed":   {"opcode": 0x6E, "length": 2},
        "extended":  {"opcode": 0x7E, "length": 3},
    },
    "JSR": {  # Subroutine çağır
        "direct":    {"opcode": 0x9D, "length": 2},
        "indexed":   {"opcode": 0xAD, "length": 2},
        "extended":  {"opcode": 0xBD, "length": 3},
    },
    "BRA": {  # Koşulsuz dallan
        "relative":  {"opcode": 0x20, "length": 2},
    },
    "BEQ": {  # Z=1 ise dallan
        "relative":  {"opcode": 0x27, "length": 2},
    },
    "BNE": {  # Z=0 ise dallan
        "relative":  {"opcode": 0x26, "length": 2},
    },
    "CLR": {  # Sıfırla
        "inherent":  {"opcode": 0x4F, "length": 1},
        "direct":    {"opcode": 0x0F, "length": 2},
        "indexed":   {"opcode": 0x6F, "length": 2},
        "extended":  {"opcode": 0x7F, "length": 3},
    },
    "NOP": {  # No operation
        "inherent":  {"opcode": 0x01, "length": 1},
    },
    "RTS": {  # Subroutine dönüş
        "inherent":  {"opcode": 0x39, "length": 1},
    },
    "COMA": {  # A'nın tüm bitlerini tersle
        "inherent":  {"opcode": 0x43, "length": 1},
    },
    "COM": {  # Bellekteki değeri tersle
        "direct":    {"opcode": 0x03, "length": 2},
        "indexed":   {"opcode": 0x63, "length": 2},
        "extended":  {"opcode": 0x73, "length": 3},
    },
    "INC": {  # Arttır
        "inherent":  {"opcode": 0x4C, "length": 1},
        "direct":    {"opcode": 0x0C, "length": 2},
        "indexed":   {"opcode": 0x6C, "length": 2},
        "extended":  {"opcode": 0x7C, "length": 3},
    },
    "DEC": {  # Azalt
        "inherent":  {"opcode": 0x4A, "length": 1},
        "direct":    {"opcode": 0x0A, "length": 2},
        "indexed":   {"opcode": 0x6A, "length": 2},
        "extended":  {"opcode": 0x7A, "length": 3},
    },
    "ANDA": {  # A ile AND
        "immediate": {"opcode": 0x84, "length": 2},
        "direct":    {"opcode": 0x94, "length": 2},
        "indexed":   {"opcode": 0xA4, "length": 2},
        "extended":  {"opcode": 0xB4, "length": 3},
    },
    "EORA": {  # A ile XOR
        "immediate": {"opcode": 0x88, "length": 2},
        "direct":    {"opcode": 0x98, "length": 2},
        "indexed":   {"opcode": 0xA8, "length": 2},
        "extended":  {"opcode": 0xB8, "length": 3},
    },
    "ORA": {  # A ile OR
        "immediate": {"opcode": 0x8A, "length": 2},
        "direct":    {"opcode": 0x9A, "length": 2},
        "indexed":   {"opcode": 0xAA, "length": 2},
        "extended":  {"opcode": 0xBA, "length": 3},
    },
    "LSR": {  # Sağ kaydır
        "inherent":  {"opcode": 0x44, "length": 1},
        "direct":    {"opcode": 0x04, "length": 2},
        "indexed":   {"opcode": 0x64, "length": 2},
        "extended":  {"opcode": 0x74, "length": 3},
    },
    "ASL": {  # Sol kaydır
        "inherent":  {"opcode": 0x48, "length": 1},
        "direct":    {"opcode": 0x08, "length": 2},
        "indexed":   {"opcode": 0x68, "length": 2},
        "extended":  {"opcode": 0x78, "length": 3},
    },
    "ROL": {  # Sola döndür
        "inherent":  {"opcode": 0x49, "length": 1},
        "direct":    {"opcode": 0x09, "length": 2},
        "indexed":   {"opcode": 0x69, "length": 2},
        "extended":  {"opcode": 0x79, "length": 3},
    },
    "ROR": {  # Sağa döndür
        "inherent":  {"opcode": 0x46, "length": 1},
        "direct":    {"opcode": 0x06, "length": 2},
        "indexed":   {"opcode": 0x66, "length": 2},
        "extended":  {"opcode": 0x76, "length": 3},
    },
    "TBA": {  # B'yi A'ya kopyala
        "inherent":  {"opcode": 0x17, "length": 1},
    },
    "SBA": {  # A = A - B
        "inherent":  {"opcode": 0x10, "length": 1},
    },
    "BCC": {  # Carry yoksa dallan
        "relative":  {"opcode": 0x24, "length": 2},
    },
    "BCS": {  # Carry varsa dallan
        "relative":  {"opcode": 0x25, "length": 2},
    },
    "BMI": {  # N=1 ise dallan
        "relative":  {"opcode": 0x2D, "length": 2},
    },
    "BPL": {  # N=0 ise dallan
        "relative":  {"opcode": 0x2C, "length": 2},
    },
    "BVS": {  # V=1 ise dallan
        "relative":  {"opcode": 0x29, "length": 2},
    },
    "BVC": {  # V=0 ise dallan
        "relative":  {"opcode": 0x28, "length": 2},
    },
    "CMPA": {  # A ile karşılaştır
        "immediate": {"opcode": 0x81, "length": 2},
        "direct":    {"opcode": 0x91, "length": 2},
        "indexed":   {"opcode": 0xA1, "length": 2},
        "extended":  {"opcode": 0xB1, "length": 3},
    },
    "CMPB": {  # B ile karşılaştır
        "immediate": {"opcode": 0xC1, "length": 2},
        "direct":    {"opcode": 0xD1, "length": 2},
        "indexed":   {"opcode": 0xE1, "length": 2},
        "extended":  {"opcode": 0xF1, "length": 3},
    },
    "LDX": {  # X register'ına yükle
        "immediate": {"opcode": 0xCE, "length": 2},
        "direct":    {"opcode": 0xDE, "length": 2},
        "indexed":   {"opcode": 0xEE, "length": 2},
        "extended":  {"opcode": 0xFE, "length": 3},
    },
    "STX": {  # X register'ından belleğe yaz
        "direct":    {"opcode": 0xDF, "length": 2},
        "indexed":   {"opcode": 0xEF, "length": 2},
        "extended":  {"opcode": 0xFF, "length": 3},
    },
    "TSX": {  # SP'yi X'e kopyala
        "inherent":  {"opcode": 0x30, "length": 1},
    },
    "TXS": {  # X'i SP'ye kopyala
        "inherent":  {"opcode": 0x35, "length": 1},
    },
    "PSHA": {  # A'yı stack'e at
        "inherent":  {"opcode": 0x36, "length": 1},
    },
    "PULA": {  # Stack'ten A'ya al
        "inherent":  {"opcode": 0x32, "length": 1},
    },
    "PSHX": {  # X'i stack'e at
        "inherent":  {"opcode": 0x34, "length": 1},
    },
    "PULX": {  # Stack'ten X'e al
        "inherent":  {"opcode": 0x33, "length": 1},
    },
    "SBCA": {  # A = A - M - C
        "immediate": {"opcode": 0x82, "length": 2},
        "direct":    {"opcode": 0x92, "length": 2},
        "indexed":   {"opcode": 0xA2, "length": 2},
        "extended":  {"opcode": 0xB2, "length": 3},
    },
    "SBCB": {  # B = B - M - C
        "immediate": {"opcode": 0xC2, "length": 2},
        "direct":    {"opcode": 0xD2, "length": 2},
        "indexed":   {"opcode": 0xE2, "length": 2},
        "extended":  {"opcode": 0xF2, "length": 3},
    },
    "TAX": {  # A'dan X'e aktar
        "inherent":  {"opcode": 0x1B, "length": 1},
    },
    "TXA": {  # X'ten A'ya aktar
        "inherent":  {"opcode": 0x3B, "length": 1},
    },
    "TBX": {  # B'den X'e aktar
        "inherent":  {"opcode": 0x1A, "length": 1},
    },
    "TXB": {  # X'ten B'ye aktar
        "inherent":  {"opcode": 0x3A, "length": 1},
    },
    "SWI": {  # Yazılım kesmesi
        "inherent":  {"opcode": 0x3F, "length": 1},
    },
    # Assembler direktifleri (gerçek komut değildir)
    "END": {},
    "ORG": {},
    "EQU": {},
    "INCA": {  # A'yı arttır
        "inherent":  {"opcode": 0x4C, "length": 1},
    },
    "INCB": {  # B'yi arttır
        "inherent":  {"opcode": 0x5C, "length": 1},
    },
}