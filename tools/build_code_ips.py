import os, struct, json, zipfile

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR  = os.path.dirname(TOOLS_DIR)
BASE      = 0x00100000

def blz_decompress(comp: bytes) -> bytearray:
    """Decompress Nintendo 3DS ExeFS reverse-LZSS (.code) buffer."""
    inc_len = struct.unpack_from("<I", comp, len(comp) - 4)[0]
    hdr_top = struct.unpack_from("<I", comp, len(comp) - 8)[0]
    cmp_len = hdr_top & 0xffffff
    hdr_len = (hdr_top >> 24) & 0xff
    out_len = len(comp) + inc_len
    out = bytearray(out_len)
    out[:len(comp)] = comp
    src = len(comp) - hdr_len
    src_end = len(comp) - cmp_len
    dst = out_len
    while src > src_end:
        src -= 1
        flags = comp[src]
        for _ in range(8):
            if src <= src_end:
                break
            if (flags & 0x80) == 0:
                src -= 1
                dst -= 1
                out[dst] = comp[src]
            else:
                src -= 2
                info = (comp[src + 1] << 8) | comp[src]
                count = (info >> 12) + 3
                disp  = (info & 0xfff) + 3
                for _ in range(count):
                    dst -= 1
                    out[dst] = out[dst + disp]
            flags = (flags << 1) & 0xff
    return out

def apply_ips(base_bin: bytes, ips: bytes) -> bytearray:
    out = bytearray(base_bin)
    p = 5
    while p < len(ips):
        if ips[p:p + 3] == b"EOF":
            break
        off = int.from_bytes(ips[p:p + 3], "big"); p += 3
        sz  = int.from_bytes(ips[p:p + 2], "big"); p += 2
        out[off:off + sz] = ips[p:p + sz]; p += sz
    return out

def make_ips(orig_b: bytes, mod_b: bytes):
    out = bytearray(b"PATCH")
    i, n, recs = 0, len(orig_b), 0
    while i < n:
        if orig_b[i] == mod_b[i]:
            i += 1
            continue
        start = i
        while i < n:
            if orig_b[i] != mod_b[i]:
                i += 1
            else:
                gap = 0
                while i + gap < n and orig_b[i + gap] == mod_b[i + gap] and gap <= 5:
                    gap += 1
                if gap <= 5 and i + gap < n:
                    i += gap
                else:
                    break
            if i - start >= 0xffff:
                break
        chunk = mod_b[start:i]
        if start == 0x454f46:
            start -= 1
            chunk = bytes([mod_b[start]]) + chunk
        out += bytes([(start >> 16) & 0xff, (start >> 8) & 0xff, start & 0xff])
        out += struct.pack(">H", len(chunk)) + chunk
        recs += 1
    out += b"EOF"
    return bytes(out), recs

class ArmAsm:
    def __init__(self, start_va):
        self.start_va = start_va
        self.words = []
        self.labels = {}
        self.fixups = []

    @property
    def pc_va(self):
        return self.start_va + len(self.words) * 4

    def label(self, name):
        self.labels[name] = self.pc_va

    def emit(self, w):
        self.words.append(w & 0xffffffff)

    def bl(self, target_va, cond=0xe):
        idx = len(self.words)
        self.emit(0)
        self.fixups.append((idx, "bl", (cond, target_va)))

    def b(self, target, cond=0xe):
        idx = len(self.words)
        self.emit(0)
        self.fixups.append((idx, "b", (cond, target)))

    def ldr_lit(self, rd, val, cond=0xe):
        idx = len(self.words)
        self.emit(0)
        self.fixups.append((idx, "lit", (cond, rd, val)))

    def finish(self):
        lits = {}
        for idx, kind, info in list(self.fixups):
            if kind == "lit":
                _, _, val = info
                if val not in lits:
                    lits[val] = self.pc_va
                    self.emit(val)
        for idx, kind, info in self.fixups:
            ins_va = self.start_va + idx * 4
            if kind == "bl":
                cond, target_va = info
                if isinstance(target_va, str):
                    target_va = self.labels[target_va]
                off = (target_va - (ins_va + 8)) // 4
                self.words[idx] = (cond << 28) | 0x0b000000 | (off & 0xffffff)
            elif kind == "b":
                cond, target = info
                target_va = self.labels[target] if isinstance(target, str) else target
                off = (target_va - (ins_va + 8)) // 4
                self.words[idx] = (cond << 28) | 0x0a000000 | (off & 0xffffff)
            elif kind == "lit":
                cond, rd, val = info
                off = lits[val] - (ins_va + 8)
                assert 0 <= off < 4096
                self.words[idx] = (cond << 28) | 0x059f0000 | (rd << 12) | off
        return b"".join(struct.pack("<I", w) for w in self.words)

def make_bl(src_va, dst_va):
    off = (dst_va - (src_va + 8)) // 4
    return 0xeb000000 | (off & 0xffffff)

def main():
    comp_code = open(os.path.join(ROOT_DIR, r"dump\jp-extracted\.code"), "rb").read()
    orig = blz_decompress(comp_code)
    assert len(orig) == 0x1c9000

    with zipfile.ZipFile(os.path.join(ROOT_DIR, r"dump\upstream-v0.9.5-3DS-Luma.zip"), "r") as zf:
        upstream_ips = zf.read("FabStyle-English-v0.9.5-beta/3DS-SD-card-root/luma/titles/0004000000071D00/code.ips")
    pat = apply_ips(orig, upstream_ips)
    cues_by_scene = json.load(open(os.path.join(TOOLS_DIR, "event3d_cues.json"), "r", encoding="utf-8"))

    # 1. Relocate 178 strings out of .text slack (0x00284200..0x00284bff) into .rodata slack (0x002b9400+)
    strings = []
    pos = 0x184200
    while pos < 0x184c00:
        if pat[pos] == 0:
            pos += 1
            continue
        nul = pat.find(b"\x00", pos, 0x184c00)
        assert nul != -1
        strings.append((BASE + pos, bytes(pat[pos:nul + 1])))
        pos = nul + 1
    assert len(strings) == 178

    luma_bin = bytearray(pat)
    luma_bin[0x184200:0x184c00] = b"\x00" * (0x184c00 - 0x184200)
    cur, limit, in_b, addr_map = 0x1b9400, 0x1b9c00, False, {}
    for old_va, raw in strings:
        if cur + len(raw) > limit:
            assert not in_b
            in_b, cur, limit = True, 0x1b9e00, 0x1ba000
        assert cur + len(raw) <= limit
        luma_bin[cur:cur + len(raw)] = raw
        addr_map[old_va] = BASE + cur
        cur += len(raw)

    reloc_cnt = 0
    for off in range(0, len(luma_bin) - 3, 4):
        w = struct.unpack_from("<I", luma_bin, off)[0]
        if 0x00284200 <= w < 0x00284c00:
            struct.pack_into("<I", luma_bin, off, addr_map[w])
            reloc_cnt += 1
    assert reloc_cnt == 185

    luma_ips, luma_recs = make_ips(orig, luma_bin)
    luma_out = os.path.join(ROOT_DIR, r"patches\fix-luma-strings\code.ips")
    os.makedirs(os.path.dirname(luma_out), exist_ok=True)
    open(luma_out, "wb").write(luma_ips)
    assert apply_ips(orig, luma_ips) == luma_bin
    print(f"Wrote {luma_out} ({len(luma_ips)} bytes, {luma_recs} records)")

    # 2. Build full Event3D single-slot timed subtitle engine on top of luma_bin
    new_bin = bytearray(luma_bin)
    new_bin[0x1841fc:0x185000] = b"\x00" * (0x185000 - 0x1841fc)
    new_bin[0x1b9c00:0x1b9e00] = b"\x00" * 0x200

    PATH_TBL_VA = 0x002b9c00
    str_cur_va  = 0x002b9c28
    for i in range(10):
        s = f"rom:/Event3D/Sub{i + 1:02d}.g1t\x00".encode("ascii")
        struct.pack_into("<I", new_bin, PATH_TBL_VA - BASE + i * 4, str_cur_va)
        new_bin[str_cur_va - BASE : str_cur_va - BASE + len(s)] = s
        str_cur_va += 24
    assert str_cur_va <= 0x002b9e00

    G_HDRS_VA  = 0x00284800
    G_CUES_VA  = 0x00284828
    G_LAYER_VA = 0x002f8a00

    cue_idx = 0
    for i in range(10):
        sc_cues = cues_by_scene[str(i + 1)]
        struct.pack_into("<HH", new_bin, G_HDRS_VA - BASE + i * 4, cue_idx, len(sc_cues))
        for c in sc_cues:
            struct.pack_into("<6H", new_bin, G_CUES_VA - BASE + cue_idx * 12,
                             c["f0"], c["f1"], c["u"], c["v"], c["w"], c["h"])
            cue_idx += 1
    assert G_CUES_VA + cue_idx * 12 <= 0x00284c00

    assert struct.unpack_from("<I", new_bin, 0x00100044 - BASE)[0] == 0x002f89e8
    struct.pack_into("<I", new_bin, 0x00100044 - BASE, 0x002f8a80)
    assert new_bin[0x1c8b04:0x1c9000] == orig[0x1c8b04:0x1c9000]

    new_bin[0x0e6178:0x0e621c] = orig[0x0e6178:0x0e621c]
    struct.pack_into("<I", new_bin, 0x0e61d0, 0xe2861ef1)
    struct.pack_into("<I", new_bin, 0x0e61d8, 0xeaffffff)

    CODE_VA = 0x00284c00
    asm = ArmAsm(CODE_VA)
    EQ, NE, HS, LO = 0x0, 0x1, 0x2, 0x3

    asm.label("Event3DSub_SelectPath")
    asm.emit(0xe1d610d8); asm.emit(0xe2411001); asm.emit(0xe351000a)
    asm.ldr_lit(12, PATH_TBL_VA, LO); asm.emit(0x379c1101)
    asm.ldr_lit(1, 0x001e6340, HS); asm.emit(0xe12fff1e)

    asm.label("Event3DSub_Init")
    asm.emit(0xe92d41ff); asm.emit(0xe24dd020)
    asm.bl("Event3DSub_Destroy")
    asm.ldr_lit(4, G_LAYER_VA)
    asm.emit(0xe3a00000); asm.emit(0xe5c4006c)
    asm.emit(0xe3e00000); asm.emit(0xe1c406be)
    asm.emit(0xe1d600d8); asm.emit(0xe2405001); asm.emit(0xe355000a); asm.b("init_done", HS)
    asm.ldr_lit(0, 0x002bb934)
    asm.emit(0xe5900000); asm.emit(0xe3500000); asm.b("init_done", EQ)
    asm.emit(0xe5900034); asm.emit(0xe3500000); asm.b("init_done", EQ)
    asm.emit(0xe3a00000); asm.emit(0xe3a0106c)
    asm.label("zero_loop")
    asm.emit(0xe2511004); asm.emit(0xe7840001); asm.b("zero_loop", NE)
    asm.emit(0xe3a00000); asm.bl(0x001da8d0)
    asm.emit(0xe1a00004); asm.bl(0x001e1120)
    asm.emit(0xe2840030); asm.bl(0x001dd58c)
    asm.emit(0xe3a00004); asm.emit(0xe58d0000)
    asm.emit(0xe3a03000); asm.emit(0xe3a02000); asm.emit(0xe3a01000); asm.emit(0xe1a00004)
    asm.bl(0x001d9624)
    asm.emit(0xe3a00000); asm.emit(0xe1cd01b0); asm.emit(0xe1cd01b2)
    asm.emit(0xe3a01010); asm.emit(0xe1cd11b4); asm.emit(0xe1cd11b6)
    asm.emit(0xe58d0000); asm.emit(0xe28d1010); asm.emit(0xe58d1004)
    asm.emit(0xe58d4008); asm.emit(0xe58d000c)
    asm.emit(0xe2840030); asm.emit(0xe3a01000); asm.emit(0xe3a020c8); asm.emit(0xe3a0300c)
    asm.bl(0x001d9534)
    asm.emit(0xe3a00001); asm.bl(0x001da8d0)
    asm.emit(0xe5d40042); asm.emit(0xe3c00001); asm.emit(0xe5c40042)
    asm.emit(0xe3a00001); asm.emit(0xe5c4006c)
    asm.label("init_done")
    asm.emit(0xe28dd020); asm.emit(0xe8bd81ff)

    asm.label("Event3DSub_Update")
    asm.emit(0xe1a04000); asm.emit(0xe92d41ef)
    asm.ldr_lit(5, G_LAYER_VA)
    asm.emit(0xe5d5006c); asm.emit(0xe3500000); asm.b("upd_done", EQ)
    asm.emit(0xe1d400d8); asm.emit(0xe2400001); asm.emit(0xe350000a); asm.b("upd_done", HS)
    asm.emit(0xe2841b03); asm.emit(0xed910ab8); asm.emit(0xeebc0ac0); asm.emit(0xee106a10)
    asm.ldr_lit(1, G_HDRS_VA)
    asm.emit(0xe2812028); asm.emit(0xe0811100)
    asm.emit(0xe1d170b0); asm.emit(0xe1d180b2)
    asm.emit(0xe0870087); asm.emit(0xe0822100)
    asm.label("cue_loop")
    asm.emit(0xe3580000); asm.b("no_cue", EQ)
    asm.emit(0xe1d200b0); asm.emit(0xe1560000); asm.b("no_cue", LO)
    asm.emit(0xe1d210b2); asm.emit(0xe1560001); asm.b("found_cue", LO)
    asm.emit(0xe282200c); asm.emit(0xe2877001); asm.emit(0xe2488001); asm.b("cue_loop")
    asm.label("no_cue")
    asm.emit(0xe1d506fe); asm.emit(0xe3700001); asm.b("upd_done", EQ)
    asm.emit(0xe3e00000); asm.emit(0xe1c506be)
    asm.emit(0xe5d50042); asm.emit(0xe3c00001); asm.emit(0xe5c50042); asm.b("upd_done")
    asm.label("found_cue")
    asm.emit(0xe1d506fe); asm.emit(0xe1500007); asm.b("upd_done", EQ)
    asm.emit(0xe1c576be)
    asm.emit(0xe1d200b4); asm.emit(0xe1d210b6); asm.emit(0xe1d230b8); asm.emit(0xe1d260ba)
    asm.emit(0xe1c506b0); asm.emit(0xe1c516b2); asm.emit(0xe1c536b4); asm.emit(0xe1c566b6)
    asm.emit(0xe1c535b0); asm.emit(0xe1c565b2)
    asm.emit(0xe2630c01); asm.emit(0xe2800090); asm.emit(0xe1a000a0)
    asm.emit(0xe26610ea); asm.emit(0xe1c504bc); asm.emit(0xe1c514be)
    asm.emit(0xe5d50042); asm.emit(0xe3800001); asm.emit(0xe5c50042)
    asm.label("upd_done")
    asm.emit(0xe8bd81ef)

    asm.label("Event3DSub_Destroy")
    asm.emit(0xe92d401f); asm.ldr_lit(4, G_LAYER_VA)
    asm.emit(0xe5d4006c); asm.emit(0xe3500000); asm.b("dtor_done", EQ)
    asm.emit(0xe3a00000); asm.emit(0xe5c4006c); asm.emit(0xe5c40042); asm.emit(0xe5c4002c)
    asm.emit(0xe2840030); asm.bl(0x001b5d6c)
    asm.emit(0xe1a00004); asm.bl(0x001dcca4)
    asm.label("dtor_done")
    asm.emit(0xe8bd801f)

    asm.label("Event3DSub_CleanupHook")
    asm.emit(0xe92d4010); asm.bl(0x001dcca4); asm.bl("Event3DSub_Destroy"); asm.emit(0xe8bd8010)

    code_blob = asm.finish()
    assert CODE_VA + len(code_blob) <= 0x00285000
    new_bin[CODE_VA - BASE : CODE_VA - BASE + len(code_blob)] = code_blob

    struct.pack_into("<I", new_bin, 0x001e6178 - BASE, make_bl(0x001e6178, asm.labels["Event3DSub_SelectPath"]))
    struct.pack_into("<I", new_bin, 0x001e6224 - BASE, make_bl(0x001e6224, asm.labels["Event3DSub_Init"]))
    struct.pack_into("<I", new_bin, 0x001e637c - BASE, make_bl(0x001e637c, asm.labels["Event3DSub_Update"]))
    struct.pack_into("<I", new_bin, 0x001b17b0 - BASE, make_bl(0x001b17b0, asm.labels["Event3DSub_CleanupHook"]))
    struct.pack_into("<I", new_bin, 0x001e7e50 - BASE, make_bl(0x001e7e50, asm.labels["Event3DSub_Destroy"]))

    assert all(b == 0 for b in new_bin[0x1841fc:0x184800])
    assert all(b == 0 for b in new_bin[0x1b934c:0x1b9400])

    ips_bytes, rec_cnt = make_ips(orig, new_bin)
    out_ips = os.path.join(ROOT_DIR, r"patches\fix-event3d-subs\luma\titles\0004000000071D00\code.ips")
    os.makedirs(os.path.dirname(out_ips), exist_ok=True)
    open(out_ips, "wb").write(ips_bytes)
    assert apply_ips(orig, ips_bytes) == new_bin
    print(f"Wrote {out_ips} ({len(ips_bytes)} bytes, {rec_cnt} records)")

if __name__ == "__main__":
    main()
