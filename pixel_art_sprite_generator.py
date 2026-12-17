"""Procedural symmetric pixel-art sprite generator."""
import random

PALETTES = {
    "retro": ["#0F380F", "#306230", "#8BAC0F", "#9BBC0F"],
    "sunset": ["#370617", "#9D0208", "#FAA307", "#FFBA08"],
    "ocean": ["#03045E", "#0077B6", "#00B4D8", "#CAF0F8"],
    "candy": ["#590D22", "#FF4D6D", "#FF8FA3", "#FFF0F3"],
}

def generate_sprite(size=12, density=0.45, seed=42):
    """Random left half mirrored to the right for symmetry."""
    rng = random.Random(seed)
    half = (size + 1) // 2
    sprite = []
    for _ in range(size):
        left = [rng.random() < density for _ in range(half)]
        row = left + left[:size - half][::-1]
        sprite.append(row)
    return sprite

def colourise(sprite, palette, seed=1):
    """Assign palette shades: darker at edges, lighter in centre."""
    rng = random.Random(seed)
    size = len(sprite)
    coloured = []
    for r, row in enumerate(sprite):
        out = []
        for c, filled in enumerate(row):
            if not filled:
                out.append(None)
                continue
            centre_distance = abs(c - size / 2) / (size / 2)
            index = int((1 - centre_distance) * (len(palette) - 1))
            if rng.random() < 0.15:
                index = max(0, index - 1)
            out.append(palette[index])
        coloured.append(out)
    return coloured

def render_ascii(coloured, palette):
    symbols = {colour: "█" for colour in palette}
    lines = []
    for row in coloured:
        lines.append("".join("██" if cell else "··" for cell in row))
    return "\n".join(lines)

def to_ppm(coloured, scale=10, background="#FFFFFF"):
    """Plain-text PPM (P3) image, scaled up with nearest neighbour."""
    size = len(coloured)
    def rgb(hex_colour):
        text = hex_colour.lstrip("#")
        return " ".join(str(int(text[i:i + 2], 16)) for i in (0, 2, 4))
    lines = ["P3", f"{size * scale} {size * scale}", "255"]
    for row in coloured:
        pixels = []
        for cell in row:
            pixels += [rgb(cell or background)] * scale
        for _ in range(scale):
            lines.append(" ".join(pixels))
    return "\n".join(lines)

def coverage(sprite):
    filled = sum(sum(row) for row in sprite)
    return filled, round(filled / (len(sprite) ** 2) * 100, 1)

def demo():
    for seed, palette_name in [(42, "retro"), (7, "sunset"), (99, "ocean")]:
        sprite = generate_sprite(seed=seed)
        palette = PALETTES[palette_name]
        coloured = colourise(sprite, palette, seed=seed)
        filled, pct = coverage(sprite)
        print(f"Sprite seed={seed} palette={palette_name} "
              f"filled={filled} ({pct}%)")
        print(render_ascii(coloured, palette))
        print("Palette:", " ".join(palette), "\n")
    sprite = generate_sprite(size=8, seed=5)
    ppm = to_ppm(colourise(sprite, PALETTES["candy"]), scale=2)
    print("PPM export preview (first 4 lines):")
    print("\n".join(ppm.splitlines()[:4]))
    print(f"...total PPM lines: {len(ppm.splitlines())}")

if __name__ == "__main__":
    demo()
