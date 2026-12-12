import os, struct, json, zipfile
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR  = os.path.dirname(TOOLS_DIR)

# Read exact 44-byte G1T header (512x256 RGBA4444) and Movie.g1t from immutable upstream zip
UPSTREAM_ZIP = os.path.join(ROOT_DIR, r"dump\upstream-v0.9.5-3DS-Luma.zip")
with zipfile.ZipFile(UPSTREAM_ZIP, "r") as zf:
    G1T_HEADER = zf.read("FabStyle-English-v0.9.5-beta/3DS-SD-card-root/luma/titles/0004000000071D00/romfs/Event3D/Sub01.g1t")[:44]
    MOVIE_RAW  = zf.read("FabStyle-English-v0.9.5-beta/3DS-SD-card-root/luma/titles/0004000000071D00/romfs/Movie/Movie.g1t")
assert len(G1T_HEADER) == 44

font_path = r"C:\Windows\Fonts\arialbd.ttf"
if not os.path.exists(font_path):
    font_path = r"C:\Windows\Fonts\segoeuib.ttf"
FONT = ImageFont.truetype(font_path, 13)

SUBTITLE_SCRIPT = {
    1: [ # Sub01 - Leo at the beach (STRM_EV02_03_02_A, 77.21s)
        (3.55,  9.85,  "Sweetbriar spreads its roots deep and wide\nso it can endure any wind or snow..."),
        (11.10, 16.90, "And blooms for just a single day,\nas if it were smiling."),
        (17.55, 21.85, "Then, it leaves behind beautiful fruit for the future."),
        (23.00, 29.55, "Its tiny berries turn green, yellow, then vivid red—\nan accent color against the marine blue."),
        (41.00, 43.45, "Hey, look at that sky!"),
        (44.20, 47.55, "Far off in that deep blue sky, my future is waiting."),
        (48.20, 51.85, "The sky is sky blue. The sea is marine blue."),
        (52.35, 56.25, "The sea gets its color from the sky."),
        (57.85, 64.70, "Actually, I'm showing at the Mode Festa exhibition\nsale with some guys from the design course."),
        (66.85, 72.10, "If we sell out, it's my turn to treat you.\nI can't let you beat me, after all!"),
    ],
    2: [ # Sub02 - Leo & Staff at Mode Festa (STRM_EV02_06_02, 53.82s)
        (3.75,  5.30,  "This is the best!"),
        (6.10,  9.55,  "The fabric's perfect for this design, too."),
        (9.85,  13.05, "I think it looks great... Man, I'm nervous."),
        (13.80, 16.05, "Yes. Number 7, this way, please."),
        (16.90, 18.95, "Numbers up to 12, please stand by."),
        (40.50, 45.45, "Wow, gorgeous! So cool! I want that!"),
    ],
    3: [ # Sub03 - Yves cafe surprise gift (STRM_EV03_02_02, 49.28s)
        (2.95,  4.10,  "Hey, sis!"),
        (13.80, 15.55, "The stylist told me about you."),
        (16.25, 19.00, "You're an amazing businessperson, huh?"),
        (22.25, 26.05, "You kept your promise, so here's a present.\nGo on, open it."),
        (35.75, 39.85, "When you overheard me the other day,\nI was way more shocked than you, you know."),
        (41.15, 44.85, "So to pay you back for being surprised,\nthis one's my treat."),
    ],
    4: [ # Sub04 - Akira & Midori (STRM_EV04_10_03, 93.36s)
        (10.80, 15.00, "I can't let her see me like this."),
        (17.90, 20.35, "I know brooding is pointless."),
        (21.50, 25.25, "And that the past lays the groundwork for the future."),
        (26.10, 30.65, "But for now... please, leave me alone."),
        (38.40, 42.95, "What's wrong with you?\nAkira, how long are you going to stay like this?"),
        (45.00, 47.95, "The person you care about will end up hating you!"),
        (52.85, 56.85, "I'm sorry. I wasn't myself."),
        (65.45, 67.60, "I'll bring you something hot to drink."),
        (80.35, 84.60, "Thank you for worrying about me.\nI'm all right now."),
    ],
    5: [ # Sub05 - Akira in his room (STRM_EV04_10_04, 117.42s)
        (7.50,  12.50, "Even after seeing me like this, you'd comfort me?"),
        (15.00, 16.80, "I've failed as a doctor."),
        (18.80, 22.45, "I studied and worked as hard as I could."),
        (24.00, 27.95, "But now even that feels empty."),
        (32.85, 39.05, "Before I make you unhappy...\nplease, forget about me."),
        (42.45, 44.60, "Leave me alone."),
        (45.75, 48.30, "Please... just go."),
    ],
    6: [ # Sub06 - Akira confession (STRM_EV04_13_01, 54.02s)
        (1.85,  4.50,  "I'm not letting you go home tonight."),
        (5.05,  6.35,  "All right?"),
        (8.00,  10.75, "I want to give you all my love."),
        (11.40, 18.40, "To light a fire in your heart,\nand let it flicker and burn like a flame."),
        (20.85, 25.80, "So your hands will never be cold again."),
        (26.75, 30.45, "I swear it."),
        (31.45, 37.80, "This burning love, I give to you with all my life."),
        (38.60, 43.05, "I swear to you.\nNever again will I let your hands grow cold."),
        (45.30, 51.10, "And no matter what happens,\nI will protect you with this love."),
    ],
    7: [ # Sub07 - Photographer & Fleming (STRM_EV05_04_01, 24.36s)
        (2.45,  4.20,  "Nice, you look great!"),
        (4.85,  6.30,  "Face the camera, please."),
        (8.45,  10.30, "Just like a real princess!"),
        (12.35, 14.85, "Oh? Professor Fleming?"),
    ],
    8: [ # Sub08 - Fleming & Mary (STRM_EV05_07_01, 86.05s)
        (1.85,  6.00,  "Let me introduce you. This is my mother, Mary."),
        (7.35,  9.50,  "How do you do?"),
        (10.80, 15.35, "So you're the young lady my son told me about."),
        (16.15, 21.10, "I hear you're an excellent student\nin the business course."),
        (22.45, 28.75, "And that you've won a prize, too. How wonderful."),
        (32.95, 39.40, "I know full well that you're a wonderful woman."),
        (40.00, 48.05, "But even so, I cannot welcome you\ninto this family as a bride."),
        (49.25, 52.95, "I never said I'd decided to marry her."),
        (55.00, 61.75, "I only said I'd ask her to host\nthis year's charity party."),
        (63.45, 66.25, "It's the same thing!"),
        (66.90, 76.70, "For generations, our charity party has been hosted by\nthe lady of the manor—or the fiancée to become the next."),
        (78.75, 81.20, "I'm sorry. Let me explain."),
    ],
    9: [ # Sub09 - George phone outside (STRM_EV06_02_02, 23.86s)
        (9.80,  11.00, "Yes."),
        (14.70, 18.10, "Sorry, I'm on the phone.\nWait inside for a bit."),
    ],
    10: [ # Sub10 - George office & gift (STRM_EV06_02_03, 91.19s)
        (0.85,  5.75,  "...No. I can't accept those terms. Impossible."),
        (6.25,  7.70,  "Look at the financial statements."),
        (9.40,  11.05, "Do it the way I told you."),
        (12.45, 15.50, "No! Drop the pointless sentiment."),
        (16.15, 18.80, "Understand? This is business."),
        (22.20, 23.50, "Come in."),
        (26.20, 27.50, "...Over there."),
        (29.95, 33.80, "Hey, sorry to keep you waiting.\nPick anything you like."),
        (34.55, 37.70, "So what brings you all the way out here?"),
        (51.45, 56.95, "Don't like it?\nThen I'll have a new one sent over."),
        (70.10, 72.30, "Perfect. It suits you."),
        (73.85, 77.90, "Don't be shy. It's a thank-you. Take it."),
        (82.00, 88.20, "Sorry, if that's all you came for, I'm swamped\nwith work right now. See you."),
    ],
}

def render_strip(text):
    lines = text.split("\n")
    dummy = Image.new("RGBA", (400, 60), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dummy)
    line_bboxes = [dd.textbbox((0, 0), ln, font=FONT) for ln in lines]
    max_w = max(b[2] - b[0] for b in line_bboxes)
    strip_w = min(400, ((max_w + 8 + 1) // 2) * 2)
    assert max_w <= 392, f"Text too wide ({max_w}px): {text!r}"
    line_h = 15
    strip_h = len(lines) * line_h + 4
    if strip_h % 2:
        strip_h += 1

    im = Image.new("RGBA", (strip_w, strip_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for idx, ln in enumerate(lines):
        b = line_bboxes[idx]
        lw = b[2] - b[0]
        x = (strip_w - lw) // 2 - b[0]
        y = 2 + idx * line_h - b[1]
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                if dx == 0 and dy == 0:
                    continue
                if dx * dx + dy * dy <= 5:
                    d.text((x + dx, y + dy), ln, font=FONT, fill=(0, 0, 0, 255))
        d.text((x + 1, y + 2), ln, font=FONT, fill=(0, 0, 0, 220))
        d.text((x, y), ln, font=FONT, fill=(255, 255, 255, 255))
    return im

def morton2d(x, y):
    res = 0
    for i in range(3):
        res |= ((x >> i) & 1) << (2 * i)
        res |= ((y >> i) & 1) << (2 * i + 1)
    return res

MORTON_LUT = [[morton2d(x, y) for x in range(8)] for y in range(8)]

def encode_g1t_rgba4444(im):
    assert im.size == (512, 256)
    im_flip = im.transpose(Image.FLIP_TOP_BOTTOM)
    rgba = im_flip.tobytes()
    W, H = 512, 256
    pix = bytearray(W * H * 2)
    for ty in range(H // 8):
        for tx in range(W // 8):
            base = (ty * (W // 8) + tx) * 64 * 2
            for py in range(8):
                for px in range(8):
                    src = ((ty * 8 + py) * W + (tx * 8 + px)) * 4
                    r = (rgba[src] + 8) // 17
                    g = (rgba[src + 1] + 8) // 17
                    b = (rgba[src + 2] + 8) // 17
                    a = (rgba[src + 3] + 8) // 17
                    v = (r << 12) | (g << 8) | (b << 4) | a
                    struct.pack_into("<H", pix, base + MORTON_LUT[py][px] * 2, v)
    return G1T_HEADER + bytes(pix)

def decode_g1t_custom(raw_bytes, W, H):
    data = raw_bytes[44:]
    im = Image.new("RGBA", (W, H))
    px = im.load()
    idx = 0
    for ty in range(0, H, 8):
        for tx in range(0, W, 8):
            tile = struct.unpack_from("<64H", data, idx)
            idx += 128
            for py in range(8):
                for pxi in range(8):
                    v = tile[MORTON_LUT[py][pxi]]
                    px[tx + pxi, (H - 1) - (ty + py)] = (
                        ((v >> 12) & 0xf) * 17,
                        ((v >> 8) & 0xf) * 17,
                        ((v >> 4) & 0xf) * 17,
                        (v & 0xf) * 17,
                    )
    return im

assert len(MOVIE_RAW) == 44 + 256 * 128 * 2
NOW_PLAYING_IM = decode_g1t_custom(MOVIE_RAW, 256, 128).crop((0, 0, 180, 118))

def pack_maxrects(items, W=512, H=256, pad=2):
    sort_keys = [
        lambda x: (-x[4].size[0], -x[4].size[1]),
        lambda x: (-x[4].size[1], -x[4].size[0]),
        lambda x: (-(x[4].size[0] * x[4].size[1]), -x[4].size[0]),
    ]
    heuristics = [
        lambda fx, fy, fw, fh, rw, rh: (min(fw - rw, fh - rh), max(fw - rw, fh - rh), fy, fx),
        lambda fx, fy, fw, fh, rw, rh: (fw * fh - rw * rh, min(fw - rw, fh - rh), fy, fx),
        lambda fx, fy, fw, fh, rw, rh: (fy + rh, fx, min(fw - rw, fh - rh)),
    ]
    best_solution = None
    for sk in sort_keys:
        ordered = sorted(items, key=sk)
        for heur in heuristics:
            free_rects = [(180 + pad, 0, W - (180 + pad), H), (0, 118 + pad, W, H - (118 + pad))]
            coords = {}
            ok = True
            for idx, f0, f1, txt, strip in ordered:
                sw, sh = strip.size
                rw, rh = sw + pad, sh + pad
                best = None
                for fx, fy, fw, fh in free_rects:
                    if rw <= fw and rh <= fh:
                        score = heur(fx, fy, fw, fh, rw, rh)
                        if best is None or score < best[0]:
                            best = (score, fx, fy)
                if best is None:
                    ok = False
                    break
                _, px, py = best
                coords[idx] = (px, py, sw, sh)
                new_free = []
                for fx, fy, fw, fh in free_rects:
                    if px >= fx + fw or px + rw <= fx or py >= fy + fh or py + rh <= fy:
                        new_free.append((fx, fy, fw, fh))
                        continue
                    if px > fx:
                        new_free.append((fx, fy, px - fx, fh))
                    if px + rw < fx + fw:
                        new_free.append((px + rw, fy, (fx + fw) - (px + rw), fh))
                    if py > fy:
                        new_free.append((fx, fy, fw, py - fy))
                    if py + rh < fy + fh:
                        new_free.append((fx, py + rh, fw, (fy + fh) - (py + rh)))
                pruned = []
                for i, r1 in enumerate(new_free):
                    x1, y1, w1, h1 = r1
                    if not any(
                        i != j and x1 >= x2 and y1 >= y2 and x1 + w1 <= x2 + w2 and y1 + h1 <= y2 + h2
                        for j, (x2, y2, w2, h2) in enumerate(new_free)
                    ):
                        pruned.append(r1)
                free_rects = pruned
            if ok:
                max_y = max(y + h for (_, y, _, h) in coords.values())
                if best_solution is None or max_y < best_solution[0]:
                    best_solution = (max_y, coords)
    assert best_solution is not None, "Failed to pack items into 512x256!"
    return best_solution[1]

out_g1t_dir = os.path.join(ROOT_DIR, r"patches\fix-event3d-subs\luma\titles\0004000000071D00\romfs\Event3D")
os.makedirs(out_g1t_dir, exist_ok=True)

all_scene_cues = {}
total_cues = 0

for sid in range(1, 11):
    cues = SUBTITLE_SCRIPT[sid]
    atlas = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    atlas.paste(NOW_PLAYING_IM, (0, 0))

    items = []
    prev_end_f = 0
    for idx, (t0, t1, txt) in enumerate(cues):
        f0 = int(round(t0 * 60.0))
        f1 = int(round(t1 * 60.0))
        assert f0 >= prev_end_f and f1 > f0 and f1 < 65535
        prev_end_f = f1
        items.append([idx, f0, f1, txt, render_strip(txt)])

    coords = pack_maxrects(items, W=512, H=256, pad=2)
    all_boxes = [(0, 0, 180, 118)] + [coords[i] for i in range(len(items))]
    for i, (x1, y1, w1, h1) in enumerate(all_boxes):
        assert 0 <= x1 and 0 <= y1 and x1 + w1 <= 512 and y1 + h1 <= 256
        for x2, y2, w2, h2 in all_boxes[i + 1:]:
            assert (x1 + w1 + 1 <= x2 or x2 + w2 + 1 <= x1 or y1 + h1 + 1 <= y2 or y2 + h2 + 1 <= y1)

    packed = []
    for idx, f0, f1, txt, strip in items:
        ux, uy, sw, sh = coords[idx]
        atlas.paste(strip, (ux, uy))
        packed.append({
            "f0": f0, "f1": f1,
            "u": ux, "v": uy,
            "w": sw, "h": sh,
            "x": (400 - sw) // 2,
            "y": 234 - sh,
            "text": txt,
        })
    used_h = max(y + h for (_, y, _, h) in all_boxes)
    g1t_bytes = encode_g1t_rgba4444(atlas)
    assert len(g1t_bytes) == 262188
    open(os.path.join(out_g1t_dir, f"Sub{sid:02d}.g1t"), "wb").write(g1t_bytes)
    all_scene_cues[str(sid)] = packed
    total_cues += len(packed)
    print(f"Sub{sid:02d}.g1t: {len(packed):2d} cues packed into 512x{used_h:3d} -> {len(g1t_bytes)} bytes")

json.dump(all_scene_cues, open(os.path.join(TOOLS_DIR, "event3d_cues.json"), "w", encoding="utf-8"), indent=2)
print(f"Total cues across 10 scenes: {total_cues}")
