#!/usr/bin/env python3
"""Generate, compile and run the event dispatcher's guarded call (no game data)."""
import importlib.util
from collections import Counter
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('run_generator', ROOT / 'ps5/tools/run-generator.py')
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
gen = guard.gen

BASE, ENTRY, END, CALLEE = 0x7000000000, 0x700108ddc0, 0x700108de50, 0x700108dfc0
NOP, RET = 0xd503201f, 0xd65f03c0


def module(call_word):
    words = {a: NOP for a in range(ENTRY, CALLEE + 8, 4)}
    words[ENTRY] = 0x14000000 | (guard.EMPTY_HANDLER_CALL - ENTRY) // 4       # b to the call
    words[guard.EMPTY_HANDLER_CATCH] = 0xd2800000                             # mov x0, #0
    words[guard.EMPTY_HANDLER_CATCH + 4] = RET
    words[guard.EMPTY_HANDLER_CALL] = call_word
    words[guard.EMPTY_HANDLER_CALL + 4] = RET
    m = gen.Module.__new__(gen.Module)
    m.name, m.base, m.lo, m.hi = 'main', BASE, ENTRY, CALLEE + 8
    m.words = tuple(words[a] for a in range(m.lo, m.hi, 4))
    m.lifter, m.cache, m.stats, m.mu = gen.Lifter(BASE, 'c'), {}, Counter(), None
    image = bytearray(ENTRY - BASE) + struct.pack(f'<{len(m.words)}I', *m.words)
    m.nso = SimpleNamespace(image=image)
    return m


def main():
    m = module(guard.EMPTY_HANDLER_WORD)
    labels, _, tables = m.scan(ENTRY, END)
    code = '\n'.join(m.emit_function(ENTRY, END, labels, tables, {}))
    harness = f'''#include "cpu.h"
#include "simd.h"
#include <assert.h>
#include <string.h>
volatile int g_fnprof;
void fnprof_hit(uint64_t a, uint64_t lr, uint64_t x0) {{ (void)a; (void)lr; (void)x0; }}
static int calls;
void f_{CALLEE:x}(Cpu *c) {{ assert(c->x[30] == {guard.EMPTY_HANDLER_CALL + 4:#x}); ++calls; c->x[0] = 7; }}
{code}
static Cpu cpu;
int main(void) {{
    f_{ENTRY:x}(&cpu); assert(calls == 0 && cpu.x[0] == 0);
    cpu.x[0] = 0x1234; f_{ENTRY:x}(&cpu); assert(calls == 1 && cpu.x[0] == 7);
    return 0;
}}
'''
    clang = shutil.which('clang')
    if not clang:
        raise SystemExit('clang is required')
    with tempfile.TemporaryDirectory() as work:
        source, program = Path(work) / 'guard.c', Path(work) / 'guard'
        source.write_text(harness)
        subprocess.run([clang, '-w', '-O1', '-march=x86-64-v3', '-std=gnu11', '-Wno-return-type', '-Wno-unused-label',
                        '-fno-strict-aliasing', '-ffunction-sections', '-Wl,--gc-sections',
                        '-I' + str(ROOT / 'runtime'), str(source), '-o', str(program), '-lm'], check=True)
        subprocess.run([str(program)], check=True)
    other = module(NOP)
    try:
        labels, _, tables = other.scan(ENTRY, END)
        other.emit_function(ENTRY, END, labels, tables, {})
    except ValueError:
        pass
    else:
        raise AssertionError('A different instruction must stop generation')
    print('Event guard passed: an empty handler is skipped, a real one is called')


if __name__ == '__main__':
    main()
