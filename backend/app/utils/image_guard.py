"""Accept an upload only if its bytes really are a JPEG/PNG/WebP image of sane size (extensions can be faked)."""
import os
from PIL import Image, UnidentifiedImageError

ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}
MIN_SIDE, MAX_PIXELS = 32, 40_000_000  # tiny icons can't be classified; huge images are a decompression-bomb risk


def check_saved_image(path, max_mb=None):
    """Return None if OK, else an error message (and delete the file so rejected uploads never stay on disk)."""
    error = None
    try:
        if max_mb and os.path.getsize(path) > max_mb * 1024 * 1024:
            raise ValueError(f'Image is larger than the {max_mb} MB limit.')
        with Image.open(path) as img:
            fmt, (w, h) = img.format, img.size
            img.verify()
        if fmt not in ALLOWED_FORMATS:
            error = f'Unsupported image format ({fmt}). Use JPG, PNG or WebP.'
        elif min(w, h) < MIN_SIDE:
            error = f'Image too small ({w}x{h}). Use a photo at least {MIN_SIDE}px on each side.'
        elif w * h > MAX_PIXELS:
            error = 'Image resolution too large. Please use a smaller photo.'
    except ValueError as exc:
        error = str(exc)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError):
        error = 'The file is not a valid image.'
    if error:
        try:
            os.remove(path)
        except OSError:
            pass
    return error
