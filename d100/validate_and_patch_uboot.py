#!/usr/bin/env python3
"""Patch the stock LG D100 (L20, luv50ss sibling, MT6572) LK to accept an
unsigned RECOVERY image. Single 4-byte patch at file offset 0x1f2e0, found
by tracing the LK's "Boot Certificate" check with Ghidra: the function that
makes the cryptographic verification call for RECOVERY always returns
whatever is in R0, so forcing R0 = 0 before returning skips the check
unconditionally.

    30 B5 87 B0   (movs r3, ...; wrapper call)   -- stock
    00 20 70 47   (movs r0, #0; bx lr)           -- patched

Only accepts the exact stock D100 V10a LK (sha256 checked below); refuses
to touch anything else.
"""
import hashlib
import sys

OFFSET = 0x1f2e0
STOCK_BYTES = bytes.fromhex("30b587b0")
PATCHED_BYTES = bytes.fromhex("00207047")

STOCK_SHA256 = "5fdf7edad181793692a8ea27060690b877a3ca62b4388dd9a9ce7295530b2b59"
PATCHED_SHA256 = "f83d5188ccf683c8fbcb8de3337c4164a14a1850c7d1e00bb33f417db9dea584"


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <stock_lk.bin> <output_patched.bin>")
        return 1

    in_path, out_path = sys.argv[1], sys.argv[2]
    with open(in_path, "rb") as f:
        data = bytearray(f.read())

    digest = sha256_of(data)
    if digest != STOCK_SHA256:
        print(f"REFUSING: input sha256 is {digest}")
        print(f"          expected stock D100 V10a LK {STOCK_SHA256}")
        print("This script only patches the exact stock LK it was tested against.")
        return 1

    if bytes(data[OFFSET:OFFSET + 4]) != STOCK_BYTES:
        print("REFUSING: input hash matched but the bytes at the patch offset did not.")
        return 1

    data[OFFSET:OFFSET + 4] = PATCHED_BYTES

    out_digest = sha256_of(bytes(data))
    if out_digest != PATCHED_SHA256:
        print(f"INTERNAL ERROR: patched output sha256 is {out_digest}, expected {PATCHED_SHA256}")
        return 1

    with open(out_path, "wb") as f:
        f.write(data)

    print(f"OK: wrote {out_path}, sha256 {out_digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
