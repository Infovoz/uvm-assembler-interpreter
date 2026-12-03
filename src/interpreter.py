"""Интерпретатор учебной виртуальной машины (Вариант 17)."""

import argparse
import json
from pathlib import Path

OP_LOAD_CONST = 13
OP_READ_MEM = 22
OP_WRITE_MEM = 17
OP_ABS = 21

MASK_OP = 0x1F
MASK_17_BIT = (1 << 17) - 1
MASK_28_BIT = (1 << 28) - 1
SIGN_BIT_28 = 1 << 27

SHIFT_B = 5
SHIFT_C_LOAD = 33
SHIFT_C_STD = 22

SIZE_LOAD_CONST = 7
SIZE_STD = 5
MEMORY_SIZE = 4096


def sign_extend_28(value: int) -> int:
    """Преобразует 28-битное беззнаковое число в знаковое."""
    if value & SIGN_BIT_28:
        return value - (1 << 28)
    return value


def decode_instruction(
    memory: list[int], pc: int
) -> tuple[dict[str, int], int]:
    """Читает команду из памяти и возвращает (IR, новый_pc)."""
    op_code = memory[pc] & MASK_OP
    size = SIZE_LOAD_CONST if op_code == OP_LOAD_CONST else SIZE_STD
    chunk = bytes(memory[pc : pc + size])
    raw = int.from_bytes(chunk, byteorder="little")

    if op_code == OP_LOAD_CONST:
        val_b = sign_extend_28((raw >> SHIFT_B) & MASK_28_BIT)
        val_c = (raw >> SHIFT_C_LOAD) & MASK_17_BIT
    else:
        val_b = (raw >> SHIFT_B) & MASK_17_BIT
        val_c = (raw >> SHIFT_C_STD) & MASK_17_BIT

    return {"A": op_code, "B": val_b, "C": val_c}, pc + size


def exec_load_const(memory: list[int], instr: dict[str, int]) -> None:
    """Выполняет load_const: mem[C] = B."""
    memory[instr["C"]] = instr["B"]


def exec_read_mem(memory: list[int], instr: dict[str, int]) -> None:
    """Выполняет read_mem: mem[B] = mem[C]."""
    memory[instr["B"]] = memory[instr["C"]]


def exec_write_mem(memory: list[int], instr: dict[str, int]) -> None:
    """Выполняет write_mem: mem[mem[B]] = mem[C]."""
    target_addr = memory[instr["B"]]
    memory[target_addr] = memory[instr["C"]]


def exec_abs(memory: list[int], instr: dict[str, int]) -> None:
    """Выполняет унарную операцию abs: mem[C] = abs(mem[B])."""
    memory[instr["C"]] = abs(memory[instr["B"]])


EXECUTORS = {
    OP_LOAD_CONST: exec_load_const,
    OP_READ_MEM: exec_read_mem,
    OP_WRITE_MEM: exec_write_mem,
    OP_ABS: exec_abs,
}


def run_vm(program_bytes: bytes) -> list[int]:
    """Загружает программу в объединённую память и исполняет её."""
    memory = [0] * MEMORY_SIZE
    code_len = len(program_bytes)
    for idx, byte_val in enumerate(program_bytes):
        memory[idx] = byte_val

    pc = 0
    while pc < code_len:
        instr, pc = decode_instruction(memory, pc)
        op_code = instr["A"]
        if op_code not in EXECUTORS:
            raise ValueError(f"Неподдерживаемая операция: {op_code}")
        EXECUTORS[op_code](memory, instr)
    return memory


def parse_range(range_str: str) -> tuple[int, int]:
    """Разбирает диапазон адресов вида '1000:1010' или '1000-1010'."""
    sep = ":" if ":" in range_str else "-"
    start_str, end_str = range_str.split(sep, maxsplit=1)
    return int(start_str), int(end_str)


def save_dump(memory: list[int], dump_path: Path, addr_range: str) -> None:
    """Сохраняет срез памяти в JSON-файл."""
    start, end = parse_range(addr_range)
    dump_data = {str(addr): memory[addr] for addr in range(start, end + 1)}
    dump_path.write_text(
        json.dumps(dump_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Вариант 17)"
    )
    parser.add_argument(
        "binary", type=Path, help="Путь к бинарному файлу"
    )
    parser.add_argument(
        "dump", type=Path, help="Путь к выходному JSON-дампу"
    )
    parser.add_argument(
        "range", type=str, help="Диапазон адресов (например, 1000:1010)"
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения интерпретатора."""
    args = parse_args()
    program_bytes = args.binary.read_bytes()
    memory = run_vm(program_bytes)
    save_dump(memory, args.dump, args.range)


if __name__ == "__main__":
    main()