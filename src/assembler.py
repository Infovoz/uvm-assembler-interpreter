"""Ассемблер учебной виртуальной машины (Вариант 17)."""

import argparse
import json
from pathlib import Path
from typing import Any

OP_LOAD_CONST = 13
OP_READ_MEM = 22
OP_WRITE_MEM = 17
OP_ABS = 21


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


def format_ir_line(fields: dict[str, int]) -> str:
    """Форматирует словарь полей команды в строку вида A=13, B=769, C=10."""
    parts = [f"{key}={val}" for key, val in fields.items()]
    return ", ".join(parts)


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 17)")
    parser.add_argument("source", type=Path, help="Путь к исходному JSON")
    parser.add_argument("output", type=Path, help="Путь к выходному бинарнику")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Вывести промежуточное представление на экран",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    args = parse_args()
    raw_text = args.source.read_text(encoding="utf-8")
    program = json.loads(raw_text)
    ir_program = assemble_to_ir(program)

    if args.test:
        for item in ir_program:
            print(format_ir_line(item))


if __name__ == "__main__":
    main()