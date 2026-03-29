import src.cpu.cpu

result = src.cpu.cpu.CPU6800().get_instruction_info("LDAA")
print(result)
print(result["immediate"])
