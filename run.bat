@echo off
py src/assembler.py tests/spec_test.json spec.bin --test
py src/assembler.py tests/vector_abs_1.json vec1.bin
py src/interpreter.py vec1.bin dump_vec1.json 1000:1007
type dump_vec1.json
echo.
pause