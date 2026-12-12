import array, json, math, os, random, sys
from pathlib import Path
try: import pygame
except ImportError: sys.exit("pygame is missing. Install it with:  pip install pygame")
SAVE = Path.home() / ".cryptoquest_save_game.json"

# ---------------------------------------------------------------- crypto
def A(s): return "".join(c for c in s.upper() if "A" <= c <= "Z")
def ch(n): return chr(65 + n % 26)
def ix(c): return ord(c) - 65
def caesar(p, k): return "".join(ch(ix(c) + k) for c in A(p))
def vig(p, key, d=1):
    key = A(key); return "".join(ch(ix(c) + d * ix(key[i % len(key)])) for i, c in enumerate(A(p)))
def pf_matrix(k):
    seen = []
    for c in (A(k) + "ABCDEFGHIKLMNOPQRSTUVWXYZ").replace("J", "I"):
        if c not in seen: seen.append(c)
    return seen
def pf_prep(p):
    p = A(p).replace("J", "I"); out = []; i = 0
    while i < len(p):
        a = p[i]; b = p[i + 1] if i + 1 < len(p) else None
        if b is None or a == b: out.append(a + "X"); i += 1
        else: out.append(a + b); i += 2
    return out
def pf(pairs, key, d):
    m = pf_matrix(key); res = []
    for x, y in pairs:
        a, b = m.index(x), m.index(y); r1, c1, r2, c2 = a // 5, a % 5, b // 5, b % 5
        if r1 == r2: res.append(m[r1*5 + (c1+d) % 5] + m[r2*5 + (c2+d) % 5])
        elif c1 == c2: res.append(m[((r1+d) % 5)*5 + c1] + m[((r2+d) % 5)*5 + c2])
        else: res.append(m[r1*5 + c2] + m[r2*5 + c1])
    return "".join(res)
def pf_enc(p, k): return pf(pf_prep(p), k, 1)
def pf_dec(t, k):
    t = A(t); return pf([t[i:i+2] for i in range(0, len(t), 2)], k, -1)
def hill(p, K):
    v = A(p); o = ""
    for i in range(0, len(v), 2):
        x, y = ix(v[i]), ix(v[i+1]); o += ch(K[0]*x + K[1]*y) + ch(K[2]*x + K[3]*y)
    return o

# ---------------------------------------------------------------- content
KH = [3, 3, 2, 5]
def D(q, a, h): return {"q": q, "a": [a], "h": h}              # typed drill
def M(q, o, a, w=""): return {"q": q, "o": o, "a": a, "w": w}  # multiple choice
AB = ["COA", "KPA", "CPA", "CCA"]
LEVELS = [
 {"n": "Classical Basics", "i": "🔑", "b":
  "Classical cryptography = early, pre-computer ciphers built on simple math and manual operations. "
  "They work on letters, and encryption and decryption use the SAME secret key (symmetric).\n\n"
  "Plaintext -> Encrypt(key) -> Ciphertext -> Decrypt(key) -> Plaintext\n\n"
  "Two families:\n • Transposition: rearranges letter positions (ABCDEF -> CEFABD)\n"
  " • Substitution: replaces letters (A->D, B->F)\n\nThe course covers Caesar, Vigenère, Playfair and Hill.",
  "d": [M("HELLO becomes OLLEH. Which type of classical cipher is this?", ["Transposition", "Substitution"], 0),
        M("A->D, B->F, C->H... letters are replaced by other letters. Which type?", ["Transposition", "Substitution"], 1),
        M("Classical ciphers encrypt and decrypt with...", ["The same secret key", "A public and a private key", "No key at all"], 0)],
  "q": [M("Which of these is NOT a classical cipher from the lectures?", ["Caesar", "Vigenère", "Playfair", "DES"], 3, "DES is a modern block cipher."),
        M("Decryption means...", ["Turning ciphertext back into plaintext using the key", "Creating the key", "Hashing the message"], 0, "Decryption reverses encryption using the key."),
        M("In symmetric classical cryptography, security depends on...", ["Key secrecy", "Algorithm secrecy only", "Message length"], 0, "Key secrecy protects the message."),
        M("Which classical cipher is based on linear algebra?", ["Caesar", "Hill", "Transposition", "Vigenère"], 1, "Hill multiplies letter vectors by a key matrix.")]},
 {"n": "Caesar & Vigenère", "i": "🏛️", "b":
  "Map letters to indexes: A=0 ... Z=25.\n\nCaesar:  C = (P + K) mod 26   and   P = (C - K + 26) mod 26\n"
  "Example: HELLO, K=3 -> H(7)+3=10=K, E->H, L->O, L->O, O->R  =>  KHOOR\n\n"
  "Vigenère (polyalphabetic): repeat the key under the plaintext, add indexes mod 26.\n"
  "TUTORIAL with key KEY: T(19)+K(10)=29 mod 26=3=D ...  =>  DYRYVGKP",
  "d": [D("Caesar-encrypt ATTACK with K = 5", caesar("ATTACK", 5), "Add 5 to each index, wrap with mod 26. A(0) -> F."),
        D("Caesar-decrypt WKLV with K = 3", caesar("WKLV", -3), "P = (C - K + 26) mod 26. W(22) - 3 = 19."),
        D("Vigenère-encrypt TUTORIAL with key KEY", vig("TUTORIAL", "KEY"), "Key repeats: KEYKEYKE. T+K = 19+10 = 29 -> 3 -> D.")],
  "q": [M("The Caesar encryption formula is...", ["C = (P + K) mod 26", "C = (P × K) mod 26", "C = (P − K) mod 25"], 0, "Shift each index by K, mod 26."),
        M("Vigenère is a...", ["Monoalphabetic cipher", "Polyalphabetic substitution cipher", "Transposition cipher"], 1, "The shift changes per letter based on the keyword."),
        M("Caesar decryption uses...", ["P = (C − K + 26) mod 26", "P = (C + K) mod 26", "P = C × K"], 0, "The +26 avoids negative numbers."),
        M("The index of letter Z is...", ["25", "26", "24"], 0, "A=0, so Z=25.")]},
 {"n": "Playfair & Hill", "i": "🧮", "b":
  "Playfair (digraph, 5x5 matrix, I/J share a cell). Key MONARCHY gives rows:\n  MONAR / CHYBD / EFGIK / LPQST / UVWXZ\n"
  "Split into pairs (insert X between equal letters, pad with X): HE LX LO\n"
  "Encrypt: same row -> shift right, same column -> shift down, else rectangle (swap columns).\n"
  "Decrypt: left / up.   HELLO -> CFSUPM\n\n"
  "Hill: split into vectors, multiply by the key matrix mod 26:  CT = K·PT mod 26\n"
  "Decrypt with PT = K⁻¹·CT mod 26. Negative result? Add 26.",
  "d": [D("Playfair-encrypt HELLO with key MONARCHY (use the X split)", pf_enc("HELLO", "MONARCHY"), "Pairs: HE LX LO. H-E form a rectangle -> C F."),
        D("Playfair-decrypt CFSUPM with key MONARCHY (keep the extra X)", pf_dec("CFSUPM", "MONARCHY"), "Same row -> LEFT, same column -> UP, else rectangle."),
        D("Hill-encrypt CASE with key matrix [[3,3],[2,5]]", hill("CASE", KH), "Vectors (2,0) and (18,4). First row: 3·2 + 3·0 = 6 -> G.")],
  "q": [M("Playfair encrypts...", ["One letter at a time", "Two letters (digraphs) at a time", "Whole words"], 1, "It is a digraph substitution cipher."),
        M("Why are I/J merged in the Playfair matrix?", ["A 5×5 grid holds only 25 letters", "J is rarely used in keys", "It makes decryption faster"], 0, "26 letters do not fit in 25 cells."),
        M("Playfair encryption, both letters in the same row:", ["Shift right", "Shift left", "Swap columns"], 0, "Right on encrypt, left on decrypt."),
        M("To decrypt a Hill cipher you need...", ["The inverse of the key matrix mod 26", "The transpose of the plaintext", "A second key"], 0, "PT = K⁻¹ · CT mod 26.")]},
 {"n": "Modern Encryption", "i": "⚙️", "b":
  "Symmetric: one shared key, fast, simple, used for bulk encryption. Confidentiality + integrity. Examples: DES, Blowfish.\n\n"
  "Block cipher: encrypts fixed-size blocks, with modes of operation (ECB, CBC, CFB, OFB, CTR).\n"
  "Stream cipher: encrypts a bit/byte at a time, suits hardware.\n\n"
  "Asymmetric: public + private key pair, slower, variable key length, used for key distribution. "
  "Provides confidentiality, integrity, authentication and NON-REPUDIATION (digital signatures).",
  "d": [M("Which one is better for bulk encryption of large files?", ["Symmetric encryption", "Asymmetric encryption"], 0),
        M("Distributing keys securely is the typical job of...", ["Symmetric encryption", "Asymmetric encryption"], 1),
        M("Which of these are block ciphers?", ["DES and Blowfish", "Caesar and Playfair", "RSA only"], 0)],
  "q": [M("A block cipher encrypts...", ["Fixed-size blocks of data", "One bit at a time only", "Only public keys"], 0, "Stream ciphers work bit or byte at a time."),
        M("Asymmetric encryption uses...", ["One shared key", "A public key and a private key", "No key"], 1, "The key pair is the defining property."),
        M("Which provides non-repudiation?", ["Digital signatures (asymmetric)", "Caesar cipher", "Block cipher modes"], 0, "Only the private-key holder could have signed."),
        M("Compared with asymmetric, symmetric algorithms are...", ["Faster and less complex", "Slower and more complex", "Always variable-key"], 0, "That is why symmetric does bulk encryption.")]},
 {"n": "DES", "i": "🔐", "b":
  "DES: 64-bit block, 56-bit effective key (8 parity bits), 16 rounds, 48-bit subkeys.\n\n"
  "Steps: key schedule (16 subkeys) -> Initial Permutation (IP) -> split L0,R0 -> 16 rounds -> swap -> IP⁻¹\n\n"
  "Round:  Li = Ri-1     Ri = Li-1 XOR f(Ri-1, Ki)\n"
  "f = expansion 32->48 bits, XOR with subkey, 8 S-boxes (6 bits -> 4 bits each), then P-box.\n"
  "After round 16 the halves are NOT swapped; R16L16 goes to IP⁻¹.",
  "d": [D("How many bits is a DES plaintext block?", "64", "It produces 64 bits of ciphertext too."),
        D("How many bits is each DES round subkey?", "48", "Compressed from the 56-bit key by permuted choice."),
        D("How many rounds does DES run?", "16", "Ki for 1 ≤ i ≤ 16.")],
  "q": [M("DES effective key length is...", ["56 bits", "64 bits", "48 bits"], 0, "8 of the 64 key bits are unused parity bits."),
        M("Each DES S-box maps...", ["6 bits to 4 bits", "4 bits to 6 bits", "32 bits to 48 bits"], 0, "48-bit input = eight 6-bit blocks -> eight 4-bit outputs."),
        M("The DES round equation is...", ["Ri = Li-1 XOR f(Ri-1, Ki)", "Ri = Li-1", "Li = Ri-1 XOR Ki"], 0, "This is the Feistel structure."),
        M("Right after round 16, DES...", ["Does not swap halves, then applies IP⁻¹ to R16L16", "Swaps halves twice", "Skips the final permutation"], 0, "Same structure decrypts with reversed subkeys.")]},
 {"n": "Attack Models", "i": "🕵️", "b":
  "An attack model states what the attacker can observe or query. Stronger access = more demanding security test.\n\n"
  "COA: ciphertext only (e.g. frequency analysis on weak substitution)\n"
  "KPA: has plaintext-ciphertext pairs (predictable headers)\n"
  "CPA: chooses plaintexts, gets ciphertexts (encryption oracle)\n"
  "CCA: submits ciphertexts to a decryption oracle\n\n"
  "Defenses: randomized encryption, sound modes of operation, modern security notions.",
  "d": [M("The attacker holds only intercepted ciphertext. Which attack?", AB, 0),
        M("The attacker knows a few plaintext-ciphertext pairs. Which attack?", AB, 1),
        M("The attacker submits chosen plaintexts to an encryption service. Which attack?", AB, 2)],
  "q": [M("Which model gives the attacker a decryption oracle?", ["CCA", "COA", "KPA"], 0, "Chosen-ciphertext attack."),
        M("Deterministic encryption is especially exposed to...", ["CPA (equal plaintexts show as equal ciphertexts)", "Nothing, it is ideal", "Only brute force"], 0, "Randomized encryption prevents this."),
        M("Letter-frequency analysis on a substitution cipher is a...", ["COA", "CCA", "CPA"], 0, "It needs only ciphertext."),
        M("Order the models from least to most attacker access:", ["COA, KPA, CPA, CCA", "CCA, CPA, KPA, COA", "KPA, COA, CCA, CPA"], 0, "A useful progression, though exact strength depends on the formal game.")]},
]
RANKS = [(0, "Script Kiddie 🐣"), (350, "Cipher Scout 🧭"), (1000, "Cryptanalyst 🔍"), (2000, "Security Guardian 🛡️"), (3000, "Crypto Master 👑")]
RIGHT = ["Purrfect! 😻", "Meow-velous! You nailed it!", "Paw-some work! 🐾", "You're the cat's whiskers!", "Claws up! Correct! 🎉"]
WRONG = ["Oh no... 😿 Don't worry, try again!", "Hiss... not quite, but I believe in you!", "Meow? So close! Try the hint 💡", "Even cats miss a jump sometimes 🐾"]


# ================================================================ GAME ENGINE
W, H = 980, 660
REP = {"⁻¹": "^-1", "·": "*", "−": "-", "×": "x", "≤": "<=", "•": "-", "→": "->", "⊕": "xor", "…": "..."}
def clean(s):
    for a, b in REP.items(): s = s.replace(a, b)
    return "".join(c for c in s if ord(c) < 0x2000).strip() if "\n" not in s else "\n".join("".join(c for c in l if ord(c) < 0x2000).rstrip() for l in s.split("\n")).strip()

BOSSES = [("Caesar Golem", (110, 165, 255), "K=3"), ("Vigenere Viper", (80, 205, 135), "KEY"), ("Playfair Phantom", (185, 135, 255), "5x5"),
          ("Block Beast", (255, 140, 115), "CBC"), ("DES Dragon", (255, 180, 65), "56b"), ("Hacker Hydra", (235, 85, 110), "CCA")]
NAMES = ["Level", "Rank"]
_f = {}
def font(sz, b=False):
    if (sz, b) not in _f: _f[(sz, b)] = pygame.font.SysFont("segoeui,helveticaneue,arial,dejavusans,liberationsans", sz, bold=b)
    return _f[(sz, b)]
def text(surf, s, sz, col, pos, b=False, anchor="topleft", shadow=False):
    f = font(sz, b); s = clean(s); img = f.render(s, True, col); r = img.get_rect(**{anchor: pos})
    if shadow: surf.blit(f.render(s, True, (10, 8, 30)), r.move(2, 3))
    surf.blit(img, r); return r
def wrap(s, sz, width, b=False):
    f = font(sz, b); out = []
    for para in clean(s).split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w) if cur else w
            if f.size(t)[0] <= width: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out
def rr(surf, col, rect, r=14, bw=0, bc=None):
    pygame.draw.rect(surf, col, rect, border_radius=r)
    if bw: pygame.draw.rect(surf, bc, rect, bw, border_radius=r)
def star(surf, cx, cy, r, col, ang=0):
    pts = [(cx + (r if i % 2 == 0 else r * .45) * math.sin(ang + i * math.pi / 5), cy - (r if i % 2 == 0 else r * .45) * math.cos(ang + i * math.pi / 5)) for i in range(10)]
    pygame.draw.polygon(surf, col, pts)
def heart(surf, cx, cy, r, col):
    pygame.draw.circle(surf, col, (cx - r // 2, cy - r // 4), r // 2 + 1); pygame.draw.circle(surf, col, (cx + r // 2, cy - r // 4), r // 2 + 1)
    pygame.draw.polygon(surf, col, [(cx - r, cy - r // 6), (cx + r, cy - r // 6), (cx, cy + r)])
def fit(s, w, sizes=(18, 16, 14, 12), b=True):
    for z in sizes:
        if font(z, b).size(clean(s))[0] <= w: return z
    return sizes[-1]

# ---- sound (generated, no files needed)
SND = {}
def jingle(notes, ms=95, vol=.28):
    buf = array.array("h")
    for f in notes:
        n = int(22050 * ms / 1000)
        for i in range(n): buf.append(int(vol * 32767 * (1 - i / n) * math.sin(2 * math.pi * f * i / 22050) * (1 if f else 0)))
    return pygame.mixer.Sound(buffer=buf.tobytes())
def init_sound():
    try:
        SND.update(ok=jingle([523, 659, 784]), bad=jingle([196, 147], 160), hit=jingle([330, 220, 110], 60), win=jingle([523, 659, 784, 1047, 784, 1047], 120),
                   lose=jingle([392, 330, 262, 196], 190), click=jingle([660], 40), tick=jingle([880], 30))
    except Exception: pass
def play(n):
    try: SND[n].play()
    except Exception: pass

# ---- characters
def draw_cat(surf, ox, oy, mood, t, s=1.0):
    O, O2, PK, DK, ST = (255, 179, 92), (255, 217, 160), (255, 158, 181), (43, 34, 80), (230, 154, 69)
    P = lambda dx, dy: (ox + dx * s, oy + dy * s)
    def ell(cx, cy, rx, ry, col): pygame.draw.ellipse(surf, col, (ox + (cx - rx) * s, oy + (cy - ry) * s, 2 * rx * s, 2 * ry * s))
    happy = mood in ("happy", "cheer"); wag = math.sin(t * (9 if happy else 2.5)) * 18
    p = [P(50, 90), P(100, 70), P(105 + wag, 20), P(88 + wag, -8)]
    for i in range(17):
        u = i / 16; k = [(1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3]
        pygame.draw.circle(surf, O, (int(sum(a * q[0] for a, q in zip(k, p))), int(sum(a * q[1] for a, q in zip(k, p)))), max(2, int(8 * s)))
    ell(0, 60, 58, 55, O); ell(0, 72, 32, 42, O2)
    for dx in (-34, 34): ell(dx, 112, 20, 12, O2)
    for sg in (-1, 1):
        pygame.draw.polygon(surf, O, [P(sg * 68, -22), P(sg * 62, -95), P(sg * 18, -62)]); pygame.draw.polygon(surf, PK, [P(sg * 58, -32), P(sg * 56, -78), P(sg * 28, -58)])
    ell(0, -25, 80, 60, O)
    for dx in (-14, 0, 14): pygame.draw.line(surf, ST, P(dx, -84), P(dx, -66), max(2, int(4 * s)))
    bl = pygame.Surface((int(34 * s), int(18 * s)), pygame.SRCALPHA); pygame.draw.ellipse(bl, (255, 120, 150, 110), bl.get_rect())
    for sg in (-1, 1):
        ex, ey = sg * 34, -28; lw = max(2, int(4 * s))
        if happy: pygame.draw.arc(surf, DK, (ox + (ex - 14) * s, oy + (ey - 10) * s, 28 * s, 28 * s), 0, math.pi, lw)
        elif mood == "sad":
            ell(ex, ey, 11, 13, DK); ell(ex - 3, ey - 5, 3, 3, (255, 255, 255))
            pygame.draw.line(surf, DK, P(ex - sg * 14, ey - 22 + (6 if sg == -1 else 0)), P(ex + sg * 14, ey - 22 + (0 if sg == -1 else 6)), lw)
            pygame.draw.circle(surf, (110, 198, 255), P(ex, ey + 16 + (t * 30) % 16), max(2, int(4 * s)))
        else:
            up = -4 if mood == "think" else 0; ell(ex, ey, 12, 14, DK); ell(ex - 3 + up, ey - 5 + up, 4, 4, (255, 255, 255))
        surf.blit(bl, P(sg * 54 - 17, 0))
        for k in (-1, 0, 1): pygame.draw.line(surf, (255, 242, 221), P(sg * 28, 4 + k * 4), P(sg * 92, k * 14 - 2), 2)
    pygame.draw.polygon(surf, PK, [P(-7, -6), P(7, -6), P(0, 3)])
    if happy: pygame.draw.ellipse(surf, (192, 57, 79), (ox - 14 * s, oy + 3 * s, 28 * s, 22 * s)); pygame.draw.ellipse(surf, DK, (ox - 14 * s, oy + 3 * s, 28 * s, 22 * s), 2)
    elif mood == "sad": pygame.draw.arc(surf, DK, (ox - 14 * s, oy + 12 * s, 28 * s, 20 * s), 0, math.pi, 3)
    else:
        pygame.draw.arc(surf, DK, (ox - 14 * s, oy - 4 * s, 14 * s, 16 * s), math.pi, 2 * math.pi, 3); pygame.draw.arc(surf, DK, (ox, oy - 4 * s, 14 * s, 16 * s), math.pi, 2 * math.pi, 3)
    if mood == "think": text(surf, "?", int(40 * s), (255, 255, 255), P(95, -105), True, "center", True)
    if mood == "cheer":
        for k in range(6): a = t * 2.5 + k * 1.05; star(surf, ox + math.cos(a) * 125 * s, oy - 40 * s + math.sin(a) * 65 * s, 11 * s, (255, 224, 102), a)

def draw_boss(surf, cx, cy, spec, t, flash=0, lunge=0, dead=0, hp=1.0):
    name, col, sym = spec; B = pygame.Surface((360, 360), pygame.SRCALPHA); wob = math.sin(t * 3) * 5
    dark = tuple(int(v * .55) for v in col); lite = tuple(min(255, int(v * 1.15) + 25) for v in col)
    for sg in (-1, 1):
        pygame.draw.polygon(B, dark, [(180 + sg * 62, 100), (180 + sg * 100, 28 + wob), (180 + sg * 22, 82)])
        pygame.draw.circle(B, col, (180 + sg * 122, int(205 + math.sin(t * 4 + sg) * 9)), 27)
    pygame.draw.ellipse(B, col, (65, 65, 230, 235)); pygame.draw.ellipse(B, lite, (105, 165, 150, 115))
    for sg in (-1, 1):
        ex = 180 + sg * 44; pygame.draw.circle(B, (255, 255, 255), (ex, 160), 29); pygame.draw.circle(B, (30, 20, 50), (ex - 9, 162), 13)
        pygame.draw.line(B, dark, (180 + sg * 76, 118), (180 + sg * 16, 140), 7)
    pygame.draw.ellipse(B, (60, 20, 40), (135, 200, 90, 40))
    for i in range(5): pygame.draw.polygon(B, (255, 255, 255), [(140 + i * 18, 203), (158 + i * 18, 203), (149 + i * 18, 219)])
    text(B, sym, 30, dark, (180, 272), True, "center")
    if hp < .4: pygame.draw.lines(B, dark, False, [(120, 90), (140, 115), (128, 130), (150, 150)], 4)
    if flash > 0: B.fill((150, 150, 150, 0), special_flags=pygame.BLEND_RGB_ADD)
    if dead > 0:
        z = int(360 * (1 - .45 * dead)); B = pygame.transform.smoothscale(B, (z, z)); B.set_alpha(int(255 * (1 - dead)))
    surf.blit(B, B.get_rect(center=(cx + lunge, cy + wob)))

class Game:
    def __init__(s, screen):
        s.screen, s.cv = screen, pygame.Surface((W, H)); s.xp, s.stars = 0, {}
        try:
            d = json.loads(SAVE.read_text()); s.xp = int(d.get("xp", 0)); s.stars = {int(k): int(v) for k, v in d.get("stars", {}).items()}
        except Exception: pass
        s.scene, s.t, s.sel, s.parts, s.floats, s.shake = "title", 0.0, 0, [], [], 0.0
        s.mood, s.mt, s.say = "idle", 0.0, "Meow! I'm Byte. Ready to break some codes?"
        s.catx = 0.0; s.bgs = {}; s.stars_bg = [(random.random() * W, random.random() * 400, random.random() * 3) for _ in range(70)]
    # ---- helpers
    def save(s):
        try: SAVE.write_text(json.dumps({"xp": s.xp, "stars": s.stars}))
        except Exception: pass
    def rank(s):
        i = max(k for k, (x, _) in enumerate(RANKS) if s.xp >= x); nxt = RANKS[i + 1][0] if i + 1 < len(RANKS) else None
        return clean(RANKS[i][1]), RANKS[i][0], nxt
    def unlocked(s, k): return k == 0 or (k - 1) in s.stars
    def feel(s, mood, say=None, secs=2.6):
        s.mood, s.mt = mood, secs
        if say: s.say = say
    def burst(s, x, y, col, n=24, spd=260):
        for _ in range(n):
            a = random.random() * 6.283; v = random.random() * spd + 40
            s.parts.append([x, y, math.cos(a) * v, math.sin(a) * v - 80, random.random() * .6 + .4, col, random.random() * 5 + 3])
    def pop(s, txt, x, y, col=(255, 224, 102), sz=30): s.floats.append([txt, x, y, 1.2, col, sz])
    # ---- battle flow
    def start_battle(s, k):
        s.lv = k; s.qs = LEVELS[k]["d"] + LEVELS[k]["q"]; s.qi = 0; s.hearts = 3; s.hints = 3; s.combo = 0; s.gained = 0
        s.bhp = s.btgt = 1.0; s.flash = s.lunge = s.dead = 0.0; s.scene = "battle"; s.load_q()
        s.feel("happy", f"{BOSSES[k][0]} appears! Answer fast and we'll win!", 3)
    def load_q(s):
        it = s.qs[s.qi]; s.it = it; s.ord = random.sample(range(len(it["o"])), len(it["o"])) if "o" in it else []
        s.off, s.tries, s.hinted, s.typed = [], 0, 0, ""; s.state = "ask"; s.tmax = s.tleft = 45.0 if "o" not in it else 25.0; s.at = 0.0; s.note = ""
        s.feel("think", None, 1.5)
    def check(s, ok, k=None):
        it = s.it
        if ok:
            drill = s.qi < len(LEVELS[s.lv]["d"]); g = 25 if drill else 40; first = not s.hinted and not s.tries
            s.combo = s.combo + 1 if first else 0; b = 50 if first else 0; cb = min(40, 5 * (s.combo - 1)) if s.combo > 1 else 0; sp = 10 if s.tleft > s.tmax / 2 else 0
            tot = g + b + cb + sp; s.xp += tot; s.gained += tot; s.save(); s.state, s.at, s.hitdone = "hit", 0.0, False
            s.note = f"+{tot} XP" + (" (first try!)" if b else "") + (f"  combo x{s.combo}" if cb else "") + (" speed!" if sp else "")
            s.feel("cheer" if b else "happy", random.choice(RIGHT) + (" " + it["w"] if it.get("w") else ""), 30); play("ok")
        else:
            s.tries += 1; s.hearts -= 1; s.combo = 0; s.state, s.at, s.hitdone = "miss", 0.0, False
            if k is not None: s.off.append(k)
            s.feel("sad", random.choice(WRONG) if s.hearts > 0 else "My hearts are gone... let's try again together!", 30); play("bad")
    def submit(s):
        v = "".join(c for c in s.typed.upper() if c.isalnum())
        s.check(any(v == "".join(c for c in a.upper() if c.isalnum()) for a in s.it["a"]))
    def use_hint(s):
        if s.state != "ask" or s.hints <= 0: return
        s.hints -= 1; s.hinted = 1; play("click"); it = s.it
        if "o" in it:
            w = [k for k in range(len(it["o"])) if k != it["a"] and k not in s.off]
            if len(w) > 1: s.off.append(w[0])
            s.feel("think", "Psst! I crossed out one wrong answer.", 4)
        else: s.feel("think", "Clue: " + it["h"], 8)
    def opt_rects(s): return [pygame.Rect(20 + (i % 2) * 478, 552 + (i // 2) * 50, 462, 44) for i in range(len(s.ord))]
    def hint_rect(s): return pygame.Rect(840, 486, 120, 34)

    # ---- events
    def event(s, e):
        key = e.key if e.type == pygame.KEYDOWN else None; click = e.pos if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 else None
        enter = key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE) or click is not None
        if s.scene == "title":
            if key == pygame.K_DELETE: s.xp, s.stars = 0, {}; s.save(); s.feel("happy", "Fresh start! Let's go again!")
            elif enter: s.scene = "map"; s.sel = next((k for k in range(6) if s.unlocked(k) and k not in s.stars), 5); s.catx = s.node(s.sel)[0]; play("click"); s.feel("happy", "Pick your next battle!")
        elif s.scene == "map":
            if key == pygame.K_ESCAPE: s.scene = "title"
            if key in (pygame.K_LEFT, pygame.K_a): s.sel = max(0, s.sel - 1); play("click")
            if key in (pygame.K_RIGHT, pygame.K_d): s.sel = min(5, s.sel + 1); play("click")
            if click:
                for k in range(6):
                    nx, ny = s.node(k)
                    if (click[0] - nx) ** 2 + (click[1] - ny) ** 2 < 42 ** 2: s.sel = k if k != s.sel else s.sel; enter = True if k == s.sel else False; break
                else: enter = False
            if enter:
                if s.unlocked(s.sel): s.scene = "brief"; play("click"); s.feel("happy", "Read the briefing, then let's fight!", 5)
                else: play("bad"); s.feel("sad", "Locked! Beat the previous boss first.", 3)
        elif s.scene == "brief":
            if key == pygame.K_ESCAPE: s.scene = "map"
            elif enter: s.start_battle(s.sel)
        elif s.scene == "battle":
            if key == pygame.K_ESCAPE: s.scene = "map"; s.feel("idle", "Back to the map!"); return
            if s.state == "solved" and enter: s.qi += 1; s.load_q(); return
            if s.state != "ask": return
            if click and s.hint_rect().collidepoint(click): s.use_hint(); return
            if key == pygame.K_TAB or key == pygame.K_h and "o" in s.it: s.use_hint(); return
            if "o" in s.it:
                pick = None
                if key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4) and key - pygame.K_1 < len(s.ord): pick = s.ord[key - pygame.K_1]
                if click:
                    for i, r in enumerate(s.opt_rects()):
                        if r.collidepoint(click): pick = s.ord[i]
                if pick is not None and pick not in s.off: s.check(pick == s.it["a"], None if pick == s.it["a"] else pick)
            elif key == pygame.K_BACKSPACE: s.typed = s.typed[:-1]
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER): s.submit() if s.typed else None
            elif key == pygame.K_TAB: s.use_hint()
            elif e.type == pygame.KEYDOWN and e.unicode and e.unicode.isprintable() and len(s.typed) < 24: s.typed += e.unicode.upper()
        elif s.scene in ("win", "lose") and s.bt > .8 and enter:
            if s.scene == "lose": s.start_battle(s.lv)
            else: s.scene = "map"; s.sel = min(5, s.lv + 1) if s.lv + 1 < 6 else s.lv; s.feel("happy", "On to the next challenge!")

    # ---- update
    def node(s, k): return [(120, 430), (270, 320), (430, 430), (590, 310), (750, 420), (860, 290)][k]
    def update(s, dt):
        s.t += dt; s.shake = max(0, s.shake - dt * 30); s.mt -= dt
        if s.mt <= 0 and s.mood != "idle" and not (s.scene in ("win", "lose") or s.state_is("solved")): s.mood = "idle"
        for p in s.parts: p[0] += p[2] * dt; p[1] += p[3] * dt; p[3] += 520 * dt; p[4] -= dt
        s.parts = [p for p in s.parts if p[4] > 0]
        for f in s.floats: f[2] -= 55 * dt; f[3] -= dt
        s.floats = [f for f in s.floats if f[3] > 0]
        if s.scene == "map": s.catx += (s.node(s.sel)[0] - s.catx) * min(1, dt * 8)
        if s.scene in ("win", "lose"):
            s.bt += dt
            if s.scene == "win" and random.random() < .5: s.parts.append([random.random() * W, -10, random.uniform(-40, 40), 60, 4, random.choice([(255, 224, 102), (255, 120, 160), (120, 200, 255), (140, 255, 170)]), 6])
        if s.scene != "battle": return
        s.flash = max(0, s.flash - dt); s.lunge *= .85; s.bhp += (s.btgt - s.bhp) * min(1, dt * 6)
        if s.state == "ask":
            s.tleft -= dt
            if s.tleft <= 0: s.tleft = s.tmax; s.check(False)
        elif s.state == "hit":
            s.at += dt
            if s.at > .35 and not s.hitdone:
                s.hitdone = True; s.btgt = max(0, s.btgt - 1 / len(s.qs)); s.flash = .25; s.shake = 8; play("hit"); s.burst(720, 300, BOSSES[s.lv][1], 30); s.pop(s.note, 720, 230)
            if s.at > .95: s.state = "dying" if s.qi == len(s.qs) - 1 else "solved"; s.at = 0
        elif s.state == "miss":
            s.at += dt
            if s.at > .25 and not s.hitdone:
                s.hitdone = True; s.lunge = -330; s.shake = 12; s.burst(230, 340, (255, 90, 120), 26); s.pop("-1 heart", 200, 60, (255, 107, 129), 34)
            if s.at > .9:
                if s.hearts <= 0: s.scene, s.bt = "lose", 0.0; play("lose"); s.feel("sad", "Shields down... but we can try again!", 99)
                else: s.state = "ask"
        elif s.state == "dying":
            s.at += dt; s.dead = min(1, s.at / 1.2)
            if int(s.at * 20) % 4 == 0: s.burst(720 + random.uniform(-60, 60), 300 + random.uniform(-60, 60), BOSSES[s.lv][1], 4)
            if s.at > 1.4:
                st = {3: 3, 2: 2}.get(s.hearts, 1); s.stars[s.lv] = max(s.stars.get(s.lv, 0), st); s.last = st; s.save()
                s.scene, s.bt = "win", 0.0; play("win"); s.feel("cheer", "BOSS DEFEATED! I'm so proud of you!", 99)

    def state_is(s, n): return s.scene == "battle" and getattr(s, "state", "") == n

    # ---- drawing
    def bg(s, k):
        if k not in s.bgs:
            c = BOSSES[k][1] if k is not None else (90, 80, 200); surf = pygame.Surface((W, H))
            for y in range(H): u = y / H; surf.fill((int(14 + c[0] * .22 * u), int(12 + c[1] * .22 * u), int(38 + c[2] * .25 * u)), (0, y, W, 1))
            s.bgs[k] = surf
        s.cv.blit(s.bgs[k], (0, 0))
        for x, y, ph in s.stars_bg: pygame.draw.circle(s.cv, (255, 255, 255), (int(x), int(y)), 1 + int((math.sin(s.t * 2 + ph * 5) + 1) > 1.4))
    def bubble(s, rect, txt, tail):
        lines = wrap(txt, 16, rect.w - 24, True)[:6]; rect = pygame.Rect(rect.x, tail[1] - 24 - (len(lines) * 21 + 20), rect.w, len(lines) * 21 + 20)
        rr(s.cv, (255, 255, 255), rect, 16, 3, (124, 108, 255)); pygame.draw.polygon(s.cv, (255, 255, 255), [(tail[0] - 14, rect.bottom - 2), (tail[0] + 14, rect.bottom - 2), tail])
        pygame.draw.lines(s.cv, (124, 108, 255), False, [(tail[0] - 14, rect.bottom - 2), tail, (tail[0] + 14, rect.bottom - 2)], 3)
        y = rect.y + 10
        for ln in lines: text(s.cv, ln, 16, (43, 34, 80), (rect.x + 12, y), True); y += 21
    def hud(s):
        rn, cur, nxt = s.rank(); rr(s.cv, (24, 26, 60), (0, 0, W, 50), 0)
        text(s.cv, rn, 18, (255, 224, 102), (16, 13), True); text(s.cv, f"{s.xp} XP", 18, (240, 240, 255), (230, 13), True)
        bw = 220; pygame.draw.rect(s.cv, (60, 64, 110), (330, 19, bw, 12), border_radius=6)
        pygame.draw.rect(s.cv, (61, 220, 151), (330, 19, bw * (1 if nxt is None else (s.xp - cur) / (nxt - cur)), 12), border_radius=6)
        text(s.cv, f"Cleared {len(s.stars)}/6", 16, (169, 174, 214), (570, 15), True)
    def draw(s):
        sc = s.scene; cv = s.cv
        if sc == "title": s.draw_title()
        elif sc == "map": s.draw_map()
        elif sc == "brief": s.draw_brief()
        else: s.draw_battle()
        ox, oy = (random.uniform(-s.shake, s.shake), random.uniform(-s.shake, s.shake)) if s.shake > .5 else (0, 0)
        s.screen.fill((0, 0, 0)); s.screen.blit(cv, (ox, oy))
    def fx(s):
        for x, y, vx, vy, life, col, sz in s.parts: pygame.draw.circle(s.cv, col, (int(x), int(y)), max(1, int(sz * min(1, life * 2))))
        for t_, x, y, life, col, sz in s.floats: text(s.cv, t_, sz, col, (x, y), True, "center", True)
    def draw_title(s):
        s.bg(None); cv = s.cv
        text(cv, "CRYPTOQUEST", 92, (255, 224, 102), (W // 2, 120 + math.sin(s.t * 2) * 8), True, "center", True)
        text(cv, "SC 202  CRYPTOGRAPHY  -  Horus University", 22, (200, 205, 255), (W // 2, 190), True, "center")
        draw_cat(cv, W // 2, 380, "happy" if int(s.t) % 4 < 2 else "idle", s.t, 1.4)
        s.bubble(pygame.Rect(W // 2 + 150, 230, 300, 100), "Hi! I'm Byte! Fight the cipher bosses with me!", (W // 2 + 170, 345))
        if int(s.t * 2) % 2 == 0: text(cv, "Press ENTER or click to start", 26, (255, 255, 255), (W // 2, 600), True, "center", True)
        text(cv, "DELETE = reset progress", 13, (130, 135, 180), (W - 10, H - 20), False, "topright")
    def draw_map(s):
        s.bg(None); cv = s.cv; s.hud(); text(cv, "WORLD MAP", 38, (255, 224, 102), (W // 2, 90), True, "center", True)
        for k in range(5):
            a, b = s.node(k), s.node(k + 1); col = (255, 209, 102) if k in s.stars else (90, 96, 150)
            n = 14
            for i in range(n + 1): u = i / n; pygame.draw.circle(cv, col, (int(a[0] + (b[0] - a[0]) * u), int(a[1] + (b[1] - a[1]) * u)), 5)
        for k in range(6):
            x, y = s.node(k); sel = k == s.sel; open_ = s.unlocked(k); r = 38 + (4 * math.sin(s.t * 6) if sel else 0)
            col = (255, 209, 102) if k in s.stars else ((124, 108, 255) if open_ else (70, 74, 110))
            pygame.draw.circle(cv, (255, 255, 255) if sel else (20, 20, 50), (x, y), int(r) + 4); pygame.draw.circle(cv, col, (x, y), int(r))
            if open_: text(cv, str(k + 1), 34, (30, 20, 60), (x, y), True, "center")
            else: rr(cv, (150, 155, 190), (x - 13, y - 4, 26, 20), 4); pygame.draw.arc(cv, (150, 155, 190), (x - 10, y - 20, 20, 24), 0, math.pi, 4)
            for j in range(3): star(cv, x - 22 + j * 22, y + 62, 9, (255, 209, 102) if j < s.stars.get(k, 0) else (70, 74, 110))
        draw_cat(cv, s.catx, s.node(s.sel)[1] - 110 + math.sin(s.t * 5) * 6, s.mood, s.t, .38)
        rr(cv, (24, 26, 60), (30, 535, W - 60, 100), 16, 2, (124, 108, 255)); b = BOSSES[s.sel]; l = LEVELS[s.sel]
        text(cv, f"Level {s.sel + 1}: {l['n']}", 28, (255, 255, 255), (50, 548), True); text(cv, f"Boss: {b[0]}", 20, b[1], (50, 590), True)
        text(cv, "ENTER = play   |   LEFT/RIGHT = choose" if s.unlocked(s.sel) else "LOCKED - beat the previous boss first", 18, (169, 174, 214), (W - 50, 595), True, "topright")
        s.bubble(pygame.Rect(30, 70, 300, 70), s.say, (150, 170)) if s.say and s.mt > 0 else None; s.fx()
    def draw_brief(s):
        k = s.sel; s.bg(k); cv = s.cv; l = LEVELS[k]; b = BOSSES[k]
        text(cv, f"Level {k + 1}: {l['n']}", 40, (255, 224, 102), (40, 24), True, shadow=True); text(cv, "MISSION BRIEFING", 18, (169, 174, 214), (42, 76), True)
        rr(cv, (24, 26, 60), (30, 104, 610, 500), 18, 2, (124, 108, 255)); y = 120
        for ln in wrap(l["b"], 18, 575)[:19]: text(cv, ln, 18, (240, 240, 255), (50, y)); y += 25
        draw_boss(cv, 810, 270, b, s.t); text(cv, b[0], 26, b[1], (810, 410), True, "center", True)
        draw_cat(cv, 810, 500, "idle", s.t, .5); text(cv, "ENTER = start the boss fight    ESC = back", 20, (255, 255, 255), (W // 2, 630), True, "center", True)
    def draw_battle(s):
        k = s.lv; s.bg(k); cv = s.cv; b = BOSSES[k]
        pygame.draw.ellipse(cv, (10, 8, 30), (590, 400, 260, 40)); pygame.draw.ellipse(cv, (10, 8, 30), (80, 430, 250, 34))
        draw_boss(cv, 720, 295, b, s.t, s.flash, s.lunge, s.dead, s.bhp)
        cx = 200 + (math.sin(s.at * 9) * 4 if s.state == "miss" else 0); jump = -abs(math.sin(s.t * 6)) * 14 if s.mood in ("happy", "cheer") else 0
        if s.scene == "battle": draw_cat(cv, cx, 335 + jump, s.mood, s.t, .85)
        if s.state == "hit" and s.at < .35:
            u = s.at / .35; px = 280 + (700 - 280) * u; py = 300 - math.sin(u * math.pi) * 60 - 0
            star(cv, px, py, 22, (255, 224, 102), s.t * 12); s.burst(px, py, (255, 224, 102), 1, 40)
        s.hud(); text(cv, b[0], 22, b[1], (720, 60), True, "center", True)
        pygame.draw.rect(cv, (60, 20, 40), (500, 90, 440, 20), border_radius=10); pygame.draw.rect(cv, (255, 90, 110), (500, 90, 440 * max(0, s.bhp), 20), border_radius=10)
        text(cv, "BOSS HP", 14, (255, 255, 255), (506, 92), True)
        for i in range(3): heart(cv, 30 + i * 36, 90, 13, (255, 90, 120) if i < s.hearts else (70, 60, 90))
        text(cv, f"Combo x{s.combo}" if s.combo > 1 else "", 24, (255, 170, 60), (140, 74), True, shadow=True)
        s.bubble(pygame.Rect(24, 112, 350, 128), s.say, (170, 270)) if s.scene == "battle" and s.mt > 0 or s.state_is("solved") else None
        rr(cv, (22, 24, 56), (10, 470, 960, 184), 18, 2, (124, 108, 255)); it = s.it; frac = max(0, s.tleft / s.tmax)
        pygame.draw.rect(cv, (50, 54, 100), (20, 478, 800, 8), border_radius=4); pygame.draw.rect(cv, (61, 220, 151) if frac > .35 else (255, 107, 129), (20, 478, 800 * frac, 8), border_radius=4)
        dr = s.qi < len(LEVELS[k]["d"]); text(cv, f"{'FIELD DRILL' if dr else 'BOSS QUIZ'}  {s.qi + 1}/{len(s.qs)}", 13, (169, 174, 214), (20, 492), True)
        y = 510
        for ln in wrap(it["q"], 21, 930, True)[:2]: text(cv, ln, 21, (255, 255, 255), (20, y), True); y += 27
        hr = s.hint_rect(); rr(cv, (58, 63, 107) if s.hints and s.state == "ask" else (40, 42, 70), hr, 10); text(cv, f"Hint ({s.hints})", 16, (255, 224, 102), hr.center, True, "center")
        if s.state == "solved" or (s.state == "hit" and False):
            text(cv, "Correct!  " + s.note, 20, (61, 220, 151), (20, 575), True); 
            if int(s.t * 3) % 2: text(cv, "ENTER / click = next >", 22, (255, 255, 255), (W - 30, 610), True, "bottomright")
        elif "o" in it:
            for i, r in enumerate(s.opt_rects()):
                kk = s.ord[i]; off = kk in s.off; right = s.state in ("hit", "dying") and kk == it["a"]
                rr(cv, (61, 160, 110) if right else ((45, 47, 78) if off else (84, 72, 190)), r, 10, 0)
                lab = f"{i + 1}   {it['o'][kk]}"; text(cv, lab, fit(lab, r.w - 24), (140, 145, 180) if off else (255, 255, 255), (r.x + 14, r.centery), True, "midleft")
        else:
            rr(cv, (36, 38, 76), (20, 556, 640, 50), 12, 2, (124, 108, 255)); text(cv, s.typed + ("|" if int(s.t * 2) % 2 else ""), 28, (255, 255, 255), (36, 565), True)
            text(cv, "Type your answer, then press ENTER", 16, (169, 174, 214), (20, 612), True)
        s.fx()
        if s.scene in ("win", "lose"): s.draw_end()
    def draw_end(s):
        cv = s.cv; ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((10, 8, 30, 200)); cv.blit(ov, (0, 0)); win = s.scene == "win"
        text(cv, "BOSS DEFEATED!" if win else "SHIELDS DOWN", 72, (255, 224, 102) if win else (255, 107, 129), (W // 2, 110), True, "center", True)
        draw_cat(cv, 150, 410 + (-abs(math.sin(s.t * 6)) * 16 if win else 0), "cheer" if win else "sad", s.t, .95)
        if win:
            for j in range(3):
                u = min(1, max(0, s.bt * 2 - j * .6)); star(cv, W // 2 + (j - 1) * 110, 250, 46 * u + 4, (255, 209, 102) if j < s.last else (70, 74, 110), math.sin(s.t * 4 + j) * .2)
            text(cv, f"XP earned this battle: +{s.gained}", 30, (255, 255, 255), (W // 2, 340), True, "center"); text(cv, f"Total {s.xp} XP   -   {s.rank()[0]}", 26, (61, 220, 151), (W // 2, 385), True, "center")
        else: text(cv, "Review the briefing and try again. XP is kept!", 26, (255, 255, 255), (W // 2, 290), True, "center")
        if s.bt > .8 and int(s.t * 2) % 2 == 0: text(cv, "ENTER = " + ("continue" if win else "retry the boss"), 28, (255, 255, 255), (W // 2, 560), True, "center", True)
        s.fx()

def main():
    pygame.mixer.pre_init(22050, -16, 1, 512); pygame.init(); pygame.display.set_caption("CryptoQuest - SC 202")
    screen = pygame.display.set_mode((W, H)); init_sound(); g = Game(screen); clock = pygame.time.Clock()
    while True:
        dt = min(clock.tick(60) / 1000, .05)
        for e in pygame.event.get():
            if e.type == pygame.QUIT: g.save(); pygame.quit(); return
            if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN): g.event(e)
        g.update(dt); g.draw(); pygame.display.flip()

if __name__ == "__main__":
    main()