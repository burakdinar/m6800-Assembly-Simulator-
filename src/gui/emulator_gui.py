def run_emulator_gui():
    from src.assembler.instruction_set import INSTRUCTION_SET
    from src.assembler.assembler import Assembler6800
    from src.cpu.cpu import CPU6800
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    import threading
    import time

    # --- Global CPU nesnesi ---
    global cpu
    cpu = CPU6800()
    program_loaded = {'bytes': [], 'start_address': 0x0000}
    running = {'flag': False}
    pc_to_row = {}  # PC adresi -> result_table row id
    row_to_pc = {}  # row id -> PC adresi
    last_highlighted = {'row': None}

    def clear_asm():
        asm_text.delete("1.0", tk.END)
        for row in result_table.get_children():
            result_table.delete(row)
        cpu.reset()
        update_registers()
        update_flags()
        update_memory()
        clear_highlight()
        pc_to_row.clear()
        row_to_pc.clear()

    def load_asm():
        file_path = filedialog.askopenfilename(filetypes=[("Assembly Files", "*.asm *.txt"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            asm_text.delete("1.0", tk.END)
            asm_text.insert("1.0", content)
            messagebox.showinfo("Yükle", "Dosya yüklendi.")

    def save_asm():
        file_path = filedialog.asksaveasfilename(defaultextension=".asm", filetypes=[("Assembly Files", "*.asm *.txt"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(asm_text.get("1.0", tk.END))
            messagebox.showinfo("Kaydet", "Dosya kaydedildi.")

    def assemble_code():
        code = asm_text.get("1.0", tk.END)
        assembler = Assembler6800(INSTRUCTION_SET)
        result, start_address = assembler.parse(code)
        for row in result_table.get_children():
            result_table.delete(row)
        pc_to_row.clear()
        row_to_pc.clear()
        pc = start_address
        for idx, (src, mc, mode) in enumerate(result, 1):
            row_id = result_table.insert("", "end", values=(idx, src.strip(), mc, mode))
            if mc and mc != '??':
                pc_to_row[pc] = row_id
                row_to_pc[row_id] = pc
                mc_bytes = mc.split()
                pc += len(mc_bytes)
        program_bytes = []
        for _, mc, _ in result:
            if mc and mc != '??':
                for byte in mc.split():
                    try:
                        program_bytes.append(int(byte, 16))
                    except:
                        pass
        program_loaded['bytes'] = program_bytes
        program_loaded['start_address'] = start_address
        cpu.reset()
        cpu.load_program(program_bytes, start_address)
        update_registers()
        update_flags()
        update_memory()
        clear_highlight()
        highlight_current_pc()

    def update_registers():
        regs = cpu.get_registers()
        reg_labels['PC'].config(text=f"PC: {regs['PC']:04X}")
        reg_labels['SP'].config(text=f"SP: {regs['SP']:04X}")
        reg_labels['X'].config(text=f"X:  {regs['X']:04X}")
        reg_labels['A'].config(text=f"A:  {regs['A']:02X}")
        reg_labels['B'].config(text=f"B:  {regs['B']:02X}")

    def update_flags():
        flags = cpu.get_flags()
        for k, lbl in flag_labels.items():
            lbl.config(text=f"{k}: {flags[k]}")

    def update_memory():
        mem_text.config(state='normal')
        mem_text.delete("1.0", tk.END)
        pc = cpu.get_registers()['PC']
        mem_text.tag_configure('pc_highlight', background='#ff6666', foreground='white', font=('Consolas', 10, 'bold'))
        for i in range(0, 0xFFF1, 0x10):
            line_addr = f"{i:04X}: "
            line_bytes = []
            highlight_pos = None
            for j in range(16):
                addr = i + j
                if addr >= 0xFFF1:
                    break
                byte_val = f"{cpu.memory[addr]:02X}"
                if addr == pc:
                    line_bytes.append(f">{byte_val}")
                    highlight_pos = j
                else:
                    line_bytes.append(f" {byte_val}")
            line = line_addr + "".join(line_bytes) + "\n"
            start_idx = mem_text.index(tk.END)
            mem_text.insert("end", line)
            if highlight_pos is not None:
                pos = len(line_addr) + highlight_pos * 3
                line_start = f"{int(start_idx.split('.')[0])}.{pos}"
                line_start = f"{int(start_idx.split('.')[0])}.{pos}"
                line_end = f"{int(start_idx.split('.')[0])}.{pos+3}"
                mem_text.tag_add('pc_highlight', line_start, line_end)
        mem_text.config(state='disabled')

    def clear_highlight():
        if last_highlighted['row']:
            try:
                result_table.item(last_highlighted['row'], tags=())
                result_table.tag_configure('highlight', background='')
            except tk.TclError:
                pass  # Satır yoksa hata verme
            last_highlighted['row'] = None

    def highlight_current_pc():
        clear_highlight()
        pc = cpu.get_registers()['PC']
        row_id = pc_to_row.get(pc)
        if row_id:
            result_table.item(row_id, tags=('highlight',))
            result_table.tag_configure('highlight', background='#ffe066')
            last_highlighted['row'] = row_id
            result_table.see(row_id)

    def step():
        cpu.step()
        update_registers()
        update_flags()
        update_memory()
        highlight_current_pc()

    def run():
        def runner():
            running['flag'] = True
            while not cpu.halted and running['flag']:
                cpu.step()
                update_registers()
                update_flags()
                update_memory()
                highlight_current_pc()
                root.update()
                time.sleep(0.2)
        threading.Thread(target=runner, daemon=True).start()

    def stop():
        running['flag'] = False
        cpu.halted = True

    root = tk.Tk()
    root.title("SDK6800/6811 Emulator v1.14")

    # Sol üst: Assembly Program ve dropdown
    frame_left = tk.Frame(root)
    frame_left.grid(row=0, column=0, rowspan=2, sticky="nsw", padx=5, pady=5)

    tk.Label(frame_left, text="Assembly Program").pack(anchor="w")
    combo = ttk.Combobox(frame_left, values=["M6811"])
    combo.current(0)
    combo.pack(anchor="w", pady=(0, 5))

    # Assembly kodu alanı
    asm_frame = tk.Frame(frame_left, bd=1, relief="sunken")
    asm_frame.pack(fill="both", expand=True)
    asm_list = tk.Listbox(asm_frame, width=10, height=25)
    asm_list.pack(side="left", fill="y")
    asm_list.insert(0, "0001")
    global asm_text
    asm_text = tk.Text(asm_frame, width=30, height=25)
    asm_text.pack(side="left", fill="both", expand=True)

    # Satır numaralarını güncelleyen fonksiyon
    def update_line_numbers(event=None):
        asm_list.delete(0, tk.END)
        line_count = int(asm_text.index('end-1c').split('.')[0])
        for i in range(1, line_count + 1):
            asm_list.insert(tk.END, f"{i:04d}")
    asm_text.bind('<KeyRelease>', update_line_numbers)

    # Orta üst: Memory, Display, Reference sekmeleri
    frame_mid = tk.Frame(root)
    frame_mid.grid(row=0, column=1, sticky="new", padx=5, pady=5)

    notebook = ttk.Notebook(frame_mid)
    tab_memory = tk.Frame(notebook)
    tab_reference = tk.Frame(notebook)
    notebook.add(tab_memory, text="Memory")
    notebook.add(tab_reference, text="Reference")
    notebook.pack(fill="both", expand=True)

    # Memory tablosu
    mem_scrollbar = tk.Scrollbar(tab_memory, orient="vertical")
    mem_text = tk.Text(tab_memory, width=60, height=25, bg="#222244", fg="#ffffff", yscrollcommand=mem_scrollbar.set)
    mem_scrollbar.config(command=mem_text.yview)
    mem_text.pack(side="left", fill="both", expand=True)
    mem_scrollbar.pack(side="right", fill="y")
    mem_text.config(state='disabled')
    for i in range(0, 0x140, 0x10):
        pass  # Başlangıçta memory gösterimi update_memory ile yapılacak

    # Sağ üst: Debug paneli
    frame_right = tk.Frame(root, bd=1, relief="sunken")
    frame_right.grid(row=0, column=2, sticky="nse", padx=5, pady=5)

    # Registerler
    reg_frame = tk.LabelFrame(frame_right, text="Registerlar", padx=5, pady=5)
    reg_frame.grid(row=0, column=0, sticky="ew")
    reg_labels = {}
    reg_labels['PC'] = tk.Label(reg_frame, text="PC: 0000", font=("Consolas", 10, "bold"))
    reg_labels['PC'].pack(anchor="w")
    reg_labels['SP'] = tk.Label(reg_frame, text="SP: 0000", font=("Consolas", 10, "bold"))
    reg_labels['SP'].pack(anchor="w")
    reg_labels['X'] = tk.Label(reg_frame, text="X:  0000", font=("Consolas", 10, "bold"))
    reg_labels['X'].pack(anchor="w")
    reg_labels['A'] = tk.Label(reg_frame, text="A:  00", font=("Consolas", 10, "bold"))
    reg_labels['A'].pack(anchor="w")
    reg_labels['B'] = tk.Label(reg_frame, text="B:  00", font=("Consolas", 10, "bold"))
    reg_labels['B'].pack(anchor="w")

    # Status Flags
    flags_frame = tk.LabelFrame(frame_right, text="Status Flags", padx=5, pady=5)
    flags_frame.grid(row=1, column=0, sticky="ew")
    flag_labels = {}
    for flag in ['H', 'I', 'N', 'Z', 'V', 'C']:
        flag_labels[flag] = tk.Label(flags_frame, text=f"{flag}: 0", font=("Consolas", 10, "bold"))
        flag_labels[flag].pack(side="left", padx=4)

    # Base Converter
    base_frame = tk.LabelFrame(frame_right, text="Base Converter", padx=5, pady=5)
    base_frame.grid(row=2, column=0, sticky="ew")

    # Giriş kutusu ve gösterim alanları
    base_input_var = tk.StringVar()
    base_input = tk.Entry(base_frame, textvariable=base_input_var, font=("Consolas", 12), width=18, justify="right")
    base_input.grid(row=0, column=0, columnspan=4, pady=(0, 5), sticky="ew")

    result_hex = tk.Label(base_frame, text="Hex: ", anchor="w", font=("Consolas", 10))
    result_hex.grid(row=1, column=0, columnspan=4, sticky="ew")
    result_dec = tk.Label(base_frame, text="Dec: ", anchor="w", font=("Consolas", 10))
    result_dec.grid(row=2, column=0, columnspan=4, sticky="ew")
    result_bin = tk.Label(base_frame, text="Bin: ", anchor="w", font=("Consolas", 10))
    result_bin.grid(row=3, column=0, columnspan=4, sticky="ew")

    # Taban seçimi
    base_mode = tk.StringVar(value="HEX")
    def set_base_mode(mode):
        base_mode.set(mode)
        base_input_var.set("")
        update_base_buttons()
        update_base_results()
    
    # Tuş takımı
    base_buttons = {}
    def base_button_press(val):
        base_input_var.set(base_input_var.get() + val)
        update_base_results()
    def base_clear():
        base_input_var.set("")
        update_base_results()
    def update_base_buttons():
        mode = base_mode.get()
        for val, btn in base_buttons.items():
            if mode == "HEX":
                btn.config(state="normal")
            elif mode == "DEC":
                if val in "0123456789":
                    btn.config(state="normal")
                else:
                    btn.config(state="disabled")
            elif mode == "BIN":
                if val in "01":
                    btn.config(state="normal")
                else:
                    btn.config(state="disabled")
    def update_base_results(*args):
        s = base_input_var.get()
        mode = base_mode.get()
        try:
            if mode == "HEX":
                value = int(s, 16) if s else 0
            elif mode == "DEC":
                value = int(s, 10) if s else 0
            elif mode == "BIN":
                value = int(s, 2) if s else 0
            else:
                value = 0
            result_hex.config(text=f"Hex: {value:X}")
            result_dec.config(text=f"Dec: {value}")
            result_bin.config(text=f"Bin: {bin(value)[2:]}")
        except Exception:
            result_hex.config(text="Hex: -")
            result_dec.config(text="Dec: -")
            result_bin.config(text="Bin: -")
    base_input_var.trace_add('write', update_base_results)

    # Tuşlar
    button_values = [
        ["7", "8", "9", "F"],
        ["4", "5", "6", "E"],
        ["1", "2", "3", "D"],
        ["0", "A", "B", "C"]
    ]
    for r, row in enumerate(button_values):
        for c, val in enumerate(row):
            btn = tk.Button(base_frame, text=val, width=2, command=lambda v=val: base_button_press(v))
            btn.grid(row=4 + r, column=c)
            base_buttons[val] = btn
    # Clear butonu
    tk.Button(base_frame, text="Clear", width=6, command=base_clear).grid(row=8, column=0, columnspan=2, pady=(4,0))
    # Taban seçim butonları
    tk.Button(base_frame, text="Hex", width=4, command=lambda: set_base_mode("HEX")).grid(row=8, column=2)
    tk.Button(base_frame, text="Dec", width=4, command=lambda: set_base_mode("DEC")).grid(row=8, column=3)
    tk.Button(base_frame, text="Bin", width=4, command=lambda: set_base_mode("BIN")).grid(row=9, column=2, columnspan=2)

    update_base_buttons()
    update_base_results()

    # Sonuç tablosu (Assembly -> Makine Kodu)
    result_frame = tk.LabelFrame(root, text="Assembly -> Makine Kodu", padx=5, pady=5)
    result_frame.grid(row=1, column=1, columnspan=2, sticky="ew", padx=5, pady=5)
    result_table = ttk.Treeview(result_frame, columns=("#", "Assembly", "Makine Kodu", "Adresleme"), show="headings", height=10)
    result_table.heading("#", text="#")
    result_table.heading("Assembly", text="Assembly Satırı")
    result_table.heading("Makine Kodu", text="Makine Kodu")
    result_table.heading("Adresleme", text="Adresleme")
    result_table.column("#", width=30)
    result_table.column("Assembly", width=200)
    result_table.column("Makine Kodu", width=120)
    result_table.column("Adresleme", width=100)
    result_table.pack(fill="both", expand=True)

    # Alt: Butonlar
    frame_bottom = tk.Frame(root)
    frame_bottom.grid(row=2, column=0, columnspan=3, pady=10)

    tk.Button(frame_bottom, text="Clear", width=10, command=clear_asm).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Load", width=10, command=load_asm).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Save", width=10, command=save_asm).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Step", width=10, command=step).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Run", width=10, command=run).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Stop", width=10, command=stop).pack(side="left", padx=5)
    tk.Button(frame_bottom, text="Makine Koduna Çevir", width=18, command=assemble_code).pack(side="left", padx=5)

    # Başlangıçta register, flag ve memory göster
    update_registers()
    update_flags()
    update_memory()
    clear_highlight()
    highlight_current_pc()

    # Reference sekmesi için açıklama ve örnekler
    instruction_explanations = {
        'LDAA': ('A akümülatörüne veri yükler', 'LDAA #10h'),
        'LDAB': ('B akümülatörüne veri yükler', 'LDAB 20h'),
        'STAA': ('A akümülatöründeki veriyi belleğe yazar', 'STAA 30h'),
        'STAB': ('B akümülatöründeki veriyi belleğe yazar', 'STAB 40h'),
        'ADDA': ('A akümülatörüne toplama yapar', 'ADDA #05h'),
        'ADDB': ('B akümülatörüne toplama yapar', 'ADDB 50h'),
        'SUBA': ('A akümülatöründen çıkarma yapar', 'SUBA #01h'),
        'SUBB': ('B akümülatöründen çıkarma yapar', 'SUBB 60h'),
        'JMP': ('Programın akışını verilen adrese atlatır', 'JMP 1000h'),
        'JSR': ('Subroutine çağırır', 'JSR 2000h'),
        'BRA': ('Koşulsuz dallanma', 'BRA LABEL'),
        'BEQ': ('Sonuç sıfırsa dallan', 'BEQ LABEL'),
        'BNE': ('Sonuç sıfır değilse dallan', 'BNE LABEL'),
        'CLR': ('Bir adresi veya registerı sıfırlar', 'CLR 70h'),
        'NOP': ('Hiçbir işlem yapmaz', 'NOP'),
        'RTS': ('Subroutine dönüşü', 'RTS'),
        'COMA': ('A akümülatörünü komplemanlar', 'COMA'),
        'COM': ('Bellekteki veriyi komplemanlar', 'COM 80h'),
        'INC': ('Bir adresi veya registerı bir artırır', 'INC 90h'),
        'DEC': ('Bir adresi veya registerı bir azaltır', 'DEC 91h'),
        'ANDA': ('A ile operandı AND işlemi yapar', 'ANDA #0Fh'),
        'EORA': ('A ile operandı XOR işlemi yapar', 'EORA #0Fh'),
        'ORA': ('A ile operandı OR işlemi yapar', 'ORA #0Fh'),
        'LSR': ('Sağa kaydırır (mantıksal)', 'LSR 92h'),
        'ASL': ('Sola kaydırır (aritmetik)', 'ASL 93h'),
        'ROL': ('Sola döndürür', 'ROL 94h'),
        'ROR': ('Sağa döndürür', 'ROR 95h'),
        'TBA': ('B değerini A ya kopyalar', 'TBA'),
        'SBA': ('A = A - B', 'SBA'),
        'BCC': ('Carry clear ise dallan', 'BCC LABEL'),
        'BCS': ('Carry set ise dallan', 'BCS LABEL'),
        'BMI': ('Negatifse dallan', 'BMI LABEL'),
        'BPL': ('Pozitifse dallan', 'BPL LABEL'),
        'BVS': ('Overflow set ise dallan', 'BVS LABEL'),
        'BVC': ('Overflow clear ise dallan', 'BVC LABEL'),
        'CMPA': ('A ile operandı karşılaştırır', 'CMPA #10h'),
        'CMPB': ('B ile operandı karşılaştırır', 'CMPB #10h'),
        'LDX': ('X registerına veri yükler', 'LDX #1234h'),
        'STX': ('X registerını belleğe yazar', 'STX 2000h'),
        'TSX': ('SP değerini X registerına kopyalar', 'TSX'),
        'TXS': ('X değerini SP registerına kopyalar', 'TXS'),
        'PSHA': ('A registerını stacke atar', 'PSHA'),
        'PULA': ('Stackten A registerına veri çeker', 'PULA'),
        'PSHX': ('X registerını stacke atar', 'PSHX'),
        'PULX': ('Stackten X registerına veri çeker', 'PULX'),
        'SBCA': ('A = A - operand - Carry', 'SBCA #01h'),
        'SBCB': ('B = B - operand - Carry', 'SBCB #01h'),
        'TAX': ('A değerini X registerına kopyalar', 'TAX'),
        'TXA': ('X değerini A registerına kopyalar', 'TXA'),
        'TBX': ('B değerini X registerına kopyalar', 'TBX'),
        'TXB': ('X değerini B registerına kopyalar', 'TXB'),
        'SWI': ('Yazılım kesmesi', 'SWI'),
    }

    reference_scrollbar = tk.Scrollbar(tab_reference, orient="vertical")
    reference_text = tk.Text(tab_reference, width=90, height=30, bg="#222233", fg="#fff", font=("Consolas", 10), yscrollcommand=reference_scrollbar.set)
    reference_scrollbar.config(command=reference_text.yview)
    reference_text.pack(side="left", fill="both", expand=True)
    reference_scrollbar.pack(side="right", fill="y")
    reference_text.insert("end", f"{'Komut':<8} {'Mod':<10} {'Opcode':<8} {'Byte':<5} {'Açıklama':<35} {'Örnek':<20}\n")
    reference_text.insert("end", "-"*100 + "\n")
    for mnemonic, modes in INSTRUCTION_SET.items():
        if not modes:
            continue
        aciklama, ornek = instruction_explanations.get(mnemonic, ("", ""))
        for mode, (opcode, bytelen) in modes.items():
            reference_text.insert("end", f"{mnemonic:<8} {mode:<10} {opcode:<8} {bytelen:<5} {aciklama:<35} {ornek:<20}\n")
    reference_text.config(state="disabled")

    root.mainloop() 