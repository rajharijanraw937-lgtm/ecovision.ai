"""Perceptual hashing (average hash / ahash) for anti-abuse duplicate detection.

We use a simple 8x8 average-hash (64 bits) computed with Pillow: resize to
8x8 grayscale, compare each pixel to the mean, 1 if >= mean else 0. This is
robust to minor re-encoding/compression and small brightness changes, which
is exactly the kind of near-duplicate a user might submit to farm points.
"""
from PIL import Image


def compute_ahash(filepath, hash_size=8):
    """Return the ahash of an image as a hex string (hash_size^2 bits)."""
    img = Image.open(filepath).convert('L').resize((hash_size, hash_size), Image.LANCZOS)
    pixels = list(img.getdata())
    avg = sum(pixels) / len(pixels)
    bits = 0
    for p in pixels:
        bits = (bits << 1) | (1 if p >= avg else 0)
    return format(bits, f'0{hash_size * hash_size // 4}x')


def hamming_distance(hash_a, hash_b):
    """Hamming distance between two equal-length hex hash strings."""
    int_a = int(hash_a, 16)
    int_b = int(hash_b, 16)
    return bin(int_a ^ int_b).count('1')
