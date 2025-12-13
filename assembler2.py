import argparse
import json
import sys
import os

OPCODE_LOAD_CONST = 210  # 0xD2
OPCODE_READ_MEM = 184    # 0xB8
OPCODE_WRITE_MEM = 114   # 0x72
OPCODE_BITREVERSE = 92   # 0x5C

def print_hex_instruction(instruction_bytes, opcode_name, args):
    hex_str = ", ".join(f"0x{b:02X}" for b in instruction_bytes)
    print(f"{opcode_name} {args} -> {hex_str}")

def process_load_const(arguments, is_test_mode):
    opcode = OPCODE_LOAD_CONST
    constant = arguments["value"]
    address = arguments["addr"]
    
    instruction = opcode & 0xFF
    instruction |= (constant & 0xFF) << 8
    instruction |= (address & 0x7) << 16
    
    binary_chunk = instruction.to_bytes(3, byteorder='little')
    
    if is_test_mode:
        print_hex_instruction(binary_chunk, "LOAD_CONST", arguments)
        
    return binary_chunk

def process_read_mem(arguments, is_test_mode):
    opcode = OPCODE_READ_MEM
    source_address = arguments["addr_src"]
    destination_address = arguments["addr_dst"]
    
    instruction = opcode & 0xFF
    instruction |= (source_address & 0xFFF) << 8
    instruction |= (destination_address & 0x7) << 20
    
    binary_chunk = instruction.to_bytes(3, byteorder='little')
    
    if is_test_mode:
        print_hex_instruction(binary_chunk, "READ_MEM", arguments)
        
    return binary_chunk

def process_write_mem(arguments, is_test_mode):
    opcode = OPCODE_WRITE_MEM
    destination_address = arguments["addr_dst"]
    source_address = arguments["addr_src"]
    
    instruction = opcode & 0xFF
    instruction |= (destination_address & 0xFFF) << 8
    instruction |= (source_address & 0x7) << 20
    
    binary_chunk = instruction.to_bytes(3, byteorder='little')
    
    if is_test_mode:
        print_hex_instruction(binary_chunk, "WRITE_MEM", arguments)
        
    return binary_chunk

def process_bitreverse(arguments, is_test_mode):
    opcode = OPCODE_BITREVERSE
    destination_address = arguments["addr_dst"]
    source_address = arguments["addr_src"]
    
    instruction = opcode & 0xFF
    instruction |= (destination_address & 0xFFF) << 8
    instruction |= (source_address & 0xFFF) << 20
    
    binary_chunk = instruction.to_bytes(4, byteorder='little')
    
    if is_test_mode:
        print_hex_instruction(binary_chunk, "BITREVERSE", arguments)
        
    return binary_chunk

def main():
    parser = argparse.ArgumentParser(description="Assembler for UVM (Educational Virtual Machine)")
    parser.add_argument("input_file", help="Path to source file (JSON)")
    parser.add_argument("output_file", help="Path to result binary file")
    parser.add_argument("--test", action="store_true", help="Enable test mode output")
    args = parser.parse_args()

    try:
        with open(args.input_file, 'r', encoding='utf-8') as file:
            program_data = json.load(file)
    except FileNotFoundError:
        print(f"Error: File {args.input_file} not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Failed to parse JSON in {args.input_file}")
        sys.exit(1)

    binary_output = bytearray()

    for item in program_data:
        command = item.get("opcode")
        arguments = item.get("args")
        
        binary_chunk = b''
        
        if command == "LOAD_CONST":
            binary_chunk = process_load_const(arguments, args.test)
        elif command == "READ_MEM":
            binary_chunk = process_read_mem(arguments, args.test)
        elif command == "WRITE_MEM":
            binary_chunk = process_write_mem(arguments, args.test)
        elif command == "BITREVERSE":
            binary_chunk = process_bitreverse(arguments, args.test)
        else:
            print(f"Warning: Unknown command: {command}")
            continue
            
        binary_output.extend(binary_chunk)

    try:
        with open(args.output_file, 'wb') as file:
            file.write(binary_output)
        
        size = len(binary_output)
        print(f"Assembly complete. Output size: {size} bytes.")
        
    except IOError as e:
        print(f"Error writing to output file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()