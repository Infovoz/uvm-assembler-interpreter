"""Ассемблер учебной виртуальной машины (Вариант 17)."""

import argparse
import json
from pathlib import Path
from typing import Any

OP_LOAD_CONST = 13
OP_READ_MEM = 22
OP_WRITE_MEM = 17
OP_ABS = 21

SHIFT_B = 5
SHIFT_C_LOAD = 33
SHIFT_C_STD = 22

SIZE_LOAD_CONST = 7
SIZE_STD = 5
MASK_B_LOAD = (1 << 28) - 1


def parse_load_const(instr: dict[str, Any]) -> dict[str, int]:
    """Преобразует команду загрузки константы в IR."""
    return {
        "A": OP_LOAD_CONST,
        "B": int(instr["const"]),
        "C": int(instr["addr"]),
    }


def parse_read_mem(instr: dict[str, Any]) -> dict[str, int]:
    """Преобразует команду чтения из памяти в IR."""
    return {
        "A": OP_READ_MEM,
        "B": int(instr["dst"]),
        "C": int(instr["src"]),
    }


def parse_write_mem(instr: dict[str, Any]) -> dict[str, int]:
    """Преобразует команду записи в память в IR."""
    return {
        "A": OP_WRITE_MEM,
        "B": int(instr["dst_ptr"]),
        "C": int(instr["src"]),
    }


def parse_abs(instr: dict[str, Any]) -> dict[str, int]:
    """Преобразует унарную команду abs() в IR."""
    return {
        "A": OP_ABS,
        "B": int(instr["src"]),
        "C": int(instr["dst"]),
    }


HANDLERS = {
    "load_const": parse_load_const,
    "read_mem": parse_read_mem,
    "write_mem": parse_write_mem,
    "abs": parse_abs,
}


def assemble_to_ir(program: list[dict[str, Any]]) -> list[dict[str, int]]:
    """Транслирует JSON-программу в промежуточное представление."""
    ir_list: list[dict[str, int]] = []
    for instr in program:
        op_name = instr.get("op")
        if op_name not in HANDLERS:
            raise ValueError(f"Неизвестная команда: {op_name}")
        ir_list.append(HANDLERS[op_name](instr))
    return ir_list


def encode_instruction(fields: dict[str, int]) -> bytes:
    """Кодирует одну команду из IR в последовательность байтов."""
    op_code = fields["A"]
    val_b = fields["B"]
    val_c = fields["C"]
    if op_code == OP_LOAD_CONST:
        masked_b = val_b & MASK_B_LOAD
        raw = op_code | (masked_b << SHIFT_B) | (val_c << SHIFT_C_LOAD)
        return raw.to_bytes(SIZE_LOAD_CONST, byteorder="little")
    raw = op_code | (val_b << SHIFT_B) | (val_c << SHIFT_C_STD)
    return raw.to_bytes(SIZE_STD, byteorder="little")


def assemble_to_binary(ir_program: list[dict[str, int]]) -> list[bytes]:
    """Транслирует промежуточное представление в список байтовых команд."""
    return [encode_instruction(item) for item in ir_program]


def format_bytes_line(chunk: bytes) -> str:
    """Форматирует байты команды в вид 0x2D, 0x60, 0x00..."""
    return ", ".join(f"0x{byte:02X}" for byte in chunk)


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 17)")
    parser.add_argument("source", type=Path, help="Путь к исходному JSON")
    parser.add_argument("output", type=Path, help="Путь к выходному бинарнику")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Вывести машинный код в байтовом формате",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    args = parse_args()
    raw_text = args.source.read_text(encoding="utf-8")
    program = json.loads(raw_text)
    ir_program = assemble_to_ir(program)
    encoded_chunks = assemble_to_binary(ir_program)

    binary_data = b"".join(encoded_chunks)
    args.output.write_bytes(binary_data)
    print(f"Размер двоичного файла: {len(binary_data)} байт")

    if args.test:
        for chunk in encoded_chunks:
            print(format_bytes_line(chunk))


if __name__ == "__main__":
    main()