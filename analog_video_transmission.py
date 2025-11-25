# HOW TO START PROGRAM?
# Examples:
# python .\analog_video_transmission.py descramble output.png output_restored.jpg --grid 12 16 --seed 44257
# python analog_video_transmission.py scramble input.jpg output.png --grid 12 16 --seed 44257

import argparse
from PIL import Image
import numpy as np
import sys
from termcolor import colored
from colorama import init

init()  # enable ANSI colors on Windows

class LFSR:
    """
    Простий LFSR генератор бітів/слів.
    state: початковий стан як int (не нуль)
    taps: список позицій (0-based, від младшого біта=0) що використовуються для XOR feedback
    width: довжина регістру в бітах (визначається по max(taps)+1 або задана)
    """
    def __init__(self, seed: int, taps, width=None):
        if seed <= 0:
            raise ValueError("Seed must be positive nonzero integer")
        self.state = seed
        self.taps = sorted(taps)
        self.width = width if width is not None else max(self.taps) + 1
        if self.state >= (1 << self.width):
            # обрізаємо або розширюємо seed у вказану довжину
            self.state = self.state & ((1 << self.width) - 1)
            if self.state == 0:
                # якщо стало нулем — встановити 1
                self.state = 1

    def next_bit(self):
        # XOR битів у позиціях taps
        xor = 0
        for t in self.taps:
            xor ^= (self.state >> t) & 1
        out = self.state & 1
        # зсув вправо, вставити xor у найстарший біт
        self.state = (self.state >> 1) | (xor << (self.width - 1))
        return out

    def next_uint32(self):
        # згенерувати 32-бітне випадкове число
        v = 0
        for i in range(32):
            v = (v << 1) | self.next_bit()
        return v

def build_permutation(num_items, lfsr: LFSR):
    """
    Побудова перестановки довжини num_items, використовуючи LFSR-генератор.
    Метод: генеруємо для кожного індексу 32-бітний ключ і робимо argsort по ключах.
    Це дає детерміністичну перестановку залежно від seed/taps.
    """
    keys = np.empty(num_items, dtype=np.uint64)
    for i in range(num_items):
        keys[i] = lfsr.next_uint32()
    perm = np.argsort(keys, kind='mergesort')  # stable sort
    return perm.astype(np.int64)

def scramble_image(img: Image.Image, grid_rows: int, grid_cols: int, perm):
    """
    Розбиває зображення на grid_rows x grid_cols блоків (можуть бути не однакові по пікселях
    якщо розміри не кратні — останні блоки меншого розміру), переставляє блоки згідно perm.
    perm - масив довжини grid_rows*grid_cols, де perm[i] = j означає, що блок i (по порядку
    row-major) стає на позицію perm[i] (тобто нова позиція).
    """
    w, h = img.size
    arr = np.array(img)
    # compute block sizes (можна робити рівномірно — розподілимо залишок справа/знизу)
    base_w = w // grid_cols
    base_h = h // grid_rows
    widths = [base_w] * grid_cols
    heights = [base_h] * grid_rows
    # додати залишок пікселів до останнього стовпця/рядка
    widths[-1] += w - base_w * grid_cols
    heights[-1] += h - base_h * grid_rows

    # зборка координат початку для кожного блоку
    x_starts = [sum(widths[:i]) for i in range(grid_cols)]
    y_starts = [sum(heights[:i]) for i in range(grid_rows)]

    # витягнути блоки у список
    blocks = []
    for ry in range(grid_rows):
        for cx in range(grid_cols):
            x0 = x_starts[cx]
            y0 = y_starts[ry]
            x1 = x0 + widths[cx]
            y1 = y0 + heights[ry]
            blk = arr[y0:y1, x0:x1].copy()
            blocks.append(blk)

    # створити порожній масив для вихідного зображення
    out = np.zeros_like(arr)

    # помістити блоки у нові позиції: block i -> position perm[i]
    # позиція index -> (row, col)
    for i, blk in enumerate(blocks):
        target = int(perm[i])
        tr = target // grid_cols
        tc = target % grid_cols
        x0 = x_starts[tc]
        y0 = y_starts[tr]
        h_blk, w_blk = blk.shape[0], blk.shape[1]
        out[y0:y0+h_blk, x0:x0+w_blk] = blk

    out_img = Image.fromarray(out)
    return out_img

def inverse_permutation(perm):
    inv = np.empty_like(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv

def process_file(in_path, out_path, mode, grid_rows, grid_cols, seed, taps, width=None):
    img = Image.open(in_path).convert('RGB')  # підтримуємо RGB; ч/б теж працюватиме
    num_blocks = grid_rows * grid_cols
    lfsr = LFSR(seed=seed, taps=taps, width=width)
    perm = build_permutation(num_blocks, lfsr)

    if mode == 'scramble':
        out_img = scramble_image(img, grid_rows, grid_cols, perm)
    else:
        # для дескремблу: побудувати інверсну перестановку і застосувати її
        inv = inverse_permutation(perm)
        out_img = scramble_image(img, grid_rows, grid_cols, inv)

    out_img.save(out_path)
    print(colored(f"{mode} done. Saved -> {out_path}", "green"))

def parse_taps(s):
    # рядок типу "0,2,3" -> [0,2,3]
    parts = [p.strip() for p in s.split(',') if p.strip()!='']
    return [int(p) for p in parts]

def main():
    parser = argparse.ArgumentParser(description="LFSR block-scrambler for images")
    parser.add_argument('mode', choices=['scramble', 'descramble', 'descramble'], help="scramble or descramble")
    parser.add_argument('input', help="input image path")
    parser.add_argument('output', help="output image path")
    parser.add_argument('--grid', type=int, nargs=2, default=[4,3], metavar=('COLS','ROWS'),
                        help="grid columns rows (default 4 3). Example: --grid 12 16")
    parser.add_argument('--seed', type=int, default=44257, help="LFSR seed (positive int)")
    parser.add_argument('--taps', type=str, default="0,2,3,5",
                        help="comma-separated tap positions (0-based). Default: 0,2,3,5")
    parser.add_argument('--width', type=int, default=None, help="LFSR register width in bits (optional)")
    args = parser.parse_args()

    cols, rows = args.grid
    taps = parse_taps(args.taps)
    mode = 'scramble' if args.mode == 'scramble' else 'descramble'
    # note: we used 'descramble' spelling in arg choices map; accept both
    if mode == 'descramble':
        mode = 'descramble'  # keep but our function expects 'descramble' maps to inverse op below

    # We support both 'descramble' and 'descramble' synonyms internally:
    # in process_file we handle 'scramble' else 'descramble' as inverse
    process_file(args.input, args.output,
                 'scramble' if args.mode == 'scramble' else 'descramble',
                 rows, cols, args.seed, taps, args.width)

if __name__ == "__main__":
    main()
