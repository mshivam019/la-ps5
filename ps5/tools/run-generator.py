#!/usr/bin/env python3
"""Run tools/gen.py with additional guards for the generated game code.

The app refuses modules whose tools/gen.py or tools/patches.py differ from its
own (ps5/tools/module-support.py). These guards need nothing new from the app,
so they are added here and modules keep working with the released app.
"""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import gen
from lifter import hx

# An event whose handler is an empty std::function. The event dispatcher
# main+0x108ddc0 calls it through main+0x108dfc0, which throws
# std::bad_function_call, and catches that itself: it returns 0, "not handled".
# Recompiled code cannot unwind, so the throw ended the game: warps, and the
# boat under the bridge in Martha's Bay. Go where the catch goes instead.
# From LAS Recomp c502b1dc (its issue #41); v1.0.0 addresses.
EMPTY_HANDLER_CALL = 0x700108de48
EMPTY_HANDLER_CATCH = 0x700108de00
EMPTY_HANDLER_WORD = 0x9400005e  # bl main+0x108dfc0


def empty_handler(module, a):
    word = struct.unpack_from('<I', module.nso.image, a - module.base)[0]
    if word != EMPTY_HANDLER_WORD:
        raise ValueError(f'Unexpected instruction at {a:#x}: {word:#x}')
    target = module.lift(a).target
    return (f'if (c->x[0] == 0) goto L_{EMPTY_HANDLER_CATCH:x}; '
            f'c->x[30] = {hx(a + 4)}; {gen.fname(target)}(c);  /* {a:#x}: an empty event handler is skipped */')


def scan(module, entry, end, original=gen.Module.scan):
    labels, ext, tables = original(module, entry, end)
    if entry <= EMPTY_HANDLER_CALL < end:
        if not entry <= EMPTY_HANDLER_CATCH < end:
            raise ValueError('The event dispatcher is not one function in this dump')
        labels = labels | {EMPTY_HANDLER_CATCH}
    return labels, ext, tables


if gen.PATCHES.setdefault(EMPTY_HANDLER_CALL, empty_handler) is not empty_handler:
    raise SystemExit('tools/patches.py already handles this call; remove the guard here')
gen.Module.scan = scan

if __name__ == '__main__':
    gen.main()
