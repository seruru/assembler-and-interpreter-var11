import argparse
import json
import sys

# Значения полей A (Opcode) согласно заданию
OPCODE_LOAD_CONST = 210
OPCODE_READ_MEM = 184
OPCODE_WRITE_MEM = 114
OPCODE_BITREVERSE = 92

def get_intermediate_representation(command_data):
    cmd = command_data.get("opcode")
    args = command_data.get("args")
    
    if cmd == "LOAD_CONST":
        # A=210, B=Константа, C=Адрес
        return {"A": OPCODE_LOAD_CONST, "B": args["value"], "C": args["addr"]}
        
    elif cmd == "READ_MEM":
        # A=184, B=Адрес(src), C=Адрес(dst)
        return {"A": OPCODE_READ_MEM, "B": args["addr_src"], "C": args["addr_dst"]}
        
    elif cmd == "WRITE_MEM":
        # A=114, B=Адрес(dst), C=Адрес(src) - (см. таблицу задания: Результат по адресу B)
        return {"A": OPCODE_WRITE_MEM, "B": args["addr_dst"], "C": args["addr_src"]}
        
    elif cmd == "BITREVERSE":
        # A=92, B=Адрес(dst), C=Адрес(src)
        return {"A": OPCODE_BITREVERSE, "B": args["addr_dst"], "C": args["addr_src"]}
        
    else:
        return None

def main():
    parser = argparse.ArgumentParser(description="Assembler Stage 1")
    parser.add_argument("input_file", help="Путь к исходному файлу")
    parser.add_argument("output_file", help="Путь к файлу-результату")
    parser.add_argument("--test", action="store_true", help="Режим тестирования")
    args = parser.parse_args()

    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            source_program = json.load(f)
    except Exception as e:
        print(f"Ошибка чтения файла: {e}")
        sys.exit(1)

    intermediate_program = []
    
    for command in source_program:
        ir = get_intermediate_representation(command)
        if ir:
            intermediate_program.append(ir)
        else:
            print(f"Неизвестная команда: {command.get('opcode')}")

    if args.test:
        for item in intermediate_program:
            print(f"A={item['A']}, B={item['B']}, C={item['C']}")

    with open(args.output_file, 'w') as f:
        pass

if __name__ == "__main__":
    main()