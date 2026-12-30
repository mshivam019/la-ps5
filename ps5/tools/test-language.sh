#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
OUT=$(mktemp -d /tmp/la-language-test.XXXXXX)
trap 'rm -rf "$OUT"' EXIT INT TERM
${CC:-clang} -std=gnu11 -D_GNU_SOURCE -g -fsanitize=address,undefined -Wall -Wno-unused-function \
  "$ROOT/ps5/tests/language.c" "$ROOT/runtime/settings.c" "$ROOT/runtime/services/am.c" \
  "$ROOT/runtime/services/hid_set.c" -o "$OUT/test"
ASAN_OPTIONS=detect_leaks=0 "$OUT/test" "$OUT/larecomp.ini" 2>"$OUT/log" || { cat "$OUT/log" >&2; exit 1; }
