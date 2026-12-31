#!/usr/bin/env python3
"""Generate the Lenix GRUB theme for a specific screen resolution.

GRUB themes cannot scale fonts at runtime (font names, item_height, spacing,
pixmap pads are all fixed pixel sizes), so a single theme.txt only looks right
at one resolution.  This script regenerates fonts, card background, selection
slices, divider, mascot size and theme.txt from the 2560x1600 master layout.

Usage:
    python3 build.py --resolution auto       # read GRUB_GFXMODE from /etc/default/grub
    python3 build.py --resolution 1920x1080
    python3 build.py --resolution 2560x1600 --out lenix
"""

import argparse
import math
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_BG = os.path.join(HERE, 'src', 'background.png')
SRC_MASCOT = os.path.join(HERE, 'src', 'mascot.png')
DEFAULT_OUT = os.path.join(HERE, 'lenix')

# Master layout coordinates, designed at 2560x1600 with card 922x705.
BASE_W, BASE_H = 2560, 1600
BASE_CARD_W, BASE_CARD_H = 922, 705
BASE_CARD_LEFT, BASE_CARD_TOP = 205, 410
BASE_CARD_CENTER_Y = BASE_CARD_TOP + BASE_CARD_H / 2.0  # 762.5

# Relative to card origin (BASE_CARD_LEFT, BASE_CARD_TOP)
REL = {
    'title':      (0,   21, 922, 108),
    'subtitle':   (0,  128, 922,  54),
    'divider':    (128, 193, 666,  19),
    'mascot':     (660, 348, 218, 294),
    'menu':       (63,  263, 563, 374),
    'progress_l': 63,
}
BASE_FONTS = {
    'title': 67,       # DejaVu Sans Bold
    'subtitle': 32,    # DejaVu Sans Bold
    'menu': 30,        # DejaVu Sans Regular
    'progress': 16,    # DejaVu Sans Regular
    'terminal': 14,    # DejaVu Sans Mono Regular
}
BASE_MENU = {
    'item_height': 53,
    'item_spacing': 45,
    'sel_lr': 27,
    'sel_tb': 11,
    'sel_radius': 9,
}
BASE_PROGRESS = {'width': 768, 'height': 21}
BASE_DIVIDER_W = 666
BASE_SELECT_LR, BASE_SELECT_TB, BASE_SELECT_R = 27, 11, 9

RED = (156, 34, 34, 255)
BROWN = (107, 90, 62, 255)
CREAM = (242, 224, 188, 255)


def find_font(name):
    candidates = [
        f'/usr/share/fonts/TTF/{name}',
        f'/usr/share/fonts/truetype/dejavu/{name}',
        f'/usr/share/fonts/dejavu/{name}',
        f'/usr/share/fonts/dejavu-sans-fonts/{name}',
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    for root, _dirs, files in os.walk('/usr/share/fonts'):
        if name in files:
            return os.path.join(root, name)
    sys.exit(f'font not found: {name}')


def rnd(v):
    return int(v + 0.5) if v >= 0 else -int(-v + 0.5)


def make_font(out_dir, ttf, size, prefix):
    """Generate a pf2 via grub-mkfont and return its internal full name."""
    pf2 = os.path.join(out_dir, f'{prefix}-{size}.pf2')
    subprocess.run(['grub-mkfont', '-s', str(size), '-o', pf2, ttf], check=True)
    return pf2, read_pf2_name(pf2)


def read_pf2_name(path):
    import struct
    d = open(path, 'rb').read()
    off = 0
    while off + 8 <= len(d):
        tag = d[off:off + 4].decode('latin1')
        length = struct.unpack('>I', d[off + 4:off + 8])[0]
        data = d[off + 8:off + 8 + length]
        if tag == 'NAME':
            return data.split(b'\0')[0].decode()
        off += 8 + length
        if tag == 'DATA':
            break
    raise RuntimeError(f'no NAME section in {path}')


def render_background(path, width, height):
    """Render the wallpaper at exactly the screen size.

    Keep the whole artwork visible and undistorted (aspect-fit).  When the
    screen aspect differs from the 16:9 source, fill the remaining area with a
    blurred, darkened cover-crop of the same image instead of stretching or
    cropping the picture.  At 1920x1080 the aspect matches and the image fills
    the screen edge to edge.
    """
    bg = Image.open(SRC_BG).convert('RGB')
    fit_scale = min(width / bg.width, height / bg.height)
    fw, fh = max(1, rnd(bg.width * fit_scale)), max(1, rnd(bg.height * fit_scale))
    if (fw, fh) == (width, height):
        bg.resize((width, height), Image.LANCZOS).save(path, optimize=True)
        return

    cover_scale = max(width / bg.width, height / bg.height)
    cover = bg.resize((max(1, rnd(bg.width * cover_scale)),
                       max(1, rnd(bg.height * cover_scale))), Image.LANCZOS)
    cx = (cover.width - width) // 2
    cy = (cover.height - height) // 2
    canvas = cover.crop((cx, cy, cx + width, cy + height))
    canvas = canvas.filter(
        ImageFilter.GaussianBlur(max(4, round(min(width, height) / 80))))
    canvas = Image.eval(canvas, lambda v: int(v * 0.55))
    fitted = bg.resize((fw, fh), Image.LANCZOS)
    canvas.paste(fitted, ((width - fw) // 2, (height - fh) // 2))
    canvas.save(path, optimize=True)


def render_panel(path, w, h, s):
    ss = 4
    brown = max(1, rnd(5 * s))
    inset = max(brown, rnd(5 * s))
    red_inset = max(inset + 2, rnd(15 * s))
    red_w = max(1, rnd(3 * s))
    radius = max(3, rnd(16 * s))
    img = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def rr(box, r, fill=None, outline=None, width=1):
        d.rounded_rectangle([int(v * ss) for v in box], radius=max(1, r * ss),
                            fill=fill, outline=outline, width=int(width * ss))

    rr((0, 0, w, h), radius, fill=BROWN)
    rr((brown, brown, w - brown, h - brown), max(1, radius - brown), fill=CREAM)
    rr((red_inset, red_inset, w - red_inset, h - red_inset),
       max(1, rnd(7 * s)), outline=RED, width=red_w)
    img.resize((w, h), Image.LANCZOS).save(path)


def render_divider(path, w, h):
    ss = 4
    img = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = w / 492.0  # base design was 492x14
    cy = h / 2.0
    half = max(0.5, 1.3 * k)
    d.rectangle([0, (cy - half) * ss, 188 * k * ss, (cy + half) * ss],
                fill=(107, 84, 58, 255))
    d.rectangle([304 * k * ss, (cy - half) * ss, w * ss, (cy + half) * ss],
                fill=(107, 84, 58, 255))
    cx = w / 2.0
    R, r = 6.2 * k, 2.6 * k
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append(((cx + rad * math.cos(ang)) * ss, (cy + rad * math.sin(ang)) * ss))
    d.polygon(pts, fill=RED)
    img.resize((w, h), Image.LANCZOS).save(path)


def render_select_slices(out_dir, lr, tb, radius):
    ss = 8

    def corner(w, h, flip_x, flip_y):
        im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
        px = im.load()
        r = min(radius, w - 1, h - 1)
        for y in range(h * ss):
            for x in range(w * ss):
                xx = (w * ss - 1 - x) if flip_x else x
                yy = (h * ss - 1 - y) if flip_y else y
                fx, fy = (xx + 0.5) / ss, (yy + 0.5) / ss
                inside = True
                if fx < r and fy < r:
                    inside = (fx - r) ** 2 + (fy - r) ** 2 <= r * r
                if inside:
                    px[x, y] = RED
        return im.resize((w, h), Image.LANCZOS)

    slices = {
        'nw': corner(lr, tb, False, False),
        'ne': corner(lr, tb, True, False),
        'sw': corner(lr, tb, False, True),
        'se': corner(lr, tb, True, True),
        'n': Image.new('RGBA', (1, tb), RED),
        's': Image.new('RGBA', (1, tb), RED),
        'w': Image.new('RGBA', (lr, 1), RED),
        'e': Image.new('RGBA', (lr, 1), RED),
        'c': Image.new('RGBA', (1, 1), RED),
    }
    for name, im in slices.items():
        im.save(os.path.join(out_dir, f'select_{name}.png'))


def detect_grub_gfxmode():
    """Return the first WxH entry of GRUB_GFXMODE in /etc/default/grub."""
    try:
        with open('/etc/default/grub', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line.startswith('GRUB_GFXMODE='):
                    continue
                value = line.split('=', 1)[1].strip().strip('"\'')
                for entry in value.split(','):
                    m = re.fullmatch(r'(\d+)x(\d+)', entry.strip().lower())
                    if m:
                        return int(m.group(1)), int(m.group(2))
    except OSError:
        pass
    return None


def parse_resolution(value):
    if value == 'auto':
        # GRUB renders the theme at the mode chosen before Linux boots, which
        # is GRUB_GFXMODE (e.g. 1920x1080).  /sys/class/graphics/fb0 reports
        # the desktop driver's mode after boot (e.g. 2560x1600 on a hiDPI
        # panel), so only use it as a fallback.
        mode = detect_grub_gfxmode()
        if mode:
            return mode
        try:
            raw = open('/sys/class/graphics/fb0/virtual_size').read().strip()
            w, h = raw.split(',')
            return int(w), int(h)
        except Exception:
            sys.exit('cannot detect resolution; pass --resolution WxH')
    try:
        w, h = value.lower().split('x')
        return int(w), int(h)
    except ValueError:
        sys.exit('invalid resolution, expected WxH (e.g. 1920x1080)')


def build(width, height, out_dir):
    if width < 640 or height < 480:
        sys.exit('resolution too small')
    os.makedirs(out_dir, exist_ok=True)
    # clean previously generated files
    for name in os.listdir(out_dir):
        if (name.endswith('.pf2') or name in ('background.png', 'panel.png', 'divider.png',
                                              'mascot.png', 'theme.txt')
                or name.startswith('select_')):
            os.remove(os.path.join(out_dir, name))

    card_w = max(200, rnd(width * BASE_CARD_W / BASE_W))
    card_h = max(150, rnd(card_w * BASE_CARD_H / BASE_CARD_W))
    s = card_w / float(BASE_CARD_W)
    card_left = rnd(width * BASE_CARD_LEFT / BASE_W)
    card_top = rnd(height * BASE_CARD_CENTER_Y / BASE_H - card_h / 2.0)

    # fonts
    ttf_regular = find_font('DejaVuSans.ttf')
    ttf_bold = find_font('DejaVuSans-Bold.ttf')
    ttf_mono = find_font('DejaVuSansMono.ttf')
    sizes = {
        'title': max(8, rnd(BASE_FONTS['title'] * s)),
        'subtitle': max(8, rnd(BASE_FONTS['subtitle'] * s)),
        'menu': max(8, rnd(BASE_FONTS['menu'] * s)),
        'progress': max(8, rnd(BASE_FONTS['progress'] * s)),
        'terminal': BASE_FONTS['terminal'],
    }
    font_names = {}
    made = {}
    for role, (ttf, prefix) in {
        'title': (ttf_bold, 'DejaVuSans-Bold'),
        'subtitle': (ttf_bold, 'DejaVuSans-Bold'),
        'menu': (ttf_regular, 'DejaVuSans'),
        'progress': (ttf_regular, 'DejaVuSans'),
        'terminal': (ttf_mono, 'DejaVuSansMono'),
    }.items():
        size = sizes[role]
        key = (ttf, size)
        if key not in made:
            made[key] = make_font(out_dir, ttf, size, prefix)
        font_names[role] = made[key][1]

    # images
    render_background(os.path.join(out_dir, 'background.png'), width, height)
    render_panel(os.path.join(out_dir, 'panel.png'), card_w, card_h, s)

    div_x, div_y, div_w, div_h = REL['divider']
    div_left = card_left + rnd(div_x * s)
    div_top = card_top + rnd(div_y * s)
    div_w2, div_h2 = rnd(div_w * s), max(6, rnd(div_h * s))
    render_divider(os.path.join(out_dir, 'divider.png'), div_w2, div_h2)

    mx, my, mw, mh = REL['mascot']
    mascot_w, mascot_h = max(1, rnd(mw * s)), max(1, rnd(mh * s))
    Image.open(SRC_MASCOT).convert('RGBA').resize(
        (mascot_w, mascot_h), Image.LANCZOS).save(os.path.join(out_dir, 'mascot.png'), optimize=True)

    item_height = max(10, rnd(BASE_MENU['item_height'] * s))
    item_spacing = max(8, rnd(BASE_MENU['item_spacing'] * s))
    sel_lr = max(6, rnd(BASE_SELECT_LR * s))
    sel_tb = max(3, rnd(BASE_SELECT_TB * s))
    sel_r = max(2, rnd(BASE_SELECT_R * s))
    render_select_slices(out_dir, sel_lr, sel_tb, sel_r)

    # menu geometry: show 4 rows (minimum height formula from gui_list.c)
    menu_x, menu_y, menu_w, menu_h = REL['menu']
    menu_w2 = rnd(menu_w * s)
    menu_h_row = 4 * item_height + 3 * item_spacing + 2 * sel_tb
    menu_h2 = max(rnd(menu_h * s), menu_h_row)
    menu_left = card_left + rnd(menu_x * s)
    menu_top = card_top + rnd(menu_y * s)

    title_w = card_w
    title_h = rnd(REL['title'][3] * s)
    title_top = card_top + rnd(REL['title'][1] * s)
    subtitle_h = rnd(REL['subtitle'][3] * s)
    subtitle_top = card_top + rnd(REL['subtitle'][1] * s)

    prog_w = rnd(BASE_PROGRESS['width'] * s)
    prog_h = max(8, rnd(BASE_PROGRESS['height'] * s))
    prog_left = card_left + rnd(REL['progress_l'] * s)
    prog_top = rnd(height * 0.9)

    theme = f'''# Lenix GRUB theme - generated by build.py for {width}x{height}
#
# Note: GRUB paints components in reverse declaration order, so the card
# background (panel.png) is declared after the elements it sits behind.

title-text: ""
desktop-image: "background.png"
desktop-color: "#4a1512"
desktop-image-scale-method: "stretch"
terminal-font: "{font_names['terminal']}"
terminal-left: "15%"
terminal-top: "20%"
terminal-width: "70%"
terminal-height: "60%"
terminal-border: "0"

# Card title
+ label {{
  left = {card_left}
  top = {title_top}
  width = {title_w}
  height = {title_h}
  align = "center"
  font = "{font_names['title']}"
  color = "#161616"
  text = "Lenix ★"
}}

# Card subtitle
+ label {{
  left = {card_left}
  top = {subtitle_top}
  width = {title_w}
  height = {subtitle_h}
  align = "center"
  font = "{font_names['subtitle']}"
  color = "#8d2020"
  text = "The People's Operating System"
}}

# Divider with star
+ image {{
  left = {div_left}
  top = {div_top}
  width = {div_w2}
  height = {div_h2}
  file = "divider.png"
}}

# Mascot
+ image {{
  left = {card_left + rnd(mx * s)}
  top = {card_top + rnd(my * s)}
  width = {mascot_w}
  height = {mascot_h}
  file = "mascot.png"
}}

# Real boot menu: entries come from grub.cfg, highlight moves with selection
+ boot_menu {{
  left = {menu_left}
  top = {menu_top}
  width = {menu_w2}
  height = {menu_h2}
  item_font = "{font_names['menu']}"
  item_color = "#33261a"
  selected_item_color = "#ffffff"
  item_height = {item_height}
  item_spacing = {item_spacing}
  item_padding = 0
  icon_width = 0
  icon_height = 0
  item_icon_space = 0
  scrollbar = false
  scrollbar_left_pad = 0
  selected_item_pixmap_style = "select_*.png"
}}

# Real card background (drawn underneath the menu, labels and mascot)
+ image {{
  left = {card_left}
  top = {card_top}
  width = {card_w}
  height = {card_h}
  file = "panel.png"
}}

+ progress_bar {{
  id = "__timeout__"
  left = {prog_left}
  top = {prog_top}
  width = {prog_w}
  height = {prog_h}
  fg_color = "#9c2222"
  bg_color = "#4a1512"
  border_color = "#efe3c8"
  text_color = "#efe3c8"
  font = "{font_names['progress']}"
  text = "Booting in %d seconds"
}}
'''
    with open(os.path.join(out_dir, 'theme.txt'), 'w', encoding='utf-8') as f:
        f.write(theme)

    print(f'built Lenix GRUB theme for {width}x{height} -> {out_dir}')
    print(f'  card {card_w}x{card_h} at ({card_left},{card_top}), '
          f'menu {menu_w2}x{menu_h2}, fonts: {font_names}')


def main():
    ap = argparse.ArgumentParser(description='Build Lenix GRUB theme for a resolution')
    ap.add_argument('--resolution', '-r', default='auto',
                    help='"auto" (read framebuffer size) or WxH, default auto')
    ap.add_argument('--out', '-o', default=DEFAULT_OUT,
                    help='output theme directory (default: lenix/)')
    args = ap.parse_args()
    w, h = parse_resolution(args.resolution)
    build(w, h, os.path.abspath(args.out))


if __name__ == '__main__':
    main()
