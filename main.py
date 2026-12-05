"""One Egg, One Legendary Breakfast.

Satu telur digoreng renyah di atas sepiring nasi goreng dari nasi kemarin,
kecap manis, bawang merah, bawang putih, dan cabai merah, disajikan dengan
kerupuk, timun, dan tomat. Satu telur direntangkan jadi sepiring penuh yang
murah hati -- itulah sarapan legendarisnya.

Program ini membaca entry.png (foto hidangan) di folder yang sama, memvalidasi
format JPEG-nya (signature SOI, end marker EOI, ukuran <= 1 MiB, dimensi
<= 1024x1024), lalu menulis byte yang sama persis ke /output/entry.png.

Stdlib-only, tanpa network.
"""

import os
import struct

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def _jpeg_dimensions(data):
    """Baca lebar x tinggi dari segmen SOF JPEG. Kembalikan (width, height)."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("bukan file JPEG (SOI tidak ditemukan)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("marker JPEG tidak valid")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if length < 2 or pos + 2 + length > len(data):
            raise ValueError("segmen JPEG terpotong")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = struct.unpack(">H", data[pos + 5:pos + 7])[0]
            width = struct.unpack(">H", data[pos + 7:pos + 9])[0]
            return width, height
        pos += 2 + length
    raise ValueError("segmen SOF tidak ditemukan")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        raise ValueError(
            "entry.png %d byte melebihi batas %d byte" % (len(data), MAX_BYTES)
        )
    if data[0:2] != b"\xff\xd8":
        raise ValueError("entry.png bukan JPEG (SOI tidak ditemukan)")
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("entry.png bukan JPEG utuh (EOI tidak ditemukan)")
    width, height = _jpeg_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            "dimensi %dx%d melebihi batas %dx%d"
            % (width, height, MAX_DIMENSION, MAX_DIMENSION)
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)

    # Baca kembali hasil tulis dan pastikan byte-nya identik dengan sumber,
    # jadi run yang gagal menulis (disk penuh, path salah) ketahuan di sini,
    # bukan baru ketahuan saat gate memeriksa /output/entry.png.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError(
            "hasil tulis %s tidak identik dengan entry.png (%d byte vs %d byte)"
            % (out_path, len(written), len(data))
        )

    print("OK: %s (%d byte, %dx%d)" % (out_path, len(data), width, height))


if __name__ == "__main__":
    main()
