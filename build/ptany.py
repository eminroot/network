"""Decode any PT file (5.x/6.x XOR or 7+ Twofish) to XML bytes."""
import sys, zlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptcodec

def decode_any(raw):
    try:
        return ptcodec.decode(raw)
    except Exception:
        n = len(raw)
        s = bytes(raw[i] ^ ((n - i) & 0xFF) for i in range(n))
        return zlib.decompress(s[4:])
