"""Packet Tracer 7+/8.x .pkt codec: pure-Python Twofish-EAX."""
import sys, zlib, struct

T = {
 0: ([0x8,0x1,0x7,0xD,0x6,0xF,0x3,0x2,0x0,0xB,0x5,0x9,0xE,0xC,0xA,0x4],
     [0xE,0xC,0xB,0x8,0x1,0x2,0x3,0x5,0xF,0x4,0xA,0x6,0x7,0x0,0x9,0xD],
     [0xB,0xA,0x5,0xE,0x6,0xD,0x9,0x0,0xC,0x8,0xF,0x3,0x2,0x4,0x7,0x1],
     [0xD,0x7,0xF,0x4,0x1,0x2,0x6,0xE,0x9,0xB,0x3,0x0,0x8,0x5,0xC,0xA]),
 1: ([0x2,0x8,0xB,0xD,0xF,0x7,0x6,0xE,0x3,0x1,0x9,0x4,0x0,0xA,0xC,0x5],
     [0x1,0xE,0x2,0xB,0x4,0xC,0x3,0x7,0x6,0xD,0xA,0x5,0xF,0x9,0x0,0x8],
     [0x4,0xC,0x7,0x5,0x1,0x6,0x9,0xA,0x0,0xE,0xD,0x8,0x2,0xB,0x3,0xF],
     [0xB,0x9,0x5,0x1,0xC,0x3,0xD,0xE,0x6,0x4,0x7,0xF,0x2,0x0,0x8,0xA]),
}

def ror4(x, n):
    return ((x >> n) | (x << (4 - n))) & 0xF

def mkq(t):
    out = []
    for x in range(256):
        a0, b0 = x >> 4, x & 15
        a1 = a0 ^ b0; b1 = a0 ^ ror4(b0, 1) ^ ((8 * a0) & 15)
        a2, b2 = t[0][a1], t[1][b1]
        a3 = a2 ^ b2; b3 = a2 ^ ror4(b2, 1) ^ ((8 * a2) & 15)
        a4, b4 = t[2][a3], t[3][b3]
        out.append(16 * b4 + a4)
    return out

Q0, Q1 = mkq(T[0]), mkq(T[1])

def gfmul(a, b, poly):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 0x100: a ^= poly
        b >>= 1
    return r

MDS = [[0x01,0xEF,0x5B,0x5B],[0x5B,0xEF,0xEF,0x01],[0xEF,0x5B,0x01,0xEF],[0xEF,0x01,0xEF,0x5B]]
RS = [[0x01,0xA4,0x55,0x87,0x5A,0x58,0xDB,0x9E],[0xA4,0x56,0x82,0xF3,0x1E,0xC6,0x68,0xE5],
      [0x02,0xA1,0xFC,0xC1,0x47,0xAE,0x3D,0x19],[0xA4,0x55,0x87,0x5A,0x58,0xDB,0x9E,0x03]]
M32 = 0xFFFFFFFF
def rol(x, n): return ((x << n) | (x >> (32 - n))) & M32
def ror(x, n): return ((x >> n) | (x << (32 - n))) & M32

def mds_col(j, y):  # contribution of byte y in column j
    return sum(gfmul(MDS[i][j], y, 0x169) << (8 * i) for i in range(4))

def h(X, L):
    y = [(X >> (8 * i)) & 0xFF for i in range(4)]
    l = [[(w >> (8 * i)) & 0xFF for i in range(4)] for w in L]
    if len(L) != 2: raise ValueError("only 128-bit keys")
    y[0] = Q1[Q0[Q0[y[0]] ^ l[1][0]] ^ l[0][0]]
    y[1] = Q0[Q0[Q1[y[1]] ^ l[1][1]] ^ l[0][1]]
    y[2] = Q1[Q1[Q0[y[2]] ^ l[1][2]] ^ l[0][2]]
    y[3] = Q0[Q1[Q1[y[3]] ^ l[1][3]] ^ l[0][3]]
    r = 0
    for j in range(4): r ^= mds_col(j, y[j])
    return r

class Twofish:
    def __init__(self, key):
        assert len(key) == 16
        M = [struct.unpack('<I', key[4*i:4*i+4])[0] for i in range(4)]
        Me, Mo = [M[0], M[2]], [M[1], M[3]]
        S = []
        for i in range(2):
            s = [0]*4
            for r in range(4):
                for c in range(8):
                    s[r] ^= gfmul(RS[r][c], key[8*i+c], 0x14D)
            S.append(s[0] | s[1] << 8 | s[2] << 16 | s[3] << 24)
        self.S = [S[1], S[0]]
        rho = 0x01010101
        K = []
        for i in range(20):
            A = h(2*i*rho & M32, Me)
            B = rol(h((2*i+1)*rho & M32, Mo), 8)
            K.append((A + B) & M32)
            K.append(rol((A + 2*B) & M32, 9))
        self.K = K
        # full key-dependent tables
        s0 = [(self.S[0] >> (8*i)) & 0xFF for i in range(4)]
        s1 = [(self.S[1] >> (8*i)) & 0xFF for i in range(4)]
        self.tb = [[0]*256 for _ in range(4)]
        for x in range(256):
            self.tb[0][x] = mds_col(0, Q1[Q0[Q0[x] ^ s1[0]] ^ s0[0]])
            self.tb[1][x] = mds_col(1, Q0[Q0[Q1[x] ^ s1[1]] ^ s0[1]])
            self.tb[2][x] = mds_col(2, Q1[Q1[Q0[x] ^ s1[2]] ^ s0[2]])
            self.tb[3][x] = mds_col(3, Q0[Q1[Q1[x] ^ s1[3]] ^ s0[3]])

    def g(self, X):
        t = self.tb
        return t[0][X & 0xFF] ^ t[1][(X >> 8) & 0xFF] ^ t[2][(X >> 16) & 0xFF] ^ t[3][X >> 24]

    def encrypt(self, block):
        K = self.K; g = self.g
        R = list(struct.unpack('<4I', block))
        R = [R[i] ^ K[i] for i in range(4)]
        for r in range(16):
            T0 = g(R[0]); T1 = g(rol(R[1], 8))
            F0 = (T0 + T1 + K[2*r+8]) & M32
            F1 = (T0 + 2*T1 + K[2*r+9]) & M32
            n2 = ror(R[2] ^ F0, 1)
            n3 = rol(R[3], 1) ^ F1
            R = [n2, n3, R[0], R[1]]
        out = [R[2] ^ K[4], R[3] ^ K[5], R[0] ^ K[6], R[1] ^ K[7]]
        return struct.pack('<4I', *out)

def xorb(a, b): return bytes(x ^ y for x, y in zip(a, b))

def dbl(b):
    n = int.from_bytes(b, 'big') << 1
    if n >> 128: n = (n & ((1 << 128) - 1)) ^ 0x87
    return n.to_bytes(16, 'big')

def cmac(c, data):
    L = c.encrypt(bytes(16)); K1 = dbl(L); K2 = dbl(K1)
    blocks = [data[i:i+16] for i in range(0, len(data), 16)] or [b'']
    last = blocks[-1]
    if len(last) == 16: last = xorb(last, K1)
    else: last = xorb(last + b'\x80' + bytes(15 - len(last)), K2)
    blocks[-1] = last
    x = bytes(16)
    for b in blocks: x = c.encrypt(xorb(x, b))
    return x

def omac(c, t, data): return cmac(c, bytes(15) + bytes([t]) + data)

def ctr(c, iv, data):
    n = int.from_bytes(iv, 'big'); out = bytearray()
    for i in range(0, len(data), 16):
        ks = c.encrypt(n.to_bytes(16, 'big')); n = (n + 1) & ((1 << 128) - 1)
        chunk = data[i:i+16]
        out += xorb(chunk, ks[:len(chunk)])
    return bytes(out)

KEY = bytes([0x89]*16); NONCE = bytes([0x10]*16)

def eax_enc(pt):
    c = Twofish(KEY); N = omac(c, 0, NONCE); H = omac(c, 1, b'')
    ct = ctr(c, N, pt); tag = xorb(xorb(N, H), omac(c, 2, ct))
    return ct + tag

def eax_dec(data):
    c = Twofish(KEY); ct, tag = data[:-16], data[-16:]
    N = omac(c, 0, NONCE); H = omac(c, 1, b'')
    if xorb(xorb(N, H), omac(c, 2, ct)) != tag: raise ValueError("EAX tag mismatch")
    return ctr(c, N, ct)

def decode(raw):
    n = len(raw)
    s1 = bytes(raw[n-1-i] ^ ((n - i*n) & 0xFF) for i in range(n))
    s2 = eax_dec(s1)
    m = len(s2)
    s3 = bytes(s2[i] ^ ((m - i) & 0xFF) for i in range(m))
    return zlib.decompress(s3[4:])

def encode(xml):
    comp = struct.pack('>I', len(xml)) + zlib.compress(xml)
    m = len(comp)
    s2 = bytes(comp[i] ^ ((m - i) & 0xFF) for i in range(m))
    s1 = eax_enc(s2)
    n = len(s1)
    out = bytearray(n)
    for i in range(n):
        out[n-1-i] = s1[i] ^ ((n - i*n) & 0xFF)
    return bytes(out)

if __name__ == '__main__':
    tf = Twofish(bytes(16))
    assert tf.encrypt(bytes(16)).hex().upper() == '9F589F5CF6122C32B6BFEC2F2AE8C35A', tf.encrypt(bytes(16)).hex()
    mode, src, dst = sys.argv[1:4]
    data = open(src, 'rb').read()
    out = decode(data) if mode == 'd' else encode(data)
    open(dst, 'wb').write(out)
    print(mode, len(data), '->', len(out))
