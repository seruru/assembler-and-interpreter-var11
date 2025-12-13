import sys
import argparse
import xml.etree.ElementTree as ET

OPCODE_LOAD_CONST = 210  # 0xD2
OPCODE_READ_MEM = 184    # 0xB8
OPCODE_WRITE_MEM = 114   # 0x72
OPCODE_BITREVERSE = 92   # 0x5C

MEM_SIZE = 4096
REG_COUNT = 8

class VirtualMachine:
    def __init__(self):
        self.memory = [0] * MEM_SIZE
        self.registers = [0] * REG_COUNT
        self.instruction_memory = b""
        self.pc = 0 

    def load_program(self, binary_path):
        with open(binary_path, "rb") as f:
            self.instruction_memory = f.read()

    def execute(self):
        while self.pc < len(self.instruction_memory):
            opcode = self.instruction_memory[self.pc]
            
            if opcode == OPCODE_LOAD_CONST:
                self._exec_load_const()
            elif opcode == OPCODE_READ_MEM:
                self._exec_read_mem()
            elif opcode == OPCODE_WRITE_MEM:
                self._exec_write_mem()
            elif opcode == OPCODE_BITREVERSE:
                self._exec_bitreverse()
            else:
                print(f"Unknown opcode: {opcode} at address {self.pc}")
                break

    def _exec_load_const(self):
        chunk = self.instruction_memory[self.pc : self.pc + 3]
        full_instruction = int.from_bytes(chunk, "little")
        
        const = (full_instruction >> 8) & 0xFF
        reg_addr = (full_instruction >> 16) & 0x07
        
        self.registers[reg_addr] = const
        self.pc += 3

    def _exec_read_mem(self):
        chunk = self.instruction_memory[self.pc : self.pc + 3]
        full_instruction = int.from_bytes(chunk, "little")
        
        addr_src = (full_instruction >> 8) & 0xFFF
        reg_dst = (full_instruction >> 20) & 0x07
        
        self.registers[reg_dst] = self.memory[addr_src]
        self.pc += 3

    def _exec_write_mem(self):
        chunk = self.instruction_memory[self.pc : self.pc + 3]
        full_instruction = int.from_bytes(chunk, "little")
        
        addr_dst = (full_instruction >> 8) & 0xFFF
        reg_src = (full_instruction >> 20) & 0x07
        
        self.memory[addr_dst] = self.registers[reg_src]
        self.pc += 3

    def _exec_bitreverse(self):
        chunk = self.instruction_memory[self.pc : self.pc + 4]
        if len(chunk) < 4:
            print("Error: Incomplete instruction for BITREVERSE")
            return
            
        full_instruction = int.from_bytes(chunk, "little")
        
        addr_dst = (full_instruction >> 8) & 0xFFF
        addr_src = (full_instruction >> 20) & 0xFFF

        val = self.memory[addr_src]

        bin_str = f"{val:016b}" 
        reversed_bin_str = bin_str[::-1]
        result = int(reversed_bin_str, 2)

        self.memory[addr_dst] = result
        
        self.pc += 4

    def dump_memory(self, output_path, start_addr, end_addr):
        root = ET.Element("memory_dump")

        start_addr = max(0, start_addr)
        end_addr = min(MEM_SIZE, end_addr)
        
        for i in range(start_addr, end_addr):
            cell = ET.SubElement(root, "cell")
            cell.set("address", str(i))
            cell.text = str(self.memory[i])
            
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ", level=0)
        tree.write(output_path, encoding="utf-8", xml_declaration=True)
        print(f"Memory dump saved to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="UVM Interpreter")
    parser.add_argument("binary_file", help="Path to binary file")
    parser.add_argument("result_file", help="Path to output XML memory dump")
    parser.add_argument("range", help="Memory range to dump (start:end)")
    
    args = parser.parse_args()
    
    try:
        start, end = map(int, args.range.split(":"))
    except ValueError:
        print("Invalid range format. Use start:end (e.g., 0:100)")
        sys.exit(1)

    vm = VirtualMachine()
    vm.load_program(args.binary_file)
    vm.execute()
    vm.dump_memory(args.result_file, start, end)

if __name__ == "__main__":
    main()