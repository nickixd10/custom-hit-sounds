"""One little scene per sound. The name of a picture is the id of the sound (see render.py)."""
from kit import *

SCENES = {}


def pic(name, near, far, **options):
    """near / far: colors of the wall behind the object. Other options go to stage() and camera()."""
    def wrap(f):
        def build():
            cam = {k: options[k] for k in options if k in ('target', 'distance', 'height', 'side', 'lens', 'blur')}
            stage(near, far, **{k: v for k, v in options.items() if k not in cam})
            f()
            camera(**cam)
        SCENES[name] = build
        return f
    return wrap


# ---------------------------------------------------------------------------- parts used more than once

GOLD, BRASS, STEEL, DARK, COPPER = '#ffc53a', '#e8a83c', '#d3d8e8', '#3a3650', '#e07a45'
SKIN, WHITE, BLACK = '#ffc79f', '#f6f3ff', '#17131f'


def gold(r=0.18):
    return metal(GOLD, r)


def steel(r=0.2):
    return metal(STEEL, r)


def hand_bell(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, clapper=None):
    with group(loc, rot, scale):
        lathe([(0, 1.0), (.1, .99), (.2, .96), (.3, .88), (.37, .77), (.42, .62), (.46, .4), (.5, .18), (.55, -.05), (.62, -.27), (.71, -.44), (.82, -.57), (.92, -.65),
               (.93, -.7), (.88, -.72), (.8, -.68), (.6, -.4), (.46, 0), (.38, .5), (.2, .84), (0, .9)], m, angle=60)
        ring(.6, .018, m, (0, 0, -.2))
        ring(.16, .05, m, (0, 0, 1.12), (90, 0, 0))
        ball(.17, clapper or metal('#7a5522', .3), (0, 0, -.72))


def open_hand(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, spread=1.0, mirror=1):
    with group(loc, rot, (scale * mirror, scale, scale)):
        blob([(-.2, 0, -.05, .34), (.17, 0, -.05, .34), (-.1, 0, -.42, .36), (.14, 0, -.42, .33), (0, 0, -.72, .26), (0, 0, -.95, .25)], m, scale=(1, .72, 1))
        for x, length, a in ((-.36, .56, -11), (-.125, .72, -4), (.115, .69, 4), (.34, .5, 12)):
            with group((x, 0, .12), (0, a * spread, 0)):
                capsule((0, 0, 0), (0, 0, length), .128, m, .108)
        capsule((-.32, 0, -.45), (-.78, -.06, -.02), .15, m, .12)


def fist(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, sleeve=None):
    """Knuckles point at the camera and to the left."""
    with group(loc, rot, scale):
        smooth_box((.95, .85, .95), m, crease=.45)
        for i in range(4):
            capsule((-.34, -.42 - (.05 if i in (1, 2) else 0), .3 - i * .225), (.24, -.42, .3 - i * .225), .135, m)
        capsule((.3, -.2, .3), (-.12, -.58, .02), .13, m, .12)
        capsule((.35, .05, -.02), (1.1, .25, -.05), .32, m, .3)
        if sleeve:
            rod(.42, .5, sleeve, (1.25, .3, -.05), (0, 90, 12), bevel=.08)


def boxing_glove(color, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, cuff=WHITE):
    """Punches to the left."""
    m = gloss(color, .28, .8)
    with group(loc, rot, scale):
        blob([(-.32, 0, .16, .52), (-.05, 0, .2, .52), (.12, 0, 0, .46), (-.42, 0, -.12, .4), (-.1, 0, -.16, .42), (.42, 0, -.02, .33)], m, scale=(1, .92, 1))
        blob([(-.36, -.42, -.12, .2), (-.18, -.46, -.12, .2), (0, -.44, -.08, .19), (.18, -.34, -.04, .18)], m)
        rod(.36, .42, gloss(cuff, .4, .3), (.78, 0, -.03), (0, 90, 0), bevel=.08)
        ring(.355, .035, m, (.94, 0, -.03), (0, 90, 0))


def stick(a, b, m, r=.045, tip=.09, tip_mat=None):
    capsule(a, b, r, m, r * .75)
    ball(tip, tip_mat or m, b, (1, 1, 1.15))


def drum(r, h, shell, skin, rim, loc=(0, 0, 0), rot=(0, 0, 0), lugs=8):
    with group(loc, rot):
        rod(r, h, shell, bevel=.02)
        rod(r * .985, h + .05, skin, bevel=.03)
        for s in (-1, 1):
            ring(r * 1.01, .045, rim, (0, 0, s * h / 2))
        for i in range(lugs):
            a = 2 * math.pi * i / lugs
            rod(.028, h * .95, rim, (r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), 0))


def hammer(head, handle, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    with group(loc, rot, scale):
        rod(.075, 1.7, handle, (0, 0, -.55), bevel=.03)
        head()


def boot(m, sole, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, lace=None):
    """Toe to the left, standing on z = 0."""
    with group(loc, rot, scale):
        out = [(.38, .12), (.42, .5), (.4, .95), (.42, 1.25), (-.12, 1.28), (-.12, .9), (-.2, .62), (-.45, .5), (-.75, .42), (-.86, .28), (-.86, .12)]
        plate(out, .52, m, bevel=.14)
        plate([(.46, 0), (.46, .16), (-.92, .16), (-.92, .02)], .58, sole, bevel=.04)
        ring(.27, .06, m, (.15, 0, 1.26), scale=(1.05, .95, 1))
        for i in range(4):
            capsule((-.12 - i * .075, -.12, .98 - i * .13), (-.12 - i * .075, .12, .98 - i * .13), .03, lace or gloss(WHITE))


def speaker(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, cone=DARK, trim=None, r=1.0):
    trim = trim or steel()
    with group(loc, rot, scale):
        ring(r * .95, .09, trim)
        lathe([(r * .9, 0), (r * .82, .09), (r * .7, .05), (r * .35, -.28), (0, -.3)], gloss(cone, .42, .3), angle=60)
        ring(r * .77, .075, gloss(mix(cone, '#000000', .4), .3, .6), (0, 0, .05))
        ball(r * .3, gloss(mix(cone, '#ffffff', .12), .2, .8), (0, 0, -.26), (1, 1, .75))
        for i in range(6):
            a = math.pi * i / 3 + .3
            rod(.035, .05, steel(), (r * .95 * math.cos(a), r * .95 * math.sin(a), .1), bevel=.01)


def sword(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, blade=None, guard=None):
    blade, guard = blade or metal('#e6eaf8', .14), guard or gold()
    with group(loc, rot, scale):
        for s in (-1, 1):
            plate([(0, -.55), (s * .12, -.55), (s * .1, 1.35), (0, 1.62)], .07, blade, bevel=.028)
        box((.66, .17, .12), guard, (0, 0, -.6), bevel=.05)
        for s in (-1, 1):
            ball(.09, guard, (s * .34, 0, -.6))
        rod(.07, .46, gloss('#6b2f3f', .5, .2), (0, 0, -.88))
        for i in range(4):
            ring(.072, .014, guard, (0, 0, -.75 - i * .09))
        ball(.11, guard, (0, 0, -1.16))


def balloon(color, loc, scale=1.0, string=1.2):
    m = gloss(color, .12, 1)
    with group(loc, (0, 0, 0), scale):
        lathe([(.03, -.72), (.09, -.66), (.26, -.5), (.46, -.22), (.57, .1), (.56, .38), (.42, .64), (.2, .78), (0, .82)], m, angle=180)
        lathe([(.1, -.8), (.03, -.71)], m)
        tube([(0, 0, -.75), (.05, 0, -.75 - string * .3), (-.05, 0, -.75 - string * .7), (.03, 0, -.75 - string)], .009, gloss(WHITE))


def note(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, double=True):
    """A music note."""
    with group(loc, rot, scale):
        heads = (-.45, .45) if double else (0,)
        for x in heads:
            ball(.27, m, (x - .2, 0, -.7), (1.15, .6, .85), (0, -22, 0))
            box((.09, .13, 1.45), m, (x + .06, 0, 0), bevel=.03)
        if double:
            with group((.06, 0, .66), (0, -8, 0)):
                box((1.02, .14, .24), m, bevel=.04)
        else:
            tube([(.06, 0, .7), (.12, 0, .45), (.42, 0, .25), (.4, 0, -.15)], .075, m, radii=[1.3, 1.2, 1, .3])


def plank(m, loc, rot=(0, 0, 0), size=(1.6, .1, .36)):
    box(size, m, loc, rot, bevel=.02)


def broken_plank(m, length=.9, loc=(0, 0, 0), rot=(0, 0, 0), side=1, seed=1, width=.4, depth=.12):
    """Its splintered end is at x = 0."""
    rnd = random.Random(seed)
    n = 9
    jag = [(side * rnd.uniform(-.02, .2) * (1 if i % 2 else -.4), -width / 2 + width * i / (n - 1)) for i in range(n)]
    plate(jag + [(-side * length, width / 2), (-side * length, -width / 2)], depth, m, loc, tuple(a + b for a, b in zip((90, 0, 0), rot)), bevel=.008)


def ground_cracks(m, n=9, r=1.5, seed=1, z=FLOOR + .006, center=(0, 0), width=.013):
    rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-.25, .25)) / n
        pts, d = [], .15
        while d < r * rnd.uniform(.8, 1.1):
            pts.append((center[0] + d * math.cos(a), center[1] + d * math.sin(a) * .8, z))
            a += rnd.uniform(-.35, .35)
            d += rnd.uniform(.16, .3)
        if len(pts) > 1:
            tube(pts, width, m, smooth=False, radii=[1 - .85 * k / len(pts) for k in range(len(pts))])


def splash_crown(m, r=.8, h=.8, n=11, z=FLOOR, seed=1, lean=.35):
    rnd = random.Random(seed)
    pts = [(r * math.cos(2 * math.pi * i / 26), r * math.sin(2 * math.pi * i / 26), z + .06, .16) for i in range(26)]
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / n
        top = h * rnd.uniform(.6, 1.1)
        for k in range(6):
            t = k / 5
            q = r * (1 + lean * t * t)
            pts.append((q * math.cos(a), q * math.sin(a), z + .06 + top * t, .15 * (1 - .55 * t)))
        q = r * (1 + lean * 1.5)
        ball(.075 * rnd.uniform(.6, 1.2), m, (q * math.cos(a), q * math.sin(a), z + top * rnd.uniform(1.15, 1.4)), detail=20)
    blob(pts, m, resolution=.06)


def number(n, color, back, seed):
    plate(burst(12, 1.12, .78, seed), .16, gloss(back, .3, .6), (0, .32, 0))
    plate(burst(12, 1.3, .9, seed), .1, gloss(WHITE, .35, .4), (0, .5, 0))
    letters(n, gloss(color, .15, 1), 1.75, .4, (0, -.05, -.02), bevel=.06)


# ---------------------------------------------------------------------------- classics

@pic('hit', '#b38bff', '#1c0f42')
def _():
    m, d = gloss('#8f5bff', .12, 1), gloss(WHITE, .3)

    def die(loc, rot, s, mat):
        with group(loc, rot, s):
            box(1, mat, bevel=.14)
            for x, z in ((-.24, -.24), (.24, .24), (0, 0)):
                ball(.095, d, (x, -.49, z), (1, .3, 1))
            for x, y in ((-.22, .22), (.22, -.22)):
                ball(.095, d, (x, y, .49), (1, 1, .3))
            for y, z in ((0, 0),):
                ball(.095, d, (.49, y, z), (.3, 1, 1))
    die((-.55, 0, -.25), (12, 18, 28), 1.05, m)
    die((.72, -.2, .15), (-14, 26, -30), .9, gloss('#ff5f9e', .12, 1))
    sparks(16, glow('#ffd9f0', 7), spread=1.7, seed=2)


@pic('hit1', '#ff7d6b', '#2f0f45')
def _():
    number('1', '#ffd23f', '#ff3f5f', 1)


@pic('hit2', '#5fb4ff', '#1a1050')
def _():
    number('2', '#ffffff', '#3f6bff', 5)


@pic('hit3', '#8dea86', '#152350')
def _():
    number('3', '#fff3a0', '#17b57f', 9)


PIXEL_SWORD = ['.........aab', '........aabb', '.......aabb.', '......aabb..', '.....aabb...', 'cc..aabb....', 'cdcaabb.....', '.cdcbb......', '..cdc.......', '.eecdc......', 'eee..cc.....', 'ee..........']
PIXEL_HEART = ['.aa...aa.', 'abaa.aaac', 'abaaaaaac', 'aaaaaaaac', '.aaaaaac.', '..aaaac..', '...aac...', '....c....']


@pic('classic_hit', '#ffa25f', '#33114a')
def _():
    voxels(PIXEL_SWORD, {'a': gloss('#e9f2ff', .15), 'b': gloss('#9fb6e8', .15), 'c': gloss('#8b5a33', .3), 'd': gloss('#c58a4e', .3), 'e': gloss('#5d3820', .4)}, .185, .2, (0, 0, .02), (0, 0, 14))
    sparks(12, glow('#fff0c8', 7), spread=1.6, seed=4)


def pixel_heart(loc, size, rot=(0, 0, 0)):
    voxels(PIXEL_HEART, {'a': gloss('#ff3550', .15), 'b': gloss('#ffd3da', .15), 'c': gloss('#b3122f', .2)}, size, size * 1.6, loc, rot)


@pic('classic_hit1', '#ff8797', '#3a0d3f')
def _():
    pixel_heart((0, 0, .02), .22, (0, 0, 16))


@pic('classic_hit2', '#ff9d7a', '#3f0f33')
def _():
    pixel_heart((-.66, .2, .12), .165, (0, -10, 16))
    pixel_heart((.68, -.1, -.1), .165, (0, 10, -14))


@pic('classic_hit3', '#ff7fc0', '#2b0f4a')
def _():
    pixel_heart((-1.05, .3, .22), .13, (0, -12, 18))
    pixel_heart((0, -.2, -.12), .155, (0, 0, 8))
    pixel_heart((1.08, .3, .24), .13, (0, 12, -16))


@pic('none', '#6c63a8', '#0d0a22', wall=.8)
def _():
    m = gloss('#d8d4f2', .25, .6)
    with group((-.15, 0, 0), (0, 0, -14)):
        plate([(-.9, -.32), (-.5, -.32), (.1, -.85), (.1, .85), (-.5, .32), (-.9, .32)], .5, m, bevel=.09)
        for s in (-1, 1):
            capsule((.45, 0, -.33 * s), (1.1, 0, .33 * s), .075, gloss('#ff5570', .15, 1))


# ---------------------------------------------------------------------------- clicks

@pic('click', '#ff8c7a', '#2a1150')
def _():
    with group((0, 0, -.45), (22, 0, 0)):
        rod(1.15, .35, gloss('#2c2740', .3), bevel=.1)
        ring(.86, .07, steel(), (0, 0, .2))
        lathe([(.8, .1), (.8, .38), (.74, .5), (.5, .58), (0, .62)], gloss('#ff3148', .1, 1), angle=60)


@pic('tick', '#7fd0ff', '#231250')
def _():
    with group((0, 0, .02), (0, 0, 16)):
        rod(1.02, .34, steel(), rot=(90, 0, 0), bevel=.08)
        rod(.88, .36, gloss('#fbf8ff', .35), rot=(90, 0, 0), bevel=.02)
        for i in range(12):
            a = math.pi * i / 6
            box((.04 if i % 3 else .07, .03, .16), gloss(BLACK), (.74 * math.sin(a), -.19, .74 * math.cos(a)), (0, 30 * i, 0), bevel=.005)
        capsule((0, -.22, 0), (.3, -.22, .34), .04, gloss(BLACK))
        capsule((0, -.24, 0), (-.18, -.24, .62), .022, gloss('#ff3d5a'))
        ball(.08, gloss('#ff3d5a'), (0, -.24, 0))
        rod(.12, .24, steel(), (0, 0, 1.15))
        rod(.2, .16, gloss('#ff3d5a'), (0, 0, 1.3), bevel=.04)


@pic('soft_click', '#c4a6ff', '#241155')
def _():
    with group((0, 0, 0), (10, 0, -18)):
        smooth_box((2.6, .8, 1.35), gloss('#8d63f5', .3, .7), levels=4, crease=.35)
        capsule((-.55, -.28, 0), (.55, -.28, 0), .4, gloss('#33206b', .3, .6))
        ball(.44, gloss('#ffffff', .12, 1), (.5, -.42, 0))


@pic('mouse_click', '#6be0d0', '#1c1450')
def _():
    with group((0, 0, -.42), (24, 0, -32)):
        m = gloss('#f3f1ff', .22, .8)
        ball(1, m, (0, 0, 0), (.68, 1.08, .52))
        box((.02, 1.0, 1.0), gloss('#4b4270'), (0, -.78, .3), bevel=.004, scale=(1, .9, .42))
        rod(.12, .13, gloss('#8b5bff', .2), (0, -.52, .44), (0, 90, 0), bevel=.04)
        tube([(0, 1.0, 0), (.05, 1.5, .1), (.5, 1.9, -.2), (1.4, 2.4, -.3)], .045, gloss('#4b4270'))
    arcs(glow('#c8fff4', 5), (-.45, -.4, .55), (.35, .55, .75), 32, 122, .022)


@pic('keyboard', '#ff9ad5', '#1f1152')
def _():
    def key(ch, loc, color, down=0.0):
        with group((loc[0], loc[1], loc[2] - down)):
            lathe([(.62, 0), (.62, .08), (.47, .52), (.42, .58), (0, .55)], gloss(color, .3, .5), rot=(0, 0, 45), steps=4, bevel=.09, angle=20)
            letters(ch, gloss(WHITE if color != '#f3f0ff' else '#4a3f78', .3), .4, .04, (0, -.02, .575), (0, 0, 0), bevel=.004)
    with group((0, .1, -.6), (26, 0, 20)):
        box((3.2, 1.9, .24), gloss('#2b2442', .35), (0, 0, -.06), bevel=.1)
        key('H', (-.98, .05, .1), '#f3f0ff')
        key('I', (0, .05, .1), '#ff4f86', .12)
        key('T', (.98, .05, .1), '#f3f0ff')


@pic('snap', '#ffb35f', '#36104d')
def _():
    m = gloss(SKIN, .45, .25)
    with group((.12, 0, -.3), (0, 8, 0)):
        blob([(0, 0, -.25, .42), (.2, 0, -.1, .38), (.1, 0, -.65, .32), (.1, 0, -.95, .3)], m)
        capsule((-.12, -.12, .05), (-.36, -.22, .5), .15, m)
        capsule((-.36, -.22, .5), (-.6, -.26, .82), .14, m, .12)
        capsule((-.34, -.18, -.25), (-.62, -.3, .12), .15, m)
        capsule((-.62, -.3, .12), (-.74, -.3, .55), .14, m, .12)
        capsule((.1, -.1, .1), (.05, -.12, .72), .14, m, .12)
        capsule((.36, -.15, .05), (.18, -.46, .3), .14, m)
        capsule((.18, -.46, .3), (-.05, -.42, .08), .13, m)
        capsule((.52, -.05, -.12), (.36, -.4, .02), .13, m)
    sparks(18, glow('#ffe49a', 11), (-.62, -.2, .78), .95, .02, seed=6)


@pic('wood_block', '#ffbd7a', '#38154a')
def _():
    with group((-.15, 0, -.42), (0, 0, 22)):
        box((1.9, .85, .85), wood('#c98146'), bevel=.09)
        box((1.62, .4, .12), matte('#2a130c'), (0, -.3, .08), bevel=.03)
    stick((1.6, -.3, 1.15), (.42, -.2, .22), wood('#8b5230'), .05, .2, gloss('#ff4f6f', .3))


@pic('clave', '#ff9c5a', '#2c1250')
def _():
    m = wood('#b5562f', scale=2.4)
    capsule((-1.25, 0, -.5), (.95, 0, .72), .2, m)
    capsule((1.25, -.42, -.55), (-.85, -.42, .72), .2, wood('#d98a4b', scale=2.4))
    sparks(12, glow('#ffe0a8', 9), (.02, -.4, .15), .9, .02, seed=3)


@pic('pebble', '#a7b6d9', '#23174a')
def _():
    for i, (x, y, z, r, c) in enumerate(((-.75, 0, -.68, .46, '#8a879a'), (.12, -.25, -.62, .5, '#b4a9a0'), (.92, 0, -.72, .4, '#6d7190'), (-.3, .1, -.02, .42, '#c7c3d4'), (.5, 0, .02, .36, '#8f7f95'), (.1, -.02, .55, .28, '#a3b0c9'))):
        ball(r, rock(c, scale=4, bump=.12), (x, y, z), (1.18, 1, .78), (i * 9, i * 23 % 20, i * 40))


@pic('cork', '#a5e87e', '#1d1a4d')
def _():
    m = glass('#4fae5a', .04)
    with group((-.45, 0, -.75), (0, 24, 0)):
        lathe([(.42, -.9), (.42, .1), (.36, .35), (.17, .62), (.15, 1.0), (.2, 1.02), (.2, 1.14), (.13, 1.14)], m, angle=60)
        ring(.18, .05, gold(), (0, 0, .98))
    with group((.62, 0, .78), (0, 38, 0)):
        lathe([(0, -.24), (.13, -.24), (.13, 0), (.21, .06), (.21, .22), (.15, .29), (0, .3)], matte('#d6a56a'), bevel=.02)
    dust(26, gloss('#fff8dc', .1, 1), (.25, 0, .45), (.32, .2, .3), .05, seed=2)
    sparks(10, glow('#fff3b8', 8), (.3, 0, .4), .8, .018, seed=5)


def gear(r, teeth, m, depth=.26, loc=(0, 0, 0), rot=(0, 0, 0), hole=.3):
    out = []
    for i in range(teeth):
        for da, q in ((-.27, 1), (-.16, 1.2), (.16, 1.2), (.27, 1)):
            a = 2 * math.pi * (i + da) / teeth
            out.append((r * q * math.cos(a), r * q * math.sin(a)))
    plate(out, depth, m, loc, tuple(p + q for p, q in zip((90, 0, 0), rot)), bevel=.025, holes=[circle(r * hole)[::-1]])


@pic('ratchet', '#8ab8ff', '#1d1448')
def _():
    with group((0, 0, .02), (0, 0, 20)):
        gear(.78, 11, gold(.25), loc=(-.4, 0, -.12))
        gear(.42, 7, metal('#b9a4ff', .22), loc=(.72, .02, .48), rot=(0, 14, 0))
        rod(.2, .5, steel(), (-.4, 0, -.12), (90, 0, 0))
        rod(.1, .5, steel(), (.72, 0, .48), (90, 0, 0))


@pic('camera', '#ffd37a', '#3b1450')
def _():
    with group((0, 0, -.1), (0, 0, 20)):
        box((2.1, .7, 1.25), gloss('#3a3355', .35, .4), bevel=.12)
        box((2.12, .72, .3), steel(), (0, 0, .42), bevel=.08)
        box((.7, .6, .32), gloss('#3a3355', .35, .4), (0, 0, .72), bevel=.08)
        rod(.56, .4, steel(), (0, -.45, -.08), (90, 0, 0), bevel=.05)
        rod(.46, .5, gloss(BLACK), (0, -.5, -.08), (90, 0, 0), bevel=.05)
        ball(.4, gloss('#5a3fd0', .04, 1), (0, -.62, -.08), (1, .4, 1))
        rod(.13, .14, gloss('#ff4a5f'), (-.75, 0, .66))
        box((.36, .1, .22), glow('#fff6dc', 14), (.72, -.36, .42), bevel=.03)


# ---------------------------------------------------------------------------- bells

@pic('ding', '#ffc15a', '#40154a')
def _():
    hand_bell(gold(.14), (0, 0, -.02), (6, 16, 0), 1.02)
    waves(glow('#ffe2a0', 2.6), (0, .8, 0), (1.45, 1.8), .014)


@pic('double_ding', '#ff9f8a', '#33124f')
def _():
    hand_bell(gold(.14), (-.72, .2, .05), (6, 22, 0), .78)
    hand_bell(metal('#f0b8ff', .16), (.72, -.1, -.12), (6, -20, 0), .78)


@pic('bell', '#ffa04f', '#2d0f3d', target=(0, 0, .02))
def _():
    hand_bell(metal(BRASS, .2), (0, 0, -.12), (3, 0, 0), 1.0)
    with group((0, .1, 1.18)):
        rod(.09, 3.2, wood('#7a4526'), rot=(0, 90, 0))
    for s in (-1, 1):
        box((.2, .2, 2.4), wood('#7a4526'), (s * 1.6, .1, .1), bevel=.03)


@pic('glass', '#9ad8ff', '#221450')
def _():
    def goblet(loc, rot):
        with group(loc, rot, .82):
            lathe([(0, -.95), (.42, -.95), (.4, -.91), (.05, -.86), (.045, -.25), (.2, -.12), (.42, .15), (.48, .5), (.42, .95), (.4, .95), (.455, .5), (.39, .17), (.17, -.07), (0, -.1)], glass('#ffffff', 0, 1.42), angle=60)
            lathe([(0, -.07), (.16, -.05), (.37, .19), (.43, .42), (0, .42)], jelly('#ff5f9a', .3), angle=60)
    goblet((-.52, 0, -.08), (0, 14, 0))
    goblet((.52, 0, -.08), (0, -14, 0))
    sparks(14, glow('#ffffff', 8), (0, 0, .62), .75, .015, seed=8)


@pic('chime', '#8df0e0', '#1b1a52')
def _():
    m = metal('#ffd98a', .16)
    box((2.5, .22, .2), wood('#8f4f2c'), (0, 0, 1.1), bevel=.05)
    for i in range(7):
        h = 1.75 - i * .17
        x = -1.02 + i * .34
        rod(.105, h, m, (x, 0, .85 - h / 2), bevel=.02)
        rod(.012, .3, steel(), (x, 0, .95))
    stick((1.75, -.5, .45), (.62, -.32, -.02), wood('#5d3522'), .045, .15, gloss('#ff5f86'))


@pic('triangle', '#ffb4df', '#251252')
def _():
    m = steel(.12)
    pts = [(-.12, 0, 1.0), (-.95, 0, -.62), (.95, 0, -.62), (.12, 0, .95)]
    with group((-.1, 0, .02), (0, 0, 12)):
        for a, b in zip(pts, pts[1:]):
            capsule(a, b, .085, m)
        tube([(0, 0, .8), (0, 0, 1.3), (0, 0, 1.7)], .012, gloss('#ff5f86'))
    capsule((1.55, -.4, .55), (.42, -.25, -.45), .05, m)
    ball(.1, gloss('#ff5f86'), (1.6, -.4, .6))


@pic('marimba', '#ff9f6a', '#321149')
def _():
    with group((0, .15, -.5), (28, 0, 0)):
        for i in range(8):
            box((.27, 1.75 - i * .13, .1), wood('#c4612f', scale=2.2), (-1.12 + i * .32, 0, .1), bevel=.03)
        for y in (-.42, .42):
            capsule((-1.4, y * 1.1, -.02), (1.4, y * .7, -.02), .05, gold())
    stick((-1.5, -.7, 1.15), (-.45, -.35, .02), wood('#e2b27a'), .035, .17, gloss('#6b7bff', .4))
    stick((1.55, -.7, 1.15), (.52, -.35, .02), wood('#e2b27a'), .035, .17, gloss('#6b7bff', .4))


@pic('kalimba', '#ffcf6b', '#3a1746')
def _():
    with group((0, 0, 0), (-8, 0, 0)):
        smooth_box((1.75, .5, 2.05), wood('#b96a34'), (0, .1, -.05), levels=4, crease=.42)
        rod(.3, .1, matte('#1c0d08'), (0, -.12, -.45), (90, 0, 0))
        ring(.31, .03, gold(), (0, -.17, -.45), (90, 0, 0))
        capsule((-.62, -.22, .52), (.62, -.22, .52), .045, steel())
        for i in range(9):
            h = .92 - abs(i - 4) * .1
            box((.085, .03, h + .3), steel(.15), (-.52 + i * .13, -.25, .52 - h / 2 + .15), (4, 0, 0), bevel=.012)


@pic('music_box', '#ffa9c9', '#2c1352')
def _():
    with group((0, 0, -.42), (0, 0, 24)):
        box((1.8, 1.15, .72), wood('#8b3f3a'), bevel=.05)
        box((1.62, .97, .1), gloss('#ffb7d0', .5), (0, 0, .36), bevel=.02)
        with group((0, .58, .4), (-24, 0, 0)):
            box((1.8, .1, 1.05), wood('#8b3f3a'), (0, 0, .5), bevel=.04)
        rod(.2, 1.15, gold(.2), (0, -.05, .5), (0, 90, 0))
        for i in range(34):
            a, x = i * 2.4, -.5 + i * .03
            ball(.026, gold(.1), (x, -.05 + .2 * math.cos(a), .5 + .2 * math.sin(a)), detail=10)
        for i in range(12):
            box((.055, .35, .03), steel(), (-.5 + i * .09, -.36, .5), bevel=.005)
        capsule((.92, 0, 0), (1.15, 0, 0), .04, gold())
        capsule((1.15, 0, 0), (1.15, 0, .35), .04, gold())
        ball(.09, gloss(WHITE), (1.22, 0, .37))


@pic('crystal', '#7de3ff', '#1c1259')
def _():
    m = jelly('#8fdcff', .25)
    for i, (x, h, r, a, y) in enumerate(((0, 1.95, .34, 0, 0), (-.42, 1.35, .26, -20, -.1), (.45, 1.5, .27, 18, .05), (-.8, .85, .2, -36, 0), (.86, .9, .2, 35, -.1), (.15, .8, .18, 8, -.4))):
        crystal(r, h, m, (x, y, FLOOR), (0, a, i * 40), seed=i)
    debris(10, [m], (0, 0, FLOOR), 1.5, .07, seed=3)


@pic('ping', '#ffd36a', '#34124f')
def _():
    with group((-.25, .1, -.02), (0, -34, 0)):
        rod(.86, .16, gloss('#ff3f55', .5, .1), (0, 0, .22), (90, 0, 0), bevel=.04)
        rod(.87, .08, wood('#d9a56a'), (0, 0, .22), (90, 0, 0), bevel=.02)
        box((.3, .14, .72), wood('#d9a56a'), (0, 0, -.92), bevel=.05)
    ball(.24, gloss('#ffffff', .25, .8), (1.15, -.4, .55))
    for i in range(4):
        ball(.13 - i * .025, glow('#fff0c0', 1.6 - i * .3), (1.42 + i * .2, -.35, .38 - i * .13 - i * i * .02), detail=16)


@pic('doorbell', '#8fb3ff', '#221050')
def _():
    with group((-.1, 0, 0), (0, 0, 18)):
        plate(rounded(1.15, 2.0, .3), .26, gold(.24), bevel=.07)
        rod(.4, .3, gloss('#2d2543'), (0, -.05, -.15), (90, 0, 0), bevel=.05)
        rod(.3, .38, glow('#fff2cf', 3), (0, -.08, -.15), (90, 0, 0), bevel=.08)
        for z in (.8, -.8):
            rod(.06, .3, steel(), (0, 0, z), (90, 0, 0), bevel=.02)
        for i in range(3):
            box((.5, .28, .045), gloss('#2d2543'), (0, -.02, .38 + i * .11), bevel=.012)
    arcs(glow('#ffe9b0', 4), (.05, -.2, -.15), (.85, 1.1, 1.35), 24, 0, .02)


@pic('arpeggio', '#ff8fd6', '#1c1156')
def _():
    colors = ['#ff5f8f', '#ff9a4f', '#ffd84f', '#6fe87a', '#4fc8ff', '#9a7bff']
    for i, c in enumerate(colors):
        h = .45 + i * .3
        box((.38, .5, h), jelly(c, .7), (-1.25 + i * .5, 0, FLOOR + h / 2), (0, 0, 14), .06)
        ball(.11, glow(c, 4), (-1.25 + i * .5, 0, FLOOR + h + .24))


@pic('sparkle', '#c7a0ff', '#1a1052')
def _():
    def twinkle(loc, s, c, rot=0):
        pts = []
        for i in range(8):
            a = math.pi * i / 4 + math.pi / 2
            r = s if i % 2 == 0 else s * .24
            pts.append((r * math.cos(a) * (.72 if i in (2, 6) else 1), r * math.sin(a)))
        plate(pts, .22 * s + .05, c, loc, (90, rot, 0), bevel=.05 * s)
    twinkle((-.12, 0, .02), 1.12, gloss('#ffe27a', .1, 1), 8)
    twinkle((.98, -.2, .6), .52, gloss('#ffffff', .1, 1), -10)
    twinkle((.92, 0, -.58), .36, gloss('#ff9ad8', .1, 1))
    twinkle((-1.12, .1, -.5), .42, gloss('#9fd4ff', .1, 1), 14)
    dust(30, glow('#fff2c0', 6), size=.02, seed=5)


@pic('harp', '#ffcf7f', '#2b1550')
def _():
    m = gold(.16)
    with group((0, 0, 0), (0, 0, -18)):
        tube([(-.7, 0, -.9), (-.85, 0, 0), (-.75, 0, .95), (-.45, 0, 1.18), (-.1, 0, .98), (.35, 0, .72), (.85, 0, 1.0)], .09, m)
        tube([(-.7, 0, -.92), (0, 0, -.55), (.5, 0, .2), (.85, 0, 1.0)], .15, wood('#a8552c'), radii=[1.1, 1, .8, .55])
        box((.6, .5, .14), m, (-.62, 0, -.95), bevel=.05)
        for i in range(9):
            t = (i + 1) / 10
            between((-.55 + 1.2 * t, 0, -.72 + 1.35 * t ** 1.35), (-.62 + 1.32 * t, 0, 1.12 - .62 * math.sin(t * 2.4) * .55), .011, glow('#fff1c8', 1.6), steps=8)


@pic('wind_chime', '#92f0c0', '#192153')
def _():
    rod(.62, .1, wood('#a8693a'), (0, 0, .78), bevel=.03)
    ring(.12, .025, steel(), (0, 0, 1.25), (90, 0, 0))
    for i in range(6):
        a = math.pi * i / 3 + .2
        x, y, h = .48 * math.cos(a), .48 * math.sin(a), 1.0 + .16 * (i % 3)
        between((0, 0, 1.13), (x, y, .82), .008, gloss(WHITE), steps=8)
        rod(.008, .3, gloss(WHITE), (x, y, .6), steps=8, bevel=0)
        with group((x, y, .5 - h / 2), (0, 5 * math.cos(a), 0)):
            rod(.085, h, metal(['#bfe9ff', '#ffd9a0', '#d9c6ff'][i % 3], .15), bevel=.015)
    rod(.008, 1.3, gloss(WHITE), (0, 0, .1), steps=8, bevel=0)
    ball(.17, wood('#a8693a'), (0, 0, .15))
    plate(circle(.24, squeeze=1.3), .05, wood('#a8693a'), (0, -.02, -.7))


@pic('desk_bell', '#ff9f9f', '#2a1350')
def _():
    with group((0, 0, -.62), (6, 0, 0), 1.25):
        lathe([(0, 0), (.95, 0), (.95, .07), (.86, .12), (0, .12)], gloss('#2c2440'), bevel=.015)
        lathe([(.86, .16), (.84, .32), (.74, .55), (.54, .76), (.28, .88), (0, .91)], gold(.1), angle=180)
        rod(.05, .2, steel(), (0, 0, .97))
        ball(.12, steel(.1), (0, 0, 1.08), (1, 1, .7))
    arcs(glow('#ffe6b0', 4), (0, 0, .2), (1.0, 1.2), 26, 90, .02)


@pic('cowbell', '#9fe07a', '#28184f')
def _():
    m = metal('#d98a3a', .28)
    with group((0, 0, .05), (4, 14, 24)):
        bm_pts = [(.95, -.85), (.55, .75), (.45, .85), (0, .86)]
        lathe(bm_pts, m, steps=4, rot=(0, 0, 45), scale=(1, .7, 1), bevel=.07, angle=20)
        ball(.17, metal('#6b4320', .3), (0, 0, -.85))
        tube([(-.3, 0, .8), (-.3, 0, 1.15), (.3, 0, 1.15), (.3, 0, .8)], .07, m, smooth=False)
        box((1.05, .8, .1), gloss('#ff4f66'), (0, 0, .42), bevel=.02)


@pic('sonar_ping', '#4fffb0', '#0b2a40')
def _():
    with group((0, 0, 0), (0, 0, -14)):
        rod(1.12, .3, gloss('#22303f', .3), (0, .1, 0), (90, 0, 0), bevel=.08)
        rod(.98, .31, gloss('#06281f', .12, 1), (0, .08, 0), (90, 0, 0), bevel=.01)
        g = glow('#4fffa8', 3)
        for R in (.32, .62, .92):
            ring(R, .012, g, (0, -.09, 0), (90, 0, 0))
        for a in (0, 90):
            with group((0, -.09, 0), (0, a, 0)):
                rod(.008, 1.84, g, bevel=0, steps=8)
        wedge = [(0, 0)] + [(.92 * math.cos(math.radians(a)), .92 * math.sin(math.radians(a))) for a in range(38, 84, 5)]
        plate(wedge, .012, glow('#2fd98a', 1.6), (0, -.085, 0), bevel=.002)
        for x, z, r in ((.42, .5, .07), (-.45, .25, .05), (-.2, -.58, .06)):
            ball(r, glow('#d8ffe9', 9), (x, -.1, z), (1, .4, 1))


@pic('two_tone', '#a0a8ff', '#22104f')
def _():
    def fork(loc, rot, m, s):
        with group(loc, rot, s):
            tube([(-.28, 0, 1.15), (-.28, 0, .1), (-.26, 0, -.2), (0, 0, -.36), (.26, 0, -.2), (.28, 0, .1), (.28, 0, 1.15)], .09, m)
            capsule((0, 0, -.36), (0, 0, -1.05), .08, m, .11)
    fork((-.58, 0, 0), (0, -14, 0), steel(.12), 1.0)
    fork((.62, -.1, -.12), (0, 14, 0), gold(.14), .84)
    arcs(glow('#d6d8ff', 4), (-.85, 0, .8), (.55, .75), 25, 100, .018)


# ---------------------------------------------------------------------------- punches

@pic('punch', '#ff7a5f', '#2f0f4a')
def _():
    boxing_glove('#f0263f', (.1, 0, 0), (0, 0, 18), 1.2)
    sparks(18, glow('#ffd98a', 9), (-1.05, -.1, .1), .9, .02, seed=9)


@pic('thwack', '#8edb7a', '#1b1c50')
def _():
    with group((-.2, 0, -.05), (0, 52, 0)):
        lathe([(0, 1.45), (.14, 1.42), (.2, 1.28), (.2, .7), (.13, .05), (.075, -.6), (.07, -1.1), (.12, -1.18), (.12, -1.26), (0, -1.28)], wood('#d9a05f', scale=2), angle=180)
        rod(.082, .55, gloss('#ff4f6b', .5), (0, 0, -.88))
    ball(.3, gloss('#fbfaf5', .5, .2), (.55, -.45, -.38))
    for s in (-1, 1):
        ring(.3, .014, gloss('#e0263f'), (.55 + s * .2, -.45, -.38), (0, 90, 0), .76)
    sparks(12, glow('#fff0b0', 8), (.75, -.1, .1), 1.0, .018, seed=2)


@pic('slap', '#ff8fb0', '#35104f')
def _():
    open_hand(gloss(SKIN, .42, .25), (0, 0, .02), (0, 12, 10), 1.12)
    arcs(glow('#ffd6e4', 4), (.15, .5, 0), (1.25, 1.5), 20, 5, .025)
    arcs(glow('#ffd6e4', 4), (.15, .5, 0), (1.25, 1.5), 20, 180, .025)


@pic('snare', '#ff9a4f', '#2f124f')
def _():
    drum(.98, .62, gloss('#e0304c', .15, 1), gloss('#fbf7ff', .5, .2), steel(.15), (0, .1, -.55), (14, 0, 12), 10)
    stick((-1.55, -.6, .95), (-.2, -.1, -.08), wood('#e5b880'), .045, .075)
    stick((1.55, -.6, .95), (.25, -.15, -.08), wood('#e5b880'), .045, .075)


@pic('jab', '#5fc4ff', '#1d1150')
def _():
    boxing_glove('#2f6bff', (-.15, 0, 0), (0, 0, 14), 1.0)
    for i, (z, l) in enumerate(((.42, .8), (.12, 1.15), (-.18, .9), (-.46, .6))):
        capsule((1.15 + i % 2 * .12, .3, z), (1.15 + l, .3, z), .022, glow('#cfeaff', 4), .004)


@pic('uppercut', '#ffd05f', '#33104d')
def _():
    boxing_glove('#8a3bff', (.05, 0, .1), (0, 90, 0), 1.1, '#ffd23f')
    for x, l in ((-.75, .7), (-.5, 1.0), (.55, 1.0), (.82, .6)):
        capsule((x, .35, -.2), (x, .35, -.2 - l), .02, glow('#fff0b8', 4), .004)


@pic('body_blow', '#ff8a6a', '#251048')
def _():
    with group((.35, 0, .02), (0, -9, 0)):
        rod(.52, 1.75, gloss('#b3263c', .35, .5), (0, 0, -.12), bevel=.13)
        for z in (.55, -.75):
            ring(.52, .035, gloss('#f4ecff'), (0, 0, z))
        for a in range(4):
            q = math.pi * a / 2 + .4
            between((.42 * math.cos(q), .42 * math.sin(q), .74), (0, 0, 1.3), .02, steel(), steps=10)
        rod(.02, .8, steel(), (0, 0, 1.6))
    with group((-1.0, -.35, -.05), (0, 0, 180), .72):
        boxing_glove('#ffb52e', (0, 0, 0), (0, 0, 0))
    sparks(12, glow('#ffe6a8', 9), (-.3, -.4, 0), .7, .018, seed=2)


@pic('karate_chop', '#ffb06b', '#30134b')
def _():
    w = wood('#d19a5c', along='x')
    for s in (-1, 1):
        broken_plank(w, 1.25, (s * -.03, 0, -.62), (0, s * 20, 0), s, 4 + s, .9, .14)
        box((.34, .9, .5), rock('#8d86a8', scale=3), (s * -1.25, .1, -.76), bevel=.03)
    with group((.3, -.25, .3), (0, -72, 0), .92):
        open_hand(gloss(SKIN, .42, .25), (0, 0, 0), (0, 0, 74), spread=.1)
    debris(12, [w], (0, -.1, -.4), .8, .05, seed=5, flat=.5)


@pic('whip', '#ff7f7f', '#2a0f45')
def _():
    m = gloss('#6b3420', .4, .5)
    pts = []
    for i in range(46):
        t = i / 45
        a = t * 4.2 * math.pi
        r = .92 - .42 * t
        pts.append((r * math.cos(a) - .1, -.3 * t, r * .8 * math.sin(a) - .05))
    pts += [(.9, -.4, .5), (1.6, -.4, .75), (2.0, -.4, .4)]
    tube(pts, .075, m, radii=[1.1 - .85 * i / len(pts) for i in range(len(pts))])
    capsule((.82, 0, -.05), (1.28, .1, -.85), .11, gloss('#2e1a30', .4))
    ball(.14, gold(), (1.3, .1, -.9))
    sparks(12, glow('#ffd6a0', 10), (2.0, -.4, .45), .6, .018, seed=2)


@pic('kick_drum', '#9a8bff', '#1a0f45')
def _():
    with group((0, .15, 0), (90, 0, 0)):
        rod(1.02, .85, gloss('#5a2fe0', .12, 1), bevel=.02)
        rod(.97, .9, gloss('#f7f3ff', .45, .3), bevel=.02)
        for s in (-1, 1):
            ring(1.02, .07, steel(.14), (0, 0, s * .42))
        for i in range(8):
            a = math.pi * i / 4 + .2
            box((.09, .16, .3), steel(), (1.08 * math.cos(a), 1.08 * math.sin(a), .32), (0, 0, 45 * i + 101), bevel=.02)
    plate(star(5, .5, .22), .05, gloss('#ff4f86'), (0, -.32, .02))
    for s in (-1, 1):
        capsule((s * .85, 0, -.6), (s * 1.3, -.3, FLOOR), .035, steel())


@pic('clap', '#ffd06f', '#3a134d')
def _():
    m = gloss(SKIN, .42, .25)
    open_hand(m, (-.36, 0, -.08), (0, 20, -58), .98, .4)
    open_hand(m, (.36, 0, -.08), (0, -20, 58), .98, .4, -1)
    sparks(16, glow('#fff0b0', 9), (0, 0, .5), 1.3, .02, seed=3, up=.8, inner=.6)


@pic('knockout', '#ffcf4f', '#300f55')
def _():
    letters('KO', gloss('#ff2f4f', .12, 1), 1.55, .45, (0, 0, -.08), (90, 0, 0), .07)
    for i in range(7):
        a = 2 * math.pi * i / 7 + .3
        plate(star(5, .2, .09), .07, gloss('#ffd83f', .12, 1), (1.62 * math.cos(a), .75 * math.sin(a), .72 + .1 * math.sin(a)), (90, 10 * i, 0), .02)
    ring(1.62, .008, glow('#ffe89a', 2), (0, 0, .72), (0, 0, 0), (1, .46, 1))


@pic('bone_crack', '#a8c0ff', '#1c1244')
def _():
    m = gloss('#f7efdc', .4, .3)
    for s in (-1, 1):
        with group((s * .12, 0, s * -.02), (0, s * 14 - 30, 0)):
            capsule((s * .15, 0, 0), (s * 1.0, 0, 0), .16, m, .19)
            for q in (-1, 1):
                ball(.25, m, (s * 1.12, 0, q * .19))
            for i in range(5):
                a = i * 1.26
                capsule((s * .15, .09 * math.cos(a), .09 * math.sin(a)), (s * (.0 + .05 * (i % 2)), .11 * math.cos(a), .11 * math.sin(a)), .05, m, .01)
    debris(9, [m], (0, 0, 0), .65, .05, seed=2)


@pic('axe_chop', '#9fdc7a', '#251a4d')
def _():
    with group((0, 0, -.62)):
        rod(.78, .76, wood('#7c4a2c', scale=2), bevel=.04)
        rod(.7, .79, wood('#dcb07a', scale=5), bevel=.02)
        for r in (.2, .38, .55):
            ring(r, .008, matte('#a87745'), (0, 0, .4))
    with group((.1, -.05, .32), (0, 38, 0)):
        rod(.065, 2.0, wood('#a8643a'), (0, 0, .62))
        plate([(-.12, -.18), (.14, -.18), (.14, .2), (-.12, .2), (-.42, .42), (-.6, .1), (-.58, -.25), (-.4, -.5)], .16, steel(.18), (0, 0, -.12), bevel=.03)
    debris(12, [wood('#dcb07a')], (-.1, -.2, 0), 1.0, .06, seed=6, flat=.35)


@pic('rimshot', '#ff9fc0', '#1f1150')
def _():
    drum(1.05, .5, gloss('#2fb7a8', .15, 1), gloss('#fbf7ff', .5, .2), gold(.16), (0, .2, -.62), (30, 0, 0), 10)
    capsule((1.75, -.75, .85), (-.35, .05, -.22), .055, wood('#e5b880'), .04)
    ball(.08, wood('#e5b880'), (-.4, .06, -.24))
    sparks(18, glow('#ffe6a8', 11), (.72, -.6, .02), .8, .018, seed=2, up=.6)


@pic('wet_slap', '#4fd0ff', '#151a55')
def _():
    m = gloss('#4a8dff', .1, 1)
    with group((0, 0, .05), (0, -20, 0)):
        lathe([(0, -1.05), (.16, -.95), (.36, -.55), (.44, -.05), (.36, .5), (.16, .92), (.09, 1.05)], m, rot=(0, 90, 0), scale=(1, .5, 1), angle=180)
        plate([(0, 0), (.55, .52), (.42, 0), (.55, -.52)], .08, gloss('#ff8a4f', .15, 1), (.98, 0, 0), bevel=.03)
        plate([(-.35, 0), (-.1, .42), (.35, .32), (.4, 0)], .07, gloss('#ff8a4f', .15, 1), (.02, 0, .36), bevel=.025)
        ball(.12, gloss(WHITE), (-.68, -.17, .12), (1, .5, 1))
        ball(.065, gloss(BLACK, .1, 1), (-.7, -.23, .12), (1, .5, 1))
        for i in range(3):
            tube([(-.3 + i * .28, -.23, .2), (-.38 + i * .28, -.245, 0), (-.3 + i * .28, -.23, -.2)], .012, gloss('#2a5fd0'))
    for i in range(14):
        a = i * 2.4
        ball(.035 + .035 * (i % 3), glass('#cfeeff', 0, 1.33), (1.45 * math.cos(a), -.2, .05 + 1.0 * math.sin(a)), detail=20)


@pic('pillow', '#b9c8ff', '#2a1a5c')
def _():
    with group((0, 0, -.25), (62, 0, 16)):
        smooth_box((2.5, 1.7, 1.15), soft('#e9e2ff'), levels=4, crease=.3)
        for s in (-1, 1):
            for q in (-1, 1):
                ball(.09, gloss('#a88bff', .2), (s * 1.02, q * .66, 0))
    rnd = random.Random(4)
    for i in range(9):
        with group((rnd.uniform(-1.6, 1.6), rnd.uniform(-.5, .4), rnd.uniform(.35, 1.15)), (rnd.uniform(-40, 40), rnd.uniform(0, 180), 0), .55):
            plate(circle(.28, squeeze=.34), .02, soft('#ffffff'), bevel=.006)
            capsule((-.36, -.02, 0), (.26, -.02, 0), .012, gloss('#d9d2f0'))


# ---------------------------------------------------------------------------- metal

@pic('smash', '#ff8f5a', '#2a0f42')
def _():
    with group((.1, 0, .12), (0, -34, 0)):
        rod(.08, 1.9, wood('#a8643a'), (0, 0, .75))
        with group((0, 0, -.2), (0, 90, 0)):
            rod(.36, 1.05, steel(.2), bevel=.06, steps=8)
            for s in (-1, 1):
                rod(.4, .12, gold(), (0, 0, s * .4), steps=8)
    ground_cracks(glow('#ff9a3f', 7), 10, 1.9, 3, center=(-.35, -.1))
    debris(18, [rock('#75708a')], (-.35, 0, FLOOR), 1.35, .1, seed=8, up=.7)


@pic('clank', '#a3b5ff', '#1f1442')
def _():
    def spanner(loc, rot, m, s=1.0):
        with group(loc, rot, s):
            box((.24, .13, 1.5), m, bevel=.05)
            for q in (-1, 1):
                pts = [(.36 * math.cos(math.radians(a)), .36 * math.sin(math.radians(a))) for a in range(90 + 38, 90 + 323, 12)]
                pts += [(.14, -.02), (0, -.12), (-.14, -.02)] if False else [(.13, .3), (.13, .02), (0, -.06), (-.13, .02), (-.13, .3)]
                plate(pts, .16, m, (0, 0, q * .92), (90, 0 if q > 0 else 180, 0), .035)
    spanner((0, .12, 0), (0, 40, 0), steel(.16))
    spanner((0, -.14, 0), (0, -40, 0), metal('#ffc58a', .2))
    sparks(24, glow('#ffd27a', 12), (0, -.25, 0), 1.1, .016, seed=2)


@pic('sword_clash', '#ff6fae', '#1f1149')
def _():
    sword((0, .1, .05), (0, 42, 0), .98)
    sword((0, -.12, .05), (0, -42, 0), .98)
    sparks(38, glow('#ffd36b', 14), (0, -.25, .1), 1.05, .015, seed=4)


@pic('shield_bash', '#6fa8ff', '#1b1147')
def _():
    out = [(-.88, .8), (-.4, .92), (0, 1.05), (.4, .92), (.88, .8), (.86, .1), (.66, -.5), (.3, -.92), (0, -1.12), (-.3, -.92), (-.66, -.5), (-.86, .1)]
    with group((0, 0, .02), (-4, 0, 22)):
        plate(out, .2, gold(.2), bevel=.07)
        plate([(x * .86, z * .86) for x, z in out], .28, gloss('#3f5bff', .15, 1), bevel=.05)
        plate([(x * .86, z * .86) for x, z in out if x >= 0], .3, gloss('#f4f1ff', .2, .8), bevel=.05)
        ball(.24, gold(.12), (0, -.14, .02), (1, .6, 1))
        ring(.34, .035, gold(.15), (0, -.14, .02), (90, 0, 0))
    sparks(14, glow('#ffe3a0', 10), (-1.0, -.2, .3), .8, .018, seed=6)


@pic('frying_pan', '#ffb35f', '#311049')
def _():
    with group((-.2, 0, .05), (-22, -28, 0)):
        with group((0, 0, 0), (90, 0, 0)):
            lathe([(0, .0), (.82, 0), (1.0, .26), (1.04, .26), (.88, -.06), (0, -.07)], metal('#4b4660', .3), angle=50)
        box((.95, .1, .19), gloss('#22182e', .35), (1.5, -.12, 0), bevel=.05)
        rod(.05, .12, steel(), (1.12, -.12, 0), (90, 0, 0))
        ball(.52, gloss('#ffffff', .3, .7), (-.05, -.03, 0), (1.1, .12, .95))
        ball(.22, gloss('#ffb01f', .12, 1), (0, -.08, .04), (1, .5, 1))


def anvil(m, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    with group(loc, rot, scale):
        box((1.45, .62, .34), m, (.12, 0, .62), bevel=.05)
        with group((-.6, 0, .66), (0, -90, 0)):
            rod(.24, .85, m, (0, 0, .35), r2=.03, bevel=.02, scale=(.55, 1.1, 1))
        box((.62, .46, .6), m, (.05, 0, .2), bevel=.08)
        box((1.15, .72, .26), m, (.05, 0, -.16), bevel=.08)


@pic('anvil_ring', '#ff9a4a', '#250f40')
def _():
    anvil(metal('#7f7a96', .3), (0, 0, -.68), (0, 0, 18), 1.12)
    with group((.62, -.1, .72), (0, 58, 0), .7):
        rod(.075, 1.7, wood('#a8643a'), (0, 0, .75))
        box((.95, .4, .42), steel(.18), bevel=.06)
    box((.62, .2, .07), glow('#ff7a2a', 7), (.12, -.12, .22), (0, 0, 18), .02)
    sparks(26, glow('#ffc25a', 13), (.3, -.2, .3), 1.05, .014, seed=5, up=.7)


@pic('chain', '#9fb0d9', '#24154a')
def _():
    m = steel(.18)
    with group((0, 0, 0), (0, 32, 0)):
        for i in range(5):
            tube([(-.2, 0, .32), (-.2, 0, -.32), (0, 0, -.5), (.2, 0, -.32), (.2, 0, .32), (0, 0, .5)], .095, m if i % 2 else gold(.2), closed=True, loc=(0, 0, -1.46 + i * .73), rot=(0, 0, 90 * (i % 2) + 20))


@pic('gong', '#ffa53f', '#3a0f35')
def _():
    r = gloss('#c22a3a', .2, .9)
    for s in (-1, 1):
        rod(.09, 2.5, r, (s * 1.35, .1, .1))
        box((.2, .9, .12), r, (s * 1.35, .1, FLOOR + .06), bevel=.03)
    capsule((-1.65, .1, 1.18), (1.65, .1, 1.18), .1, r)
    with group((0, 0, .02), (90, 0, 0)):
        lathe([(0, .16), (.2, .15), (.27, .06), (.55, .03), (.85, .02), (.93, -.02), (.95, -.18), (.9, -.18), (.88, -.06), (0, -.06)], gold(.24), angle=50)
        ring(.62, .012, metal('#a86a1c', .3), (0, 0, .035))
    for s in (-1, 1):
        between((s * .5, 0, .78), (s * .6, .1, 1.18), .02, gloss(WHITE), steps=10)
    stick((1.5, -1.0, -.75), (.3, -.55, -.1), wood('#5d3522'), .05, .2, soft('#f6e6d0'))


@pic('tin_can', '#ff9f8a', '#22184f')
def _():
    with group((0, 0, -.05), (0, 62, 24)):
        lathe([(0, -.85), (.55, -.85), (.58, -.8), (.55, -.76), (.55, .76), (.58, .8), (.55, .85), (.5, .85), (.5, -.75), (0, -.76)], steel(.16), angle=30)
        rod(.558, 1.1, gloss('#e8323f', .25, .6), bevel=.005)
        rod(.562, .4, gloss('#fff3dc', .3, .5), bevel=.005)
        with group((.42, 0, .93), (0, 70, 0)):
            lathe([(0, 0), (.5, 0), (.52, .03), (.5, .05), (0, .04)], steel(.12), loc=(-.5, 0, 0), angle=30)
    sparks(8, glow('#fff0d0', 6), (1.0, -.2, -.3), .7, .015, seed=3)


@pic('metal_pipe', '#8fd0ff', '#1c1647')
def _():
    def pipe(loc, rot, h, m, r=.17):
        with group(loc, rot):
            lathe([(r, -h / 2), (r, h / 2), (r * .72, h / 2), (r * .72, -h / 2), (r, -h / 2)], m, angle=40, bevel=.012)
            for s in (-1, 1):
                lathe([(r * 1.35, -.1), (r * 1.35, .1), (r * .72, .1), (r * .72, -.1), (r * 1.35, -.1)], m, (0, 0, s * (h / 2 - .1)), angle=40, bevel=.015)
    pipe((-.15, 0, .1), (0, 56, 14), 2.5, steel(.12))
    pipe((.55, .3, -.8), (90, 0, 64), 2.0, metal('#9aa0b8', .22))
    arcs(glow('#d6ecff', 4), (1.0, -.1, -.6), (.4, .6, .8), 28, 20, .018)


@pic('blade_draw', '#ff7f9f', '#1a0f3c')
def _():
    with group((0, 0, 0), (0, 58, 0)):
        blade = [(-.075, -.2), (.075, -.2), (.085, 1.0), (.02, 1.42), (-.06, 1.1)]
        plate(blade, .04, metal('#eef2ff', .08), bevel=.018)
        rod(.24, .05, gold(), (0, 0, -.22), scale=(1, .8, 1), bevel=.015)
        rod(.085, .72, gloss('#2b1c4a', .5), (0, 0, -.62))
        for i in range(5):
            box((.1, .19, .1), gloss('#ff4f7f', .4), (0, 0, -.38 - i * .125), (0, 45, 0), bevel=.01)
        ball(.09, gold(), (0, 0, -.99))
    with group((.12, .25, -.34), (0, 58, 0)):
        rod(.12, 1.7, gloss('#4a1230', .1, 1), (0, 0, .62), bevel=.05, scale=(1, .7, 1))
    capsule((-.2, -.3, .28), (1.3, -.3, 1.1), .008, glow('#ffffff', 16), .002)


@pic('ricochet', '#ffb84f', '#22114a')
def _():
    with group((1.15, .1, -.1), (0, -24, 0)):
        box((.22, 1.3, 2.3), steel(.26), bevel=.05)
        for z in (-.85, .85):
            ball(.07, steel(.1), (-.12, -.45, z))
    with group((-.62, -.2, .52), (0, -52, 0)):
        lathe([(0, -.42), (.17, -.42), (.18, .1), (.13, .36), (.05, .52), (0, .54)], metal(COPPER, .14), angle=50)
        ring(.18, .02, gold(), (0, 0, -.25))
    capsule((-.32, -.2, .3), (.85, -.15, -.28), .02, glow('#ffd98a', 6), .05)
    capsule((-.9, -.3, -.92), (.82, -.15, -.32), .008, glow('#ffd98a', 4), .035)
    sparks(26, glow('#ffc25a', 14), (.9, -.2, -.3), .85, .015, seed=2)


# ---------------------------------------------------------------------------- arcade

@pic('coin', '#9a6bff', '#190c42')
def _():
    with group((0, 0, .06), (90, 0, 20)):
        g = metal('#ffc42e', .2)
        rod(1.02, .2, g, bevel=.05)
        ring(.87, .05, g, (0, 0, .1))
        plate(star(5, .6, .28), .14, metal('#ffe39a', .14), (0, 0, .12), (0, 0, 0), .03)
    dust(26, glow('#ffe08a', 7), size=.022, seed=2)


@pic('laser', '#ff5fd0', '#120c42')
def _():
    m = gloss('#f3f0ff', .15, 1)
    with group((.6, 0, -.05), (0, 0, 10)):
        blob([(0, 0, .15, .36), (.3, 0, .15, .38), (.55, 0, .13, .3), (-.25, 0, .15, .28)], m)
        plate([(.2, .02), (.55, .02), (.75, -.85), (.38, -.9)], .28, gloss('#7a3bff', .2, .9), bevel=.08)
        rod(.12, .8, steel(.15), (-.75, 0, .16), (0, 90, 0))
        for i in range(3):
            ring(.24 - i * .045, .045, gloss('#ff4fa0', .1, 1), (-.55 - i * .24, 0, .16), (0, 90, 0))
        plate([(.3, .42), (.85, .72), (.72, .3)], .08, gloss('#ff4fa0', .1, 1), bevel=.025)
    capsule((-.62, 0, .12), (-3.6, .1, .24), .055, glow('#ff6fe0', 14))
    ball(.17, glow('#ffd0f6', 10), (-.62, 0, .12))


@pic('retro', '#ff8f5f', '#251050')
def _():
    with group((0, 0, -.62), (0, 0, 20)):
        box((1.75, 1.35, .5), gloss('#37304f', .3), bevel=.1)
        rod(.36, .14, gloss('#1b1628'), (-.3, 0, .28), bevel=.05)
        capsule((-.3, 0, .25), (-.12, -.05, 1.1), .085, steel(.15))
        ball(.31, gloss('#ff2f4a', .08, 1), (-.08, -.06, 1.3))
        rod(.19, .16, gloss('#ffd23f', .12, 1), (.5, -.22, .3), bevel=.06)
        rod(.19, .16, gloss('#4fc8ff', .12, 1), (.5, .3, .3), bevel=.06)


@pic('blip', '#5fffd0', '#0d1a48')
def _():
    g = jelly('#5fffc8', 1.5)
    box(.56, g, (0, 0, .05), (0, 0, 22), .05)
    for i, s in enumerate((.95, 1.35, 1.75)):
        plate(rounded(s, s, .06), .03, glow('#5fffc8', 2.2 - i * .6), (0, .3 + i * .25, .05), bevel=.008, holes=[[(x, z) for x, z in rounded(s - .07, s - .07, .04)][::-1]])


@pic('jump', '#6fd0ff', '#1f1657')
def _():
    def pad(x, z, c):
        box((.95, .8, .26), gloss(c, .2, .9), (x, 0, z), bevel=.08)
        box((.97, .82, .1), gloss('#f7f4ff', .25, .7), (x, 0, z + .12), bevel=.04)
    pad(-1.15, -.82, '#ff6f8f')
    pad(.05, -.35, '#ffb84f')
    pad(1.25, .12, '#6fdc7a')
    ball(.27, gloss('#7a4bff', .1, 1), (.62, -.1, .98))
    for i in range(6):
        t = i / 6
        ball(.045 + .02 * t, glow('#e4d8ff', 2.5), (.05 + .5 * t, -.1, .05 + 1.05 * t - .18 * t * t), detail=14)


@pic('power_up', '#ffd95f', '#331054')
def _():
    plate(ARROW_UP, .42, gloss('#ffcf2e', .1, 1), (0, 0, .05), (90, 0, 0), .08, .98)
    ring(1.25, .025, glow('#ffe89a', 4), (0, 0, .05), (74, 12, 0))
    ring(1.25, .025, glow('#ff9ad8', 4), (0, 0, .05), (74, -40, 0))
    dust(16, glow('#fff0b0', 6), size=.022)


@pic('combo', '#ff7fb8', '#1d0f52')
def _():
    letters('x3', gloss('#ffd83f', .1, 1), 1.75, .5, (0, -.1, 0), (90, 0, -8), .07)
    letters('x3', gloss('#ff3f7f', .2, .8), 1.75, .3, (.12, .35, -.1), (90, 0, -8), .1)
    for i, (z, x) in enumerate(((.95, -1.2), (.7, -1.55), (.45, -1.3))):
        capsule((x, .2, z - .3), (x - .7, .2, z - .3), .035, glow('#ffd0e6', 4), .005)


@pic('zap', '#ffe25f', '#260f57')
def _():
    plate(BOLT, .34, gloss('#ffd61f', .1, 1), (0, -.05, .02), (90, 8, 0), .07, 1.05)
    rnd = random.Random(5)
    for s in (-1, 1):
        for k in range(2):
            pts, x, z = [], s * .5, .5 - k * .9
            for i in range(6):
                pts.append((x, .1, z))
                x += s * rnd.uniform(.14, .26)
                z += rnd.uniform(-.22, .22)
            tube(pts, .018, glow('#fff2a8', 8), smooth=False, radii=[1.4 - i * .24 for i in range(6)])


@pic('pixel_boom', '#ff9f4f', '#2a0f4d')
def _():
    rnd = random.Random(7)
    mats = [glow('#fff3b0', 4), gloss('#ffd23f', .2), gloss('#ff8a2a', .2), gloss('#ff4a3a', .2), gloss('#8a2a5a', .3)]
    for x in range(-7, 8):
        for z in range(-6, 7):
            for y in (-1, 0, 1):
                d = math.sqrt(x * x * .8 + z * z + y * y * 3) + rnd.uniform(-1.1, 1.1)
                if d < 5.4 and (y == -1 or d > 3.4):
                    box(.165, mats[min(4, int(d / 1.15))], (x * .17, y * .17 - (.17 if d < 2 else 0), z * .17), bevel=.012)
    for i in range(16):
        a = i * 2.4
        r = 1.25 + .5 * rnd.random()
        box(.13 * rnd.uniform(.5, 1), rnd.choice(mats[1:4]), (r * 1.15 * math.cos(a), rnd.uniform(-.4, .3), r * .85 * math.sin(a)), bevel=.01)


@pic('damage', '#ff6f7f', '#2d0b3a')
def _():
    left = [r[:5] if i % 2 else r[:4] for i, r in enumerate(PIXEL_HEART)]
    right = ['.' * len(l) + r[len(l):] for l, r in zip(left, PIXEL_HEART)]
    c = {'a': gloss('#ff3550', .15), 'b': gloss('#ffd3da', .15), 'c': gloss('#b3122f', .2)}
    voxels([l.ljust(9, '.') for l in left], c, .215, .34, (-.13, 0, .02), (0, -9, 10))
    voxels(right, c, .215, .34, (.13, 0, -.02), (0, 9, 10))
    rnd = random.Random(2)
    for i in range(9):
        box(.09, c['a'], (rnd.uniform(-.5, .5), -.3, rnd.uniform(-1.0, -.5)), (0, rnd.uniform(0, 90), 0), .01)


@pic('level_up', '#8fff9a', '#12204d')
def _():
    chevron = [(0, .42), (.95, -.3), (.95, -.68), (0, .02), (-.95, -.68), (-.95, -.3)]
    for i, c in enumerate(('#2fbf6a', '#5fe07a', '#d8ff7a')):
        plate(chevron, .3, gloss(c, .12, 1), (0, .3 - i * .22, -.5 + i * .56), bevel=.07, scale=.98 - i * .13)
    dust(22, glow('#d8ffb8', 6), size=.022, seed=4)


@pic('glitch', '#6fe0ff', '#150b3f')
def _():
    rnd = random.Random(9)
    for i in range(9):
        z = -.84 + i * .21
        off = rnd.choice((0, 0, .12, -.18, .34, -.36))
        for dx, dy, m in ((-.09, .12, glow('#ff2f7f', 2.6)), (.09, .16, glow('#2fe8ff', 2.6)), (0, 0, gloss('#efeaff', .12, 1))):
            box((1.5, 1.1 if dx == 0 else .9, .19), m, (off + dx * 1.6, dy, z + .05), (0, 0, 26 if dx == 0 else 26), .012)


@pic('menu_select', '#a78fff', '#170f45')
def _():
    with group((.12, 0, 0), (0, 0, 14)):
        for i, z in enumerate((.72, .08, -.56)):
            on = i == 1
            plate(rounded(2.05, .5, .16), .16, gloss('#ff4f9a' if on else '#4a3f8a', .15, .9), (.12 if on else 0, -.15 if on else 0, z), bevel=.05)
            capsule((-.55 + (.12 if on else 0), -.26 if on else -.1, z), (.35 + (.12 if on else 0) - i * .12, -.26 if on else -.1, z), .05, gloss(WHITE if on else '#9a90d0'))
        plate([(-.2, .22), (.22, 0), (-.2, -.22)], .16, gloss('#ffe04f', .1, 1), (-1.28, -.2, .08), bevel=.05)


@pic('arcade_crit', '#ff9f3f', '#1d0e52')
def _():
    side = [(-.55, -1.0), (.5, -1.0), (.5, 1.05), (-.32, 1.05), (-.42, .72), (-.2, .62), (-.32, -.02), (-.62, -.14)]
    with group((0, 0, 0), (0, 0, -34)):
        plate(side, .98, gloss('#4a2fd0', .2, .8), rot=(90, 0, 90), bevel=.03)
        for s in (-1, 1):
            plate(side, .06, gloss('#ff4f8f', .2, .8), (s * .5, 0, 0), (90, 0, 90), .02, 1.03)
        with group((0, -.0, 0)):
            box((.76, .05, .52), glow('#7af0ff', 2.6), (0, -.3, .32), (-10, 0, 0), .02)
            box((.84, .05, .26), glow('#ffd23f', 4), (0, -.42, .88), (14, 0, 0), .02)
            capsule((-.22, -.52, -.05), (-.22, -.56, .14), .025, steel())
            ball(.07, gloss('#ff2f4a', .1, 1), (-.22, -.57, .18))
            for i in range(3):
                ball(.045, gloss(['#ffd23f', '#4fff9a', '#ff7ad8'][i], .1, 1), (.05 + i * .13, -.52, -.04), (1, 1, .6))


@pic('charge_shot', '#5fb0ff', '#150f52')
def _():
    ball(.5, glow('#d9f2ff', 5), (0, 0, .05))
    ball(.66, jelly('#5fb8ff', .6), (0, 0, .05))
    for i, (r, a, b) in enumerate(((.95, 70, 20), (1.15, 62, -36), (1.35, 80, 60))):
        ring(r, .022, glow('#8fd4ff', 4), (0, 0, .05), (a, b, 0))
    rnd = random.Random(3)
    for i in range(26):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(1.0, 1.9)
        p = (r * 1.1 * math.cos(a), rnd.uniform(-.3, .3), .05 + r * .75 * math.sin(a))
        capsule(p, (p[0] * .82, p[1], .05 + (p[2] - .05) * .82), .006, glow('#d9f0ff', 6), .02)


# ---------------------------------------------------------------------------- funny

@pic('pop', '#ff9fd8', '#26105a')
def _():
    balloon('#ff3f6f', (-.05, -.1, .25), 1.2)
    balloon('#ffc72e', (-1.12, .5, .1), .85)
    balloon('#5f8bff', (1.1, .5, .0), .85)


@pic('bubble', '#4fd8ff', '#2a1370')
def _():
    rim = glow('#d6f6ff', 1.4)
    for x, y, z, r in ((-.2, 0, .1, .85), (.95, -.3, -.4, .4), (.8, .3, .75, .28), (-1.2, -.2, -.55, .33), (-1.25, .4, .7, .2), (1.55, .2, .15, .16)):
        ball(r, glass('#ffffff', 0, 1.14), (x, y, z))
        ring(r * .985, .005, rim, (x, y, z), (90, 0, 0))
        ball(r * .1, glow('#ffffff', 3), (x - r * .45, y - r * .72, z + r * .5), (1.5, .3, 1), (0, 35, 0))


@pic('oof', '#ffb03f', '#321053')
def _():
    for i, (ch, c) in enumerate((('O', '#ff5f4f'), ('O', '#ffcf2e'), ('F', '#4fb8ff'))):
        letters(ch, gloss(c, .1, 1), 1.35, .45, (-1.02 + i * 1.02, -.1 * i, [.12, -.12, .08][i]), (90, [-9, 5, 12][i], 0), .09)


@pic('bonk', '#ffd86f', '#2f1458')
def _():
    with group((.15, 0, .18), (0, -40, 0)):
        rod(.085, 1.7, gloss('#ffcf4f', .2, .8), (0, 0, -.85))
        with group((0, 0, .05), (0, 90, 0)):
            rod(.5, 1.0, gloss('#ff4055', .12, 1), bevel=.12)
            for s in (-1, 1):
                rod(.54, .16, gloss('#ffd23f', .12, 1), (0, 0, s * .46), bevel=.06)
    for x, z, s in ((-1.35, -.35, .24), (-1.55, .25, .16), (-1.0, -.78, .15)):
        plate(star(5, s, s * .45), .08, gloss('#ffe04f', .1, 1), (x, -.2, z), (90, 20 * x, 0), .02)


@pic('boing', '#7fff9f', '#1a1a58')
def _():
    n, turns = 150, 6
    pts = [(.52 * math.cos(2 * math.pi * turns * i / n), .52 * math.sin(2 * math.pi * turns * i / n), -.92 + 1.45 * i / n) for i in range(n + 1)]
    with group((0, 0, 0), (0, 7, 0)):
        tube(pts, .065, steel(.12))
        rod(.68, .14, gloss('#7a4bff', .15, 1), (0, 0, -.95), bevel=.05)
        rod(.68, .14, gloss('#7a4bff', .15, 1), (0, 0, .58), bevel=.05)
        ball(.36, gloss('#ff4f8f', .1, 1), (.05, 0, 1.12))


@pic('quack', '#36c9ff', '#221057')
def _():
    y = gloss('#ffd21f')
    with group((0, 0, .02), (0, 0, -14)):
        blob([(0, 0, -.35, .62), (.3, 0, -.3, .5), (-.45, 0, -.25, .42), (-.74, 0, -.02, .2)], y)
        ball(.44, y, (.38, 0, .42))
        ball(.2, gloss('#ff7a1a'), (.86, 0, .36), (1, .95, .38))
        for s in (-1, 1):
            ball(.08, gloss('#15101c', .1, 1), (.6, s * .36, .55))
            ball(.024, glow('#ffffff', 3), (.64, s * .43, .59))
        ball(.3, y, (-.05, -.5, -.28), (1.3, .35, .75), (0, -15, 10))


@pic('squeaky_toy', '#ff9fb0', '#241256')
def _():
    m = gloss('#ff5f8a', .15, 1)
    with group((0, 0, .02), (0, -24, 8)):
        blob([(x * .12, 0, 0, .26) for x in range(-6, 7)] + [(s * .92, 0, q * .24, .36) for s in (-1, 1) for q in (-1, 1)], m)
        for i in range(3):
            ring(.265, .035, gloss(['#ffd23f', '#5fd8ff', '#ffd23f'][i], .15, 1), (-.28 + i * .28, 0, 0), (0, 90, 0))
    arcs(glow('#ffd8e4', 4), (.9, -.2, .55), (.45, .65), 28, 40, .018)


@pic('toy_hammer', '#ffc04f', '#2a1259')
def _():
    with group((.1, 0, .22), (0, -32, 0)):
        rod(.09, 1.6, gloss('#ffd23f', .15, 1), (0, 0, -.9))
        rod(.24, .3, gloss('#3f8bff', .15, 1), (0, 0, 0), (0, 90, 0))
        for s in (-1, 1):
            for i in range(4):
                ring(.33, .07, gloss(['#ff3f5f', '#ffffff'][i % 2], .15, 1), (s * (.2 + i * .115), 0, 0), (0, 90, 0))
            rod(.45, .16, gloss('#ff3f5f', .12, 1), (s * .72, 0, 0), (0, 90, 0), bevel=.06)


@pic('raspberry', '#ff7fa8', '#2f0f46')
def _():
    m = jelly('#ff1f5a', .12)
    with group((0, 0, .0), (0, 14, 0)):
        for j in range(8):
            z = .62 - j * .22
            r = .68 * math.sin(math.acos(max(-1, min(1, (z + .12) / 1.02)))) * (1 if z > -.2 else .92)
            n = max(1, round(2 * math.pi * r / .3))
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (j % 2)) / n
                ball(.175, m, (r * math.cos(a), r * math.sin(a), z), detail=22)
        ball(.6, m, (0, 0, -.1), (1, 1, 1.25))
        for i in range(6):
            a = math.pi * i / 3
            with group((0, 0, .82), (0, 0, math.degrees(a))):
                ball(.3, gloss('#4fc85a', .3), (.27, 0, 0), (1.1, .5, .16), (0, 18, 0))
        capsule((0, 0, .82), (.08, 0, 1.18), .045, gloss('#4fc85a', .3))


def slide_whistle(up):
    c = '#ff5f7f' if not up else '#3fc8a8'
    with group((-.25, 0, 0), (0, 48 if up else 132, 0)):
        rod(.2, 1.7, gloss(c, .12, 1), (0, 0, .1), bevel=.05)
        box((.2, .3, .16), gloss(BLACK), (-.12, -.1, -.45), bevel=.02)
        rod(.045, .9, steel(.12), (0, 0, 1.3))
        ring(.15, .045, gold(), (0, 0, 1.85), (90, 0, 0))
        rod(.16, .3, gloss(WHITE), (0, 0, -.85), bevel=.05)
    z = 1 if up else -1
    pts = [(.35 + .38 * i, -.2, z * (-.75 + .2 * i + .06 * i * i)) for i in range(5)]
    tube(pts, .045, glow('#fff0c0', 4), radii=[.2, .5, .8, 1, 1])
    a = pts[-1]
    plate([(0, .22), (.17, -.1), (-.17, -.1)], .06, glow('#fff0c0', 4), a, (90, 35 if up else 145, 0), .015)


@pic('slide_down', '#ff9f7f', '#27105a')
def _():
    slide_whistle(False)


@pic('slide_up', '#7fe8ff', '#1b165c')
def _():
    slide_whistle(True)


@pic('plop', '#5fb8ff', '#141a5a', floor_rough=.1)
def _():
    m = glass('#d8f0ff', 0, 1.33)
    lathe([(0, 1.12), (.03, 1.02), (.1, .8), (.24, .5), (.32, .26), (.28, .02), (.14, -.1), (0, -.13)], jelly('#5fb8ff', .25), angle=180)
    for i, r in enumerate((.5, .95, 1.45)):
        ring(r, .055 - i * .012, m, (0, 0, FLOOR + .02), scale=(1, .8, 1))
    lathe([(.42, 0), (.2, .06), (.08, .26), (.05, .42), (0, .46)], m, (0, 0, FLOOR), angle=180)


@pic('rubber_band', '#ffb05f', '#221258')
def _():
    def band(c, w, h, loc, rot, phase):
        pts = [(w * math.cos(a) * (1 + .09 * math.sin(3 * a + phase)), .16 * math.sin(2 * a + phase), h * math.sin(a) * (1 + .1 * math.cos(2 * a + phase))) for a in (2 * math.pi * i / 16 for i in range(16))]
        tube(pts, .055, gloss(c, .3, .7), True, loc, rot)
    band('#ff4f6f', 1.1, .75, (-.1, 0, .05), (0, 12, 0), 0)
    band('#ffd23f', .8, .85, (.35, -.25, -.02), (0, -30, 12), 1.5)
    band('#5fd08a', .95, .5, (-.2, .3, .0), (0, -20, -10), 3)


@pic('boop', '#ffa8c8', '#2a165a')
def _():
    f = soft('#ffffff')
    with group((0, 0, .02), (6, 0, 0)):
        blob([(0, .1, -.35, .72), (-.45, 0, .28, .36), (-.16, 0, .5, .38), (.2, 0, .5, .38), (.48, 0, .28, .36), (0, .2, -.9, .6)], f)
        p = gloss('#ff7fa0', .35, .6)
        blob([(0, -.52, -.32, .24), (-.18, -.46, -.42, .2), (.18, -.46, -.42, .2)], p)
        for x, z in ((-.52, .22), (-.18, .5), (.2, .5), (.54, .22)):
            ball(.145, p, (x, -.32, z), (1, .6, 1.15))


@pic('clown_horn', '#ffdf5f', '#3a0f55')
def _():
    with group((-.1, 0, .05), (0, 0, 20)):
        with group((0, 0, 0), (0, -76, 0)):
            lathe([(.1, -.35), (.1, .2), (.16, .55), (.32, .9), (.68, 1.2), (.7, 1.22), (.64, 1.2), (.28, .88), (.1, .5)], gold(.12), angle=60)
        tube([(.3, 0, -.08), (.62, 0, -.18), (.85, 0, .12), (.62, 0, .34), (.45, 0, .1), (.75, 0, -.1), (1.05, 0, -.1)], .075, gold(.14))
        ball(.42, gloss('#ff2f4a', .12, 1), (1.42, 0, -.12), (1.15, 1, 1))
    arcs(glow('#fff0b0', 4), (-1.05, 0, .32), (.55, .75), 26, 168, .02)


@pic('cartoon_bite', '#8fe07a', '#2a1558')
def _():
    m = gloss('#ff3346', .1, 1)
    o = ball(.92, m, (0, 0, -.08), (1, 1, .94))
    for x, z, r in ((.8, .3, .37), (.86, -.12, .37), (.6, .66, .28), (.66, -.52, .28)):
        cut = ball(r, m, (x, -.1, z), (1, 3.2, 1))
        cut.hide_render = True
        b = o.modifiers.new('bite', 'BOOLEAN')
        b.object, b.operation, b.solver = cut, 'DIFFERENCE', 'EXACT'
    ball(.875, gloss('#fff3d0', .4, .3), (-.005, 0, -.08), (.86, .97, .92))
    capsule((0, 0, .72), (.1, 0, 1.12), .05, wood('#6b4326'))
    ball(.26, gloss('#5fc850', .25), (.34, 0, 1.0), (1.2, .5, .22), (0, -22, 0))


@pic('meow_synth', '#6ff0ff', '#1d1052')
def _():
    m = gloss('#eceaff', .15, .9)
    with group((0, 0, -.05), (0, 0, 12)):
        smooth_box((1.9, 1.35, 1.55), m, levels=4, crease=.4)
        for s in (-1, 1):
            with group((s * .55, 0, .78), (0, s * 14, 0)):
                rod(.3, .55, m, r2=.03, steps=4, bevel=.04, scale=(1, .6, 1))
                rod(.18, .4, gloss('#ff7ab8', .2), (0, -.09, -.03), r2=.02, steps=4, scale=(1, .6, 1))
            for k in range(2):
                capsule((s * .62, -.62, -.22 - k * .16), (s * 1.12, -.6, -.14 - k * .24), .015, steel())
        plate(rounded(1.35, .85, .26), .1, gloss('#15102a', .08, 1), (0, -.62, .02), bevel=.04)
        for s in (-1, 1):
            arcs(glow('#5ffff0', 5), (s * .3, -.69, 0), (.14,), 80, 90, .035)
        tube([(-.14, -.69, -.2), (-.07, -.69, -.27), (0, -.69, -.2), (.07, -.69, -.27), (.14, -.69, -.2)], .022, glow('#ff8ad0', 5))


# ---------------------------------------------------------------------------- bass

@pic('bass', '#a05fff', '#140b3a')
def _():
    with group((0, .2, .02), (0, 0, 16)):
        box((2.1, .8, 2.1), gloss('#2b2342', .35, .4), (0, .35, 0), bevel=.1)
        speaker((0, -.12, 0), (90, 0, 0), .92, '#3a2f5e', metal('#b98fff', .2))


@pic('sub_drop', '#5f7bff', '#0f0a3c')
def _():
    speaker((0, 0, -.78), (0, 0, 0), 1.25, '#2e2a55', metal('#8f9fff', .2))
    ball(.36, gloss('#ffffff', .08, 1), (0, 0, .62))
    for i in range(4):
        ring(.42 + i * .2, .016, glow('#9fb0ff', 3.4 - i * .7), (0, 0, .2 - i * .2))
    for x in (-.17, 0, .17):
        capsule((x, .1, 1.05), (x, .1, 1.45 - abs(x)), .014, glow('#cfd6ff', 4), .003)


def bomb(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    with group(loc, rot, scale):
        ball(.85, gloss('#2a2440', .1, 1))
        rod(.27, .24, gloss('#4a4168', .2, .8), (0, 0, .86), bevel=.05)
        tube([(0, 0, .9), (.05, 0, 1.2), (.3, 0, 1.35), (.5, 0, 1.2)], .05, matte('#e0c79a'))
        ball(.09, glow('#fff0a0', 16), (.52, 0, 1.18))
        sparks(16, glow('#ffc24f', 14), (.52, 0, 1.18), .42, .013, seed=2)


@pic('deep_boom', '#ff7f5f', '#1f0c40')
def _():
    bomb((-.08, 0, -.2), (0, 6, 0), .98)


@pic('explosion', '#ff8a3f', '#2a0b36', wall=.9)
def _():
    rnd = random.Random(4)
    pts = [(0, 0, 0, .75)] + [(math.cos(a) * r, rnd.uniform(-.35, .35), math.sin(a) * r * .8, rnd.uniform(.28, .48)) for a, r in ((rnd.uniform(0, 6.28), rnd.uniform(.4, .95)) for _ in range(20))]
    blob(pts, fire('#ffc83a', '#ff3d08', 1.7, 1.5), (0, 0, .1), resolution=.06)
    blob([(x * 1.28, y + .5, z * 1.28, r * .9) for x, y, z, r in pts], rock('#5a3a55', scale=3), (0, .3, .1), resolution=.08)
    debris(16, [rock('#3a2a3f')], (0, -.2, .1), 1.7, .07, seed=4)
    sparks(26, glow('#ffd06a', 12), (0, -.2, .1), 1.8, .014, seed=7, inner=.55)


@pic('cannon', '#ffa86f', '#221247')
def _():
    m = metal('#4a4560', .25)
    with group((.15, 0, -.05), (0, 0, 24)):
        with group((-.1, 0, .12), (0, -68, 0)):
            lathe([(0, -.95), (.12, -.95), (.2, -.85), (.4, -.78), (.43, -.4), (.34, .4), (.3, 1.0), (.38, 1.06), (.38, 1.2), (.24, 1.2), (.22, .6), (0, .5)], m, angle=40, bevel=.015)
            for z in (-.4, .2):
                ring(.41 - .1 * (z + .4), .04, gold(), (0, 0, z))
        for s in (-1, 1):
            ring(.48, .07, wood('#8f4f2c'), (.1, s * .5, -.48), (90, 0, 0))
            for i in range(4):
                with group((.1, s * .5, -.48), (0, 45 * i, 0)):
                    rod(.035, .9, wood('#8f4f2c'))
            rod(.1, .2, gold(), (.1, s * .5, -.48), (90, 0, 0))
        plate([(-.2, 0), (.2, .12), (1.25, -.75), (1.0, -.85)], .5, wood('#8f4f2c'), (.1, 0, -.18), bevel=.04)
    ball(.23, gloss('#2a2440', .1, 1), (-1.75, -.2, .75))
    sparks(18, glow('#ffc25a', 11), (-1.25, -.1, .5), .55, .016, seed=2)


@pic('thunder', '#8f9fff', '#120d3a')
def _():
    blob([(-.75, 0, .42, .5), (-.25, 0, .68, .62), (.35, 0, .6, .6), (.85, 0, .4, .46), (0, 0, .35, .55), (-.4, -.2, .32, .42), (.45, -.2, .3, .42)], soft('#cfc9f2'), resolution=.05)
    plate(BOLT, .2, gloss('#ffd61f', .1, 1), (.05, -.35, -.42), (90, 6, 0), .05, .72)
    plate(BOLT, .1, gloss('#ffd61f', .1, 1), (-.72, .1, -.25), (90, 14, 0), .03, .4)
    for i in range(12):
        x = -1.1 + i * .2
        capsule((x, .3, -.15 - (i * 7 % 5) * .13), (x - .05, .3, -.32 - (i * 7 % 5) * .13), .012, glow('#b8c4ff', 2))


@pic('taiko', '#ff8f5f', '#2e0d3f')
def _():
    with group((0, .1, 0), (0, 0, 16)):
        for s in (-1, 1):
            box((.16, .9, 1.0), wood('#6b3320'), (s * .72, .1, -.62), (0, s * -12, 0), .04)
        with group((0, 0, .08), (90, 0, 0)):
            lathe([(.86, -.55), (1.02, -.25), (1.06, 0), (1.02, .25), (.86, .55)], gloss('#c2263a', .12, 1), angle=180)
            for s in (-1, 1):
                rod(.88, .06, gloss('#fbf0dc', .5, .2), (0, 0, s * .56), bevel=.025)
                for i in range(20):
                    a = math.pi * i / 10
                    ball(.045, gold(.1), (.92 * math.cos(a), .92 * math.sin(a), s * .46), detail=12)
    capsule((-1.7, -1.0, .9), (-.35, -.75, .25), .075, wood('#e5b880'))
    capsule((1.7, -1.0, .9), (.4, -.75, .2), .075, wood('#e5b880'))


@pic('timpani', '#ffb06f', '#2a1148')
def _():
    with group((0, 0, -.25), (10, 0, 0), 1.05):
        lathe([(0, -.72), (.35, -.66), (.72, -.38), (.92, .05), (.95, .4)], metal(COPPER, .15), angle=180)
        rod(.95, .06, gloss('#fbf4e8', .4, .3), (0, 0, .42), bevel=.02)
        ring(.97, .055, steel(.15), (0, 0, .42))
        for i in range(6):
            a = math.pi * i / 3
            rod(.03, .5, steel(), (1.0 * math.cos(a), 1.0 * math.sin(a), .25))
            box((.16, .05, .05), steel(), (1.0 * math.cos(a), 1.0 * math.sin(a), .54), bevel=.015)
    stick((1.6, -.6, 1.15), (.42, -.2, .32), wood('#e5b880'), .04, .17, soft('#ffffff'))


@pic('wub', '#d05fff', '#0f0f45')
def _():
    for k, (c, y) in enumerate((('#ff4fb0', -.35), ('#9a5fff', 0), ('#4fa8ff', .35))):
        pts = []
        for i in range(60):
            t = i / 59
            amp = .85 * math.sin(math.pi * t) ** 1.2
            pts.append((-1.9 + 3.8 * t, y, .05 + amp * math.sin(t * (4.6 + k * .5) * 2 * math.pi + k * .9)))
        tube(pts, .085, gloss(c, .1, 1))


# ---------------------------------------------------------------------------- magic

@pic('frost', '#7fdcff', '#14205e')
def _():
    i = jelly('#a8ecff', .3)
    with group((0, 0, .08), (0, 0, 18)):
        for k in range(6):
            with group((0, 0, 0), (0, 60 * k, 0)):
                capsule((0, 0, 0), (0, 0, 1.02), .065, i)
                for z, l in ((.45, .36), (.75, .26)):
                    for s in (-1, 1):
                        capsule((0, 0, z), (s * l * .8, 0, z + l * .6), .05, i)
        ball(.17, i)
    dust(26, glow('#dff8ff', 4), size=.018)


@pic('fireball', '#ff8f3f', '#320c34', wall=.8)
def _():
    pts = [(-.55, 0, -.2, .62)] + [(-.55 + .3 * i, 0, -.2 + .2 * i, .58 - .085 * i) for i in range(1, 6)]
    pts += [(-.2, -.1, .35, .28), (.25, -.05, .62, .2), (.35, -.1, -.1, .24), (.85, 0, .12, .16)]
    blob(pts, fire('#ffc83a', '#ff3d08', 1.8, 1.8), resolution=.05)
    sparks(24, glow('#ffc05a', 11), (.3, 0, .2), 1.4, .016, seed=9)


@pic('arcane', '#c07fff', '#140a45')
def _():
    g = glow('#d9a8ff', 3.2)
    with group((0, .25, .05), (0, 0, 0)):
        for r in (1.12, .98, .5):
            ring(r, .02, g, (0, 0, 0), (90, 0, 0))
        p = [(.98 * math.sin(2 * math.pi * 3 * i / 7), 0, .98 * math.cos(2 * math.pi * 3 * i / 7)) for i in range(7)]
        for a, b in zip(p, p[1:] + p[:1]):
            between(a, b, .013, g, steps=8)
        for i in range(12):
            a = math.pi * i / 6
            box((.06, .02, .02 + .05 * (i % 3)), g, (1.05 * math.cos(a), 0, 1.05 * math.sin(a)), (0, 90 - 30 * i, 0), .004)
    ball(.34, jelly('#b46bff', 1.1), (0, -.15, .05))
    dust(24, glow('#e8c8ff', 6), size=.02, seed=8)


@pic('teleport', '#5fffd8', '#1a0e52')
def _():
    with group((0, 0, .05), (0, 0, 24)):
        ring(.98, .15, gloss('#3a2f6e', .15, 1), rot=(90, 0, 0), scale=(.84, 1.06, 1))
        for i in range(8):
            a = math.pi * i / 4 + .2
            ball(.075, glow('#5fffd8', 5), (.82 * math.cos(a), -.15, 1.04 * math.sin(a)))
        for i in range(7):
            pts = [((.8 - t * .1) * (.82 - .02 * i) * math.cos(t * .5 + i * .9), .02 * i, (.8 - t * .1) * math.sin(t * .5 + i * .9)) for t in range(9)]
            tube(pts, .045, glow(['#5fffd8', '#8f7bff'][i % 2], 2.6), radii=[1.2 - .12 * t for t in range(9)])
        plate(circle(.86, squeeze=1.22), .02, glow('#2a8f9f', .8), (0, .2, 0), bevel=.004)
    dust(16, glow('#c8fff0', 6), size=.02, seed=2)


@pic('heal', '#ff9fc4', '#16305a')
def _():
    puffy(heart(1.12), .95, gloss('#ff3f72', .1, 1), (0, 0, .02), (90, 0, 14))
    with group((0, 0, .1), (0, 0, 14)):
        w = gloss('#ffffff', .15, 1)
        box((.72, .16, .24), w, (0, -.47, 0), bevel=.05)
        box((.24, .16, .72), w, (0, -.47, 0), bevel=.05)
    for x, z, s in ((-1.35, .35, .16), (1.4, .6, .13), (1.25, -.45, .1), (-1.2, -.5, .1)):
        box((s * 2, .06, s * .6), glow('#a8ffc8', 3), (x, 0, z), bevel=.015)
        box((s * .6, .06, s * 2), glow('#a8ffc8', 3), (x, 0, z), bevel=.015)


@pic('void_hit', '#7a3fff', '#07041c', wall=.7)
def _():
    ball(.62, matte('#000000', 1.0), (0, 0, .05))
    ring(.645, .02, glow('#ffe0ff', 7), (0, 0, .05), (90, 0, 0))
    with group((0, 0, .05), (14, -16, 0)):
        rnd = random.Random(3)
        for i in range(26):
            r = .85 + i * .035
            ring(r, .013 * rnd.uniform(.5, 1.6), glow(mix('#ffd0f4', '#7a3fff', min(1, i / 20)), 4.5 - i * .13), (0, 0, rnd.uniform(-.012, .012)))


@pic('spell_break', '#ff8fe8', '#1c0f55')
def _():
    m = jelly('#d79fff', .35)
    rnd = random.Random(11)
    for i in range(46):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        r = rnd.uniform(.62, 1.15) * (1.25 if d.x > 0 else .85)
        with group(tuple(d * r + Vector((0, 0, .08))), (rnd.uniform(0, 360), rnd.uniform(0, 360), rnd.uniform(0, 360))):
            s = rnd.uniform(.1, .26)
            plate([(-s, -s * .6), (s * rnd.uniform(.5, 1), -s * .7), (s * .3, s)], .04, m, bevel=.008)
    ball(.3, glow('#ffd0fa', 6), (0, 0, .08))
    sparks(16, glow('#ffe0ff', 8), (0, 0, .08), 1.5, .014, seed=4)


# ---------------------------------------------------------------------------- falls

@pic('thud', '#d9a87f', '#2a1748')
def _():
    with group((0, 0, -.32), (0, 0, 26)):
        w, d = wood('#b57a45'), wood('#7d4c28')
        box(1.25, w, bevel=.02)
        for a in (0, 90):
            with group((0, 0, 0), (0, 0, a)):
                for s in (-1, 1):
                    for z in (-1, 1):
                        box((1.36, .08, .2), d, (0, s * .64, z * .56), bevel=.02)
                    box((.2, .08, 1.3), d, (-.56, s * .64, 0), bevel=.02)
                    box((.2, .08, 1.3), d, (.56, s * .64, 0), bevel=.02)
                    box((.16, .06, 1.35), d, (0, s * .64, 0), (0, 42, 0), .015)
    for i in range(12):
        a = 2 * math.pi * i / 12
        ball(.16 + .05 * (i % 3), soft('#cbbbe0'), (1.35 * math.cos(a), .8 * math.sin(a), FLOOR + .06), (1.3, 1, .7), detail=20)


@pic('splat', '#b7ff5f', '#251058')
def _():
    m = gloss('#6fe02a', .05, 1)
    rnd = random.Random(5)
    pts = [(0, 0, 0, .72)]
    for i in range(11):
        a = 2 * math.pi * (i + rnd.uniform(-.25, .25)) / 11
        l = rnd.uniform(.85, 1.35)
        for k in range(4):
            t = .45 + .55 * k / 3
            pts.append((l * t * math.cos(a) * 1.15, 0, l * t * math.sin(a) * .8, .22 - .07 * t))
        pts.append((l * 1.15 * math.cos(a), 0, l * .8 * math.sin(a), .19))
    with group((0, .2, .05), (0, 0, 0), (1, .42, 1)):
        blob(pts, m, resolution=.05)
    for x, z, r in ((1.75, .55, .1), (-1.7, -.35, .12), (-1.45, .85, .07), (1.4, -.75, .08)):
        ball(r, m, (x, .1, z), (1, .6, 1))
    capsule((-.3, .1, -.5), (-.3, 0, -1.0), .09, m, .12)


@pic('crunch', '#ffc27f', '#321648')
def _():
    m = matte('#d99a55')
    for s, a in ((-1, -9), (1, 11)):
        out = [(s * .06 + s * .07 * (i % 2), -.95 + 1.9 * i / 10) for i in range(11)]
        arc = [(s * 1.02 * math.cos(t), 1.02 * math.sin(t)) for t in (math.pi / 2 - math.pi * i / 24 for i in range(1, 24))]
        with group((s * .16, 0, .02), (0, a, 0)):
            plate(out + arc, .3, m, bevel=.05)
            rnd = random.Random(3 + s)
            for i in range(8):
                t, r = rnd.uniform(-1.2, 1.2), rnd.uniform(.35, .85)
                ball(.11, gloss('#4a2412', .25, .8), (s * r * math.cos(t), -.15, r * math.sin(t)), (1, .55, 1))
    debris(16, [m], (0, -.2, -.2), .85, .055, seed=3)


GRASS = '#5fc850'


@pic('soft_land', '#a8f08f', '#1f1f5a')
def _():
    rnd = random.Random(2)
    g = [gloss(c, .5, .2) for c in ('#4fb045', '#6fd058', '#3a9440')]
    for i in range(260):
        x, y = rnd.uniform(-2.3, 2.3), rnd.uniform(-1.2, 1.2)
        h = rnd.uniform(.16, .36)
        capsule((x, y, FLOOR), (x + rnd.uniform(-.1, .1), y, FLOOR + h), .03, rnd.choice(g), .006)
    boot(gloss('#8a5bff', .3, .7), gloss('#f4f0ff', .4), (.38, .3, FLOOR + .1), (0, 0, 20), .98)
    boot(gloss('#8a5bff', .3, .7), gloss('#f4f0ff', .4), (-.42, -.3, FLOOR + .1), (0, 0, 20), .98)


@pic('body_fall', '#ffb0a0', '#241552')
def _():
    m = wood('#e0b078', scale=2)
    j = gloss('#a8693a', .3)
    with group((0, 0, FLOOR + .28), (0, 0, -12), 1.12):
        ball(.28, m, (-1.22, -.05, .05), (1.15, .95, 1))
        capsule((-.75, 0, .02), (-.3, 0, .02), .27, m, .23)
        ball(.15, j, (-.08, 0, 0))
        capsule((.08, 0, 0), (.22, 0, 0), .22, m)
        for s in (-1, 1):
            a, b, c = (-.7, s * .3, .05), (-.55, s * .62, -.05 + .28 * (s < 0)), (-.95 + .5 * (s > 0), s * .92, -.12)
            capsule(a, b, .1, m, .085)
            ball(.1, j, b)
            capsule(b, c, .085, m, .08)
            a, b, c = (.35, s * .15, 0), (.85, s * .3, .3 * (s < 0)), (1.35, s * .38, -.1)
            capsule(a, b, .125, m, .1)
            ball(.12, j, b)
            capsule(b, c, .1, m, .085)
            ball(.14, m, (1.45, s * .4, -.1), (1, .8, .7))
    for i in range(5):
        a = 2 * math.pi * i / 5
        plate(star(5, .13, .06), .04, gloss('#ffe04f', .1, 1), (-1.3 + .5 * math.cos(a), .3 * math.sin(a), .15), (90, 15 * i, 0), .012)


@pic('heavy_land', '#ff9a5f', '#220f42')
def _():
    m, s = metal('#8f8aa8', .25), gloss('#3a3352', .4)
    boot(m, s, (.42, .25, FLOOR + .02), (0, 0, 16), 1.12, gold())
    boot(m, s, (-.45, -.3, FLOOR + .02), (0, 0, 16), 1.12, gold())
    ground_cracks(glow('#ff9a3f', 6), 11, 2.2, 6)
    debris(16, [rock('#75708a')], (0, .1, FLOOR), 1.9, .09, seed=12, up=.5, inner=.6)


@pic('gravel', '#c4b8d9', '#241a45')
def _():
    rnd = random.Random(6)
    mats = [rock(c, scale=5, bump=.3) for c in ('#8f8a99', '#6f6a80', '#b0a59f', '#a08f8a', '#575468')]
    for i in range(150):
        r = 1.55 * math.sqrt(rnd.random())
        a = rnd.uniform(0, 6.28)
        h = max(0, 1.15 * (1 - r / 1.55))
        stone(rnd.uniform(.12, .24), rnd.choice(mats), (r * math.cos(a), r * .8 * math.sin(a), FLOOR + .1 + h * rnd.uniform(.75, 1)), seed=i, detail=2)


@pic('wood_crash', '#ffb87f', '#2c1449')
def _():
    w = [wood(c, along='x') for c in ('#b87a42', '#9a5f30', '#d39a5c')]
    broken_plank(w[0], 1.35, (-.15, 0, .1), (0, -24, 0), 1, 2, .42)
    broken_plank(w[1], 1.35, (.25, -.12, .12), (0, 28, 0), -1, 5, .42)
    broken_plank(w[2], 1.1, (.05, .3, -.35), (0, 8, 0), 1, 7, .36)
    broken_plank(w[2], 1.0, (.35, .25, -.62), (0, -14, 0), -1, 8, .36)
    debris(20, w, (.05, -.2, .2), 1.35, .06, seed=9, flat=.35)


@pic('splash', '#4fc0ff', '#10205f', floor_rough=.08)
def _():
    splash_crown(jelly('#5fc0ff', .18), .78, .95, 11)
    ring(1.35, .035, jelly('#5fc0ff', .18), (0, 0, FLOOR + .01), scale=(1, .85, 1))
    ball(.2, jelly('#8fd8ff', .3), (0, 0, .75), (1, 1, 1.15))


@pic('snow_thump', '#bfe0ff', '#26266a')
def _():
    s = soft('#ffffff')
    blob([(-1.0, 0, FLOOR + .05, .6), (0, 0, FLOOR + .1, .75), (1.0, .1, FLOOR + .05, .6), (.5, -.4, FLOOR, .5), (-.5, -.4, FLOOR, .5)], s)
    ball(.62, s, (0, 0, -.12))
    ball(.44, s, (0, 0, .66))
    k = gloss('#1c1628', .2, .8)
    for x in (-.15, .15):
        ball(.052, k, (x, -.4, .78))
    with group((0, -.42, .66), (96, 0, 0)):
        rod(.06, .36, gloss('#ff8a2a', .4), (0, 0, .14), r2=.008)
    for z in (.05, -.18):
        ball(.06, k, (0, -.61, z))
    ring(.38, .085, gloss('#ff3f6f', .6), (0, 0, .33))
    capsule((.2, -.36, .3), (.28, -.55, -.02), .08, gloss('#ff3f6f', .6))
    dust(40, glow('#ffffff', 1.6), size=.028, seed=4)


@pic('leaves', '#ffb04f', '#2e1650')
def _():
    rnd = random.Random(8)

    def leaf(loc, rot, s, c):
        out = [(0, 1.0), (.22, .62), (.5, .72), (.42, .4), (.86, .3), (.55, .0), (.62, -.25), (.2, -.2), (.06, -.42), (-.06, -.42), (-.2, -.2), (-.62, -.25), (-.55, 0), (-.86, .3), (-.42, .4), (-.5, .72), (-.22, .62)]
        with group(loc, rot, s):
            plate(out, .07, gloss(c, .35, .5), bevel=.02)
            capsule((0, 0, -.4), (.05, 0, -.85), .03, gloss('#6b3a20'))
    leaf((-.55, 0, .1), (0, -22, 10), .85, '#ff6a2a')
    leaf((.62, -.2, .28), (0, 28, -14), .7, '#ffc02e')
    leaf((.25, .3, -.45), (20, 160, 0), .6, '#d93a3a')
    for i in range(14):
        leaf((rnd.uniform(-1.9, 1.9), rnd.uniform(-.7, .9), FLOOR + rnd.uniform(.05, .3)), (rnd.uniform(-85, -50), rnd.uniform(0, 360), rnd.uniform(-30, 30)), rnd.uniform(.3, .45), rnd.choice(('#ff6a2a', '#ffc02e', '#d93a3a', '#b8622a')))


@pic('tumble', '#ffa06f', '#261650')
def _():
    with group((-.1, 0, -.1), (0, 62, 26)):
        w = wood('#a8622f', scale=2)
        lathe([(0, -.82), (.56, -.82), (.68, -.45), (.74, 0), (.68, .45), (.56, .82), (0, .82)], w, angle=50, steps=20)
        for z, r in ((-.62, .645), (-.24, .725), (.24, .725), (.62, .645)):
            rod(r, .11, metal('#6f6a86', .25), (0, 0, z), bevel=.01)
        rod(.1, .1, wood('#5d3522'), (0, 0, .84))
    for i in range(3):
        arcs(glow('#ffd9b0', 3), (-.1, .4, -.1), (1.3 + i * .16,), 16 - i * 4, 158, .02)
        arcs(glow('#ffd9b0', 3), (-.1, .4, -.1), (1.3 + i * .16,), 16 - i * 4, 338, .02)


@pic('crater', '#ff7f4f', '#1c0a36', height=2.6)
def _():
    m = rock('#6a6080', scale=2.2)
    lathe([(0, -.0), (.42, .03), (.72, .16), (.95, .42), (1.12, .46), (1.35, .3), (1.8, .06), (2.3, 0)], m, (0, 0, FLOOR), angle=60)
    stone(.44, fire('#ffb83a', '#ff3408', 1.8, 2.4), (0, 0, FLOOR + .4), seed=5)
    ground_cracks(glow('#ff7a2a', 6), 9, 1.0, 5, FLOOR + .1, width=.014)
    debris(20, [m], (0, 0, FLOOR + .3), 1.8, .09, seed=6, up=.9)
    sparks(18, glow('#ffb04f', 11), (0, 0, FLOOR + .6), 1.4, .014, seed=6, up=1.4)


@pic('ball_bounce', '#ffb35f', '#1b1a5c')
def _():
    with group((.35, 0, .18), (24, 18, 12)):
        ball(.74, gloss('#f7802a', .5, .3))
        k = gloss('#2a1620', .5)
        ring(.742, .016, k)
        ring(.742, .016, k, rot=(90, 0, 0))
        for s in (-1, 1):
            ring(.6, .016, k, (s * .43, 0, 0), (0, 90, 0))
    for i in range(7):
        t = i / 6
        ball(.03 + .035 * t, glow('#ffe0b0', 2.5), (-1.75 + 1.35 * t, .1, FLOOR + .06 + 1.15 * abs(math.sin(math.pi * (t * 1.25 + .02)))), detail=14)


@pic('carpet', '#ff8fa8', '#23165a')
def _():
    m, e = soft('#c22a55'), soft('#ffcf6a')
    with group((0, 0, 0), (0, 0, 24)):
        box((2.3, 1.7, .07), m, (.3, 0, FLOOR + .04), bevel=.02)
        box((2.32, .16, .075), e, (.3, -.68, FLOOR + .042), bevel=.02)
        box((2.32, .16, .075), e, (.3, .68, FLOOR + .042), bevel=.02)
        pts = []
        for i in range(70):
            a = i * .27
            r = .1 + .0225 * i * .27 * 1.35
            pts.append((r * math.cos(a), r * math.sin(a)))
        outer = [(x * 1.13, z * 1.13) for x, z in pts[::-1]]
        rod(.5, 1.7, m, (-.9, 0, FLOOR + .52), (90, 0, 0), bevel=.03)
        for y in (-.68, .68):
            rod(.505, .16, e, (-.9, y, FLOOR + .52), (90, 0, 0), bevel=.01)
        spiral = [(-.9 + .062 * a * math.cos(a) / 1.05, -.86, FLOOR + .52 + .062 * a * math.sin(a) / 1.05) for a in (i * .3 for i in range(26))]
        tube(spiral, .022, e)


# ---------------------------------------------------------------------------- Minecraft's own sounds (all shapes are our own)

def mace(loc, rot, scale=1.0):
    with group(loc, rot, scale):
        rod(.085, 1.7, metal('#5f6f9f', .3), (0, 0, -.75), bevel=.02)
        for z in (-.2, -.7, -1.2):
            ring(.09, .03, gold(), (0, 0, z))
        box(.78, metal('#6f7690', .25), (0, 0, .38), bevel=.05)
        for a, b in ((0, 0), (90, 0), (180, 0), (270, 0)):
            with group((0, 0, .38), (0, 0, a)):
                rod(.24, .3, metal('#9fa6c0', .2), (0, -.46, 0), (90, 0, 0), r2=.06, steps=4)
        rod(.24, .3, metal('#9fa6c0', .2), (0, 0, .85), r2=.06, steps=4)


@pic('mc_item.mace.smash_ground', '#9fb4ff', '#1d1246')
def _():
    mace((.3, 0, .1), (0, 146, 0))
    ground_cracks(glow('#c8d4ff', 4), 9, 1.7, 2, center=(-.1, 0))
    debris(12, [rock('#75708a')], (-.1, 0, FLOOR), 1.2, .08, seed=2, up=.7)


@pic('mc_item.mace.smash_ground_heavy', '#ff8a6f', '#2a0d3c')
def _():
    lathe([(0, .02), (.7, .06), (1.0, .32), (1.2, .34), (1.7, .05), (2.2, 0)], rock('#6a6080'), (0, 0, FLOOR), angle=60)
    mace((.24, 0, .32), (0, 160, 0), 1.0)
    debris(26, [rock('#75708a'), rock('#564f6a')], (0, 0, FLOOR + .1), 1.9, .11, seed=5, up=.8)
    sparks(18, glow('#ffb86a', 11), (0, -.2, -.5), 1.4, .015, seed=4, up=.8)


@pic('mc_item.mace.smash_air', '#7fe8ff', '#1b1856')
def _():
    mace((-.1, 0, .22), (0, 118, 0))
    for r in (1.05, 1.3, 1.55):
        arcs(glow('#d6f6ff', 3), (-.5, .3, .0), (r,), 34, 28, .025)


@pic('mc_entity.experience_orb.pickup', '#c8ff5f', '#152a4a')
def _():
    for x, y, z, r, c in ((0, 0, .05, .58, '#b8ff3f'), (-1.05, .2, .45, .32, '#dfff5f'), (1.0, -.1, -.35, .36, '#7fe83f'), (.95, .3, .72, .2, '#dfff5f'), (-.85, -.2, -.55, .22, '#9fff4f')):
        ball(r, jelly(c, .9), (x, y, z))
        ball(r * .5, glow('#f4ffc0', 3), (x, y, z))
    dust(18, glow('#e4ff9f', 6), size=.022, seed=3)


@pic('mc_entity.player.levelup', '#9fff7f', '#152258')
def _():
    voxels(['.....a.....', '....aab....', '...aaabb...', '..aaaabbb..', '.aaaaabbbb.', 'aaaaaabbbbb', '....aab....', '....aab....', '....aab....'], {'a': gloss('#9fff4f', .15), 'b': gloss('#4fc83a', .15)}, .205, .28, (0, 0, .05), (0, 0, 16))
    dust(26, glow('#e4ff9f', 6), size=.024, seed=6)


def arrow(loc, rot, scale=1.0):
    """Flies to the left."""
    with group(loc, rot, scale):
        rod(.04, 1.9, wood('#a8693a'), (.35, 0, 0), (0, 90, 0))
        with group((-.7, 0, 0), (0, -90, 0)):
            rod(.13, .32, steel(.15), r2=.01, steps=4)
        for a in (0, 90):
            with group((1.12, 0, 0), (a, 0, 0)):
                plate([(-.22, 0), (-.1, .17), (.24, .17), (.2, 0), (.24, -.17), (-.1, -.17)], .02, gloss('#f7f3ff', .5), bevel=.006)


@pic('mc_entity.arrow.hit_player', '#ff9f6f', '#251456')
def _():
    with group((-.25, .2, .0), (0, 0, 34)):
        for i, (r, c) in enumerate(((1.02, '#f7f3ff'), (.8, '#ff3f55'), (.58, '#f7f3ff'), (.36, '#ff3f55'), (.15, '#ffd23f'))):
            rod(r, .2 + i * .02, gloss(c, .3, .6), rot=(90, 0, 0), bevel=.02)
    arrow((.62, -.72, .12), (0, 8, 50), .92)


def note_block(symbol, near, extra=None):
    with group((-.05, 0, -.28), (0, 0, 28)):
        box(1.35, wood('#7a4a2e', scale=2), bevel=.03)
        for s in (-1, 1):
            for a in (0, 90):
                with group((0, 0, 0), (0, 0, a)):
                    box((1.42, .1, .14), wood('#4a2a1a'), (0, -.66, s * .62), bevel=.02)
        box((1.0, .06, 1.0), matte('#2a1510'), (0, -.68, 0), bevel=.02)
        note(gloss(near, .1, 1), (0, -.76, .02), scale=.46)
        with group((.7, 0, 0), (0, 0, 90)):
            note(gloss(near, .1, 1), (0, -.06, .02), scale=.46)
    if extra:
        with group((.95, -.55, .72)):
            extra()


@pic('mc_block.note_block.bell', '#ffd06f', '#2b1454')
def _():
    note_block('', '#ffd23f', lambda: hand_bell(gold(.12), scale=.42, rot=(0, 14, 0)))


@pic('mc_block.note_block.pling', '#ff8fd0', '#1f1256')
def _():
    def keys():
        with group((0, 0, 0), (20, 0, 0)):
            for i in range(4):
                box((.17, .1, .7), gloss('#ffffff', .15, .9), (-.28 + i * .185, 0, 0), bevel=.02)
            for i in range(3):
                box((.1, .12, .42), gloss(BLACK, .15, .9), (-.19 + i * .185, -.05, .14), bevel=.02)
    note_block('', '#ff6fc0', keys)


@pic('mc_block.note_block.hat', '#8fe0ff', '#1b1a58')
def _():
    def hat():
        for z, s in ((.06, 1), (-.06, -1)):
            with group((0, 0, z), (14, 10, 0)):
                lathe([(0, .14 * s), (.12, .12 * s), (.18, .05 * s), (.52, 0), (.52, -.015 * s), (.1, .03 * s)], gold(.12), angle=50)
        rod(.02, .9, steel(), (0, 0, 0))
    note_block('', '#5fd0ff', hat)


@pic('mc_block.note_block.snare', '#ff9f7f', '#281356')
def _():
    note_block('', '#ff7f5f', lambda: drum(.42, .32, gloss('#ff4055', .15, 1), gloss('#ffffff', .5), steel(), (0, 0, 0), (20, 0, 0), 8))


@pic('mc_block.note_block.basedrum', '#b08fff', '#180f50')
def _():
    note_block('', '#a07bff', lambda: drum(.46, .36, gloss('#5a2fe0', .15, 1), gloss('#ffffff', .5), gold(), (0, 0, 0), (78, 0, -14), 8))


@pic('mc_block.amethyst_block.hit', '#d08fff', '#1a0d50')
def _():
    m = jelly('#b86bff', .22)
    for i in range(16):
        a = i * 2.399
        d = .1 * math.sqrt(i) * 1.7
        h = 1.55 - .24 * math.sqrt(i) * 1.15
        crystal(.17 - .003 * i, h, m, (d * math.cos(a), d * .8 * math.sin(a), FLOOR), (-14 * d * math.sin(a) * 2, 32 * d * math.cos(a) * 1.4, 0), 4 if i % 2 else 6, seed=i)
    dust(18, glow('#f0d0ff', 6), size=.02, seed=2)


@pic('mc_block.anvil.land', '#b0b8d9', '#1f1645')
def _():
    m = metal('#5f5b75', .32)
    with group((0, 0, -.1), (0, 0, 28)):
        box((1.75, .85, .5), m, (0, 0, .62), bevel=.03)
        box((.7, .5, .62), m, (0, 0, .08), bevel=.03)
        box((1.0, .72, .2), m, (0, 0, -.32), bevel=.03)
        box((1.25, .95, .24), m, (0, 0, -.54), bevel=.03)
    ground_cracks(glow('#cfd6ff', 3), 9, 1.7, 7)
    debris(12, [rock('#75708a')], (0, 0, FLOOR), 1.7, .07, seed=3, up=.4, inner=.7)


@pic('mc_item.trident.hit', '#5fffe0', '#0f2458')
def _():
    m = metal('#4fc8b8', .18)
    with group((0, 0, .05), (0, 38, 0)):
        rod(.07, 2.2, m, (0, 0, -.5))
        rod(.09, .5, gold(), (0, 0, -.6))
        capsule((-.42, 0, .55), (.42, 0, .55), .07, m)
        for x, h in ((-.42, .55), (0, .85), (.42, .55)):
            capsule((x, 0, .55), (x, 0, .55 + h), .06, m)
            rod(.13, .3, m, (x, 0, .7 + h), r2=.01, steps=4)
    for i in range(14):
        a = i * 2.4
        ball(.03 + .03 * (i % 3), glass('#cfeeff', 0, 1.33), (1.5 * math.cos(a), -.1, .05 + .95 * math.sin(a)), detail=18)


@pic('mc_item.shield.block', '#ffc58f', '#261655')
def _():
    with group((-.1, 0, 0), (0, 0, 26)):
        w = wood('#a8703f', scale=2)
        for i in range(4):
            box((.34, .14, 2.0), w, (-.52 + i * .345, 0, 0), bevel=.02)
        for z in (-1, 1):
            box((1.5, .2, .14), steel(.25), (0, 0, z * .96), bevel=.03)
        for s in (-1, 1):
            box((.13, .2, 2.0), steel(.25), (s * .7, 0, 0), bevel=.03)
        box((.42, .12, .52), steel(.2), (0, -.1, 0), bevel=.04)
    arrow((1.0, -.62, .42), (0, 14, 42), .8)
    sparks(10, glow('#ffe6b0', 9), (.32, -.3, .28), .55, .014, seed=2)


@pic('mc_item.totem.use', '#ffe06f', '#1b2a52')
def _():
    g, d = gold(.2), metal('#d98f1f', .3)
    with group((0, 0, 0), (0, 0, 14)):
        box((.85, .55, .72), g, (0, 0, .58), bevel=.05)
        for s in (-1, 1):
            box((.2, .08, .16), glow('#5fff8f', 5), (s * .2, -.28, .62), bevel=.02)
            with group((s * .72, .05, .0), (0, s * -28, 0)):
                box((.62, .22, .3), d, bevel=.05)
                box((.42, .2, .24), g, (s * .1, 0, -.24), bevel=.05)
        box((.3, .06, .08), d, (0, -.28, .38), bevel=.015)
        box((.66, .48, .62), g, (0, 0, -.12), bevel=.05)
        box((.2, .1, .2), glow('#5fff8f', 4), (0, -.25, -.08), (0, 45, 0), .02)
        box((.5, .4, .4), d, (0, 0, -.62), bevel=.05)
        box((.34, .32, .2), g, (0, 0, -.88), bevel=.04)
    dust(34, glow('#d8ff7f', 7), size=.028, seed=5)


@pic('mc_entity.item.break', '#8fd8ff', '#231452')
def _():
    c = {'a': gloss('#7ff0ea', .12), 'b': gloss('#3fb8c0', .15), 'c': gloss('#8b5a33', .3), 'd': gloss('#6b4224', .35)}
    voxels(['..aaaa...', '.abbba...', '....cba..', '...cd.b..', '..cd.....'], c, .19, .2, (-.42, 0, .35), (0, -12, 12))
    voxels(['..cd.', '.cd..', 'cd...'], c, .19, .2, (-.95, 0, -.6), (0, -34, 12))
    voxels(['a...', 'ba..', 'ba..', '.b..'], c, .19, .2, (.75, -.1, -.05), (0, 28, 12))
    rnd = random.Random(4)
    for i in range(16):
        box(.09 * rnd.uniform(.6, 1.2), c[rnd.choice('abc')], (rnd.uniform(-.6, 1.6), rnd.uniform(-.4, .2), rnd.uniform(-.95, .9)), (rnd.uniform(0, 90),) * 3, .008)


@pic('mc_entity.zombie.attack_iron_door', '#aab4d9', '#1f1849')
def _():
    m = metal('#c9cddd', .25)
    with group((0, 0, 0), (0, 0, 24)):
        box((1.25, .2, 2.15), m, (0, 0, .06), bevel=.03)
        for x in (-.28, .28):
            box((.34, .22, .32), gloss('#2a2442', .1, 1), (x, 0, .75), bevel=.02)
            box((.42, .26, .62), metal('#a4a9be', .3), (x, 0, -.02), bevel=.03)
            box((.42, .26, .42), metal('#a4a9be', .3), (x, 0, -.66), bevel=.03)
        ball(.075, gold(), (.5, -.16, .1))
    arcs(glow('#e4e8ff', 4), (-.2, -.35, .1), (.95, 1.2, 1.45), 22, 180, .02)
    fist(gloss('#7fae6a', .5, .2), (1.35, -.7, .15), (0, 0, -12), .42)


@pic('mc_entity.lightning_bolt.impact', '#c8d0ff', '#0f0b3c')
def _():
    pts = [(.35, 0, 2.2), (.05, 0, 1.35), (.38, 0, .95), (-.1, 0, .3), (.22, 0, .0), (-.05, 0, FLOOR)]
    tube(pts, .07, glow('#f4f4ff', 13), smooth=False, radii=[.8, 1, 1, 1.1, 1.1, .8])
    for p in ([(.38, 0, .95), (.8, 0, .6), (.72, 0, .3), (1.15, 0, -.05)], [(-.1, 0, .3), (-.5, 0, .05), (-.42, 0, -.25), (-.85, 0, -.55)]):
        tube(p, .03, glow('#e0e4ff', 10), smooth=False, radii=[1.2, 1, .7, .3])
    ground_cracks(glow('#b8c4ff', 6), 10, 1.8, 8)
    debris(14, [rock('#5f5a78')], (0, 0, FLOOR), 1.3, .07, seed=2, up=.8)


@pic('mc_entity.firework_rocket.blast', '#ff8fb8', '#120d48')
def _():
    for (cx, cy, cz, r, c), n in zip(((-.35, .2, .3, .95, '#ff5f8f'), (.95, .6, .55, .6, '#5fd8ff'), (.6, -.1, -.4, .42, '#ffd84f')), (30, 22, 16)):
        rnd = random.Random(n)
        for i in range(n * 2):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            q = Vector((cx, cy, cz))
            capsule(q + d * r * .35, q + d * r * .9, .006, glow(c, 3), .013)
            ball(.026, glow(mix(c, '#ffffff', .6), 7), q + d * r, detail=10)


@pic('mc_entity.slime.squish', '#a8ff7f', '#152a55')
def _():
    with group((0, 0, -.28), (0, 0, 24)):
        box((1.75, 1.6, 1.4), jelly('#6fe04f', .1), bevel=.08)
        box((1.05, 1.0, .85), jelly('#3fae3a', .1), (0, 0, .02), bevel=.06)
        k = gloss('#14301a', .15, 1)
        for s in (-1, 1):
            box((.24, .06, .24), k, (s * .34, -.8, .18), bevel=.02)
        box((.18, .06, .14), k, (.08, -.8, -.18), bevel=.02)
    for x, z in ((-1.45, -.7), (1.5, -.75), (1.35, .55)):
        box(.17, jelly('#6fe04f', .1), (x, 0, z), (0, 20, 30), .03)


@pic('mc_block.honey_block.fall', '#ffc34f', '#331447')
def _():
    lathe([(0, -.72), (.6, -.72), (.8, -.5), (.86, -.1), (.76, .34), (.56, .5), (.56, .62), (0, .62)], gloss('#c2572a', .15, 1), (0, 0, -.18), angle=60)
    h = jelly('#ffb01f', .35)
    rod(.54, .1, h, (0, 0, .44))
    blob([(.0, 0, .47, .52), (-.5, -.3, .35, .16), (-.55, -.4, .15, .14), (-.58, -.42, -.08, .15), (.3, -.58, .32, .15), (.32, -.7, .08, .12), (.34, -.74, -.18, .13), (.6, 0, .4, .15)], h, resolution=.04)
    with group((.35, 0, .85), (0, 24, 0)):
        rod(.045, 1.2, wood('#c98a4e'), (0, 0, .35))
        for i in range(4):
            rod(.2 - abs(i - 1.5) * .03, .07, wood('#c98a4e'), (0, 0, -.3 + i * .12), bevel=.02)


@pic('mc_entity.villager.no', '#d9b08f', '#2a1a52')
def _():
    with group((0, 0, .06), (0, 0, -8)):
        out = rounded(2.1, 1.35, .32)
        plate(out, .34, gloss('#f7f3ff', .2, .8), (0, 0, .15), bevel=.08)
        plate([(-.45, 0), (.1, 0), (-.55, -.5)], .3, gloss('#f7f3ff', .2, .8), (-.1, 0, -.48), bevel=.05)
        r = gloss('#ff3f55', .12, 1)
        for s in (-1, 1):
            capsule((-.32, -.24, .15 - .32 * s), (.32, -.24, .15 + .32 * s), .11, r)


@pic('mc_entity.goat.screaming.ambient', '#ffe0a8', '#2b1a5a')
def _():
    f, h = soft('#f6f0ea'), gloss('#8f8296', .35, .5)
    with group((0, 0, 0), (0, 0, 24)):
        box((.92, .95, .82), f, (0, .1, .35), bevel=.09)
        box((.66, .75, .32), f, (0, -.62, .32), (14, 0, 0), .07)
        box((.6, .66, .16), f, (0, -.52, -.24), (-16, 0, 0), .05)
        box((.5, .5, .3), gloss('#ff6f8a', .3, .6), (0, -.42, .02), bevel=.06)
        for s in (-1, 1):
            ball(.115, gloss('#ffd23f', .1, 1), (s * .47, -.22, .52), (.5, 1, 1))
            box((.05, .17, .05), gloss(BLACK), (s * .53, -.22, .52), bevel=.01)
            tube([(s * .24, .15, .72), (s * .32, .25, 1.1), (s * .42, .6, 1.3)], .12, h, radii=[1, .8, .3])
            box((.42, .2, .1), f, (s * .66, .2, .55), (0, s * 24, 0), .04)
        box((.2, .12, .42), f, (0, -.6, -.5), bevel=.05)
    arcs(glow('#fff0c8', 4), (-.55, -.7, .05), (.65, .9, 1.15), 24, 190, .02)


# ---------------------------------------------------------------------------- the player's own files (one is picked by name)

@pic('file0', '#ff7fb0', '#1c1150')
def _():
    with group((0, 0, .05), (70, 0, 24)):
        rod(1.12, .06, gloss('#17131f', .12, 1), bevel=.02)
        for i in range(9):
            ring(.48 + i * .07, .008, gloss('#3a3350', .2), (0, 0, .032))
        rod(.4, .08, gloss('#ff4f8f', .2, .8), bevel=.01)
        rod(.06, .1, gloss(WHITE))


@pic('file1', '#7fd8ff', '#1f1256')
def _():
    with group((0, 0, .02), (0, -8, 16)):
        plate(rounded(2.2, 1.4, .14), .28, gloss('#ffc72e', .2, .8), bevel=.06)
        plate(rounded(1.8, .8, .1), .32, gloss('#fbf7ff', .4, .3), (0, 0, .12), bevel=.02)
        box((1.8, .05, .12), gloss('#ff4f8f'), (0, -.15, .4), bevel=.005)
        plate(rounded(1.1, .34, .16), .35, gloss('#2a2340', .15, 1), (0, 0, .06), bevel=.02)
        for s in (-1, 1):
            ring(.12, .035, gloss(WHITE), (s * .36, -.19, .06), (90, 0, 0))
        plate([(-.7, -.7), (.7, -.7), (.55, -.4), (-.55, -.4)], .34, gloss('#e0a51f', .25, .7), bevel=.03)


@pic('file2', '#a88fff', '#160f4c')
def _():
    m, d = gloss('#f3f0ff', .15, 1), gloss('#7a4bff', .2, .9)
    with group((0, 0, -.05), (0, 0, 24)):
        tube([(-.86, 0, -.15), (-.92, 0, .55), (-.5, 0, 1.08), (0, 0, 1.2), (.5, 0, 1.08), (.92, 0, .55), (.86, 0, -.15)], .1, m)
        for s in (-1, 1):
            rod(.45, .3, m, (s * .88, 0, -.38), (0, 90, 0), bevel=.1)
            ring(.32, .13, d, (s * .7, 0, -.38), (0, 90, 0))


@pic('file3', '#ffb06f', '#24124f')
def _():
    with group((0, 0, .02), (0, 26, 0)):
        ball(.52, metal('#d8dbe8', .3), (0, 0, .62))
        for i in range(-4, 5):
            ring(math.sqrt(max(.01, .27 - (i * .1) ** 2)), .012, steel(.15), (0, 0, .62 + i * .1))
        for a in range(0, 180, 20):
            ring(.52, .01, steel(.15), (0, 0, .62), (90, 0, a))
        ring(.52, .06, gold(), (0, 0, .5), scale=(.98, .98, 1))
        rod(.36, 1.4, gloss('#4a3f7a', .25, .7), (0, 0, -.6), r2=.36, bevel=.05, scale=(.72, .72, 1))
        box((.14, .1, .3), gloss('#ff4f6f', .15, 1), (0, -.27, -.35), bevel=.03)


@pic('file4', '#8fffc8', '#14205a')
def _():
    note(gloss('#8f5bff', .1, 1), (0, 0, .05), (0, 0, 14), 1.12)
    dust(20, glow('#d8ffe8', 5), size=.022, seed=3)


@pic('file5', '#ff9fe0', '#17125a')
def _():
    for i in range(13):
        h = .25 + 1.45 * abs(math.sin(i * 1.05 + .4)) * (1 - abs(i - 6) / 9)
        capsule((-1.5 + i * .25, 0, .05 - h / 2), (-1.5 + i * .25, 0, .05 + h / 2), .085, gloss(mix('#ff5fa8', '#6f7bff', i / 12), .1, 1))


# ---------------------------------------------------------------------------- all other sounds of the game, by kind

@pic('game_block', '#9fe08f', '#1f1f58')
def _():
    with group((0, 0, -.1), (0, 0, 32)):
        n = 7
        rnd = random.Random(2)
        dirt = [matte(c) for c in ('#8a5a38', '#7a4d2e', '#9c6a44')]
        grass = [matte(c) for c in ('#6fc24a', '#5fae3f', '#82d45a')]
        for x in range(n):
            for y in range(n):
                for z in range(n):
                    if 0 < x < n - 1 and 0 < y < n - 1 and 0 < z < n - 1 or y == n - 1 and 0 < z < n - 1:
                        continue
                    top = z >= n - 2 + (0 if (x * 3 + y * 5) % 3 else -1) + (0 if z == n - 1 else 0)
                    box(.225, rnd.choice(grass if z == n - 1 or top else dirt), ((x - 3) * .23, (y - 3) * .23, (z - 3) * .23), bevel=.008)


@pic('game_entity', '#ff8f8f', '#180f42')
def _():
    k = gloss('#2a2238', .35, .5)
    ball(.62, k, (0, .1, -.1), (1.1, 1, .85))
    ball(.72, k, (.1, 1.0, .1), (1, 1.1, .85))
    for s in (-1, 1):
        for r, x, z in ((.13, .2, .05), (.085, .42, .2), (.06, .12, .3)):
            ball(r, glow('#ff3f4f', 4), (s * x, -.48 + x * .22, z))
        for i in range(4):
            a = (i - 1.5) * .42
            tube([(s * .45, .1 + a * .4, -.1), (s * 1.05, a * 1.3 - .1, .55), (s * 1.45, a * 2.0 - .2, -.1), (s * 1.6, a * 2.2 - .3, FLOOR)], .06, k, radii=[1.2, 1, .8, .5])


@pic('game_item', '#ffcf8f', '#251654')
def _():
    m, d = gloss('#b8693a', .4, .4), gloss('#7a3f22', .45, .3)
    with group((0, 0, -.1), (0, 0, 20)):
        smooth_box((1.45, .95, 1.6), m, (0, 0, 0), levels=4, crease=.45)
        smooth_box((1.05, .4, .75), d, (0, -.52, -.32), levels=4, crease=.45)
        smooth_box((1.5, 1.0, .62), d, (0, -.03, .58), levels=4, crease=.45)
        tube([(-.25, .1, .85), (-.2, .1, 1.18), (.2, .1, 1.18), (.25, .1, .85)], .065, d)
        for s in (-1, 1):
            box((.15, .08, .5), gloss('#e8c48a', .4), (s * .36, -.52, .32), bevel=.03)
            box((.2, .1, .16), gold(), (s * .36, -.56, .14), bevel=.03)


@pic('game_ambient', '#ffb86f', '#0f0c30', wall=.65)
def _():
    m = metal('#4a4560', .3)
    with group((0, 0, -.1), (0, 0, 22)):
        box((1.0, 1.0, .14), m, (0, 0, -.72), bevel=.04)
        box((1.0, 1.0, .14), m, (0, 0, .42), bevel=.04)
        for x in (-1, 1):
            for y in (-1, 1):
                box((.1, .1, 1.1), m, (x * .43, y * .43, -.15), bevel=.02)
        box((.84, .84, 1.0), glass('#ffe8c0', .1, 1.2), (0, 0, -.15), bevel=.02)
        lathe([(0, .42), (.12, .3), (.2, .02), (.16, -.18), (0, -.26)], fire('#ffe06a', '#ff8a1f', 3.2), (0, 0, -.25), angle=180)
        box((.6, .6, .2), m, (0, 0, .58), bevel=.06)
        ring(.2, .05, m, (0, 0, .88), (90, 0, 0))
    dust(26, glow('#ffcf7f', 6), size=.018, seed=9)


@pic('game_music', '#ff9fc8', '#2a1150')
def _():
    with group((-.05, 0, -.05), (0, 0, -18)):
        box((1.25, 1.1, .42), wood('#8f4a2a'), (0, 0, -.75), bevel=.05)
        rod(.52, .05, gloss('#17131f', .12, 1), (0, 0, -.5))
        rod(.16, .07, gloss('#ff4f8f'), (0, 0, -.49))
        tube([(.5, .2, -.5), (.6, .2, 0), (.35, .15, .2), (.1, .1, .22)], .07, gold(.14))
        with group((.12, .1, .18), (0, -58, 0)):
            lathe([(.07, -.05), (.1, .15), (.2, .42), (.45, .74), (.82, .95), (.85, .97), (.78, .94), (.4, .7), (.16, .42), (.05, .1)], gold(.13), angle=60)


@pic('game_ui', '#9fb8ff', '#1a1254')
def _():
    with group((0, 0, .05), (0, 0, 16)):
        plate(rounded(2.35, 1.5, .2), .16, gloss('#f3f0ff', .15, .9), bevel=.05)
        for i, c in enumerate(('#ff5f6f', '#ffcf3f', '#5fdc7a')):
            ball(.07, gloss(c, .1, 1), (-.95 + i * .2, -.12, .54), (1, .5, 1))
        plate(rounded(1.0, .38, .16), .16, gloss('#7a4bff', .12, 1), (0, -.12, -.35), bevel=.05)
        for i in range(2):
            capsule((-.8, -.1, .22 - i * .2), (.8 - i * .5, -.1, .22 - i * .2), .04, gloss('#b9b0e0'))
    plate([(0, 0), (0, -.72), (.17, -.56), (.3, -.85), (.43, -.79), (.3, -.51), (.53, -.5)], .14, gloss('#17131f', .1, 1), (.35, -.45, -.3), bevel=.03)


@pic('game_weather', '#8fc8ff', '#161a55')
def _():
    ball(.5, gloss('#ffd23f', .12, 1), (.62, .5, .62))
    blob([(-.75, 0, .25, .46), (-.25, 0, .5, .58), (.35, 0, .4, .54), (.8, 0, .22, .42), (0, 0, .15, .5)], soft('#f3f0ff'), resolution=.05)
    for i in range(9):
        x, z = -.95 + (i % 5) * .45 + .2 * (i // 5), -.35 - .42 * (i // 5)
        lathe([(0, .17), (.03, .1), (.075, -.02), (.05, -.09), (0, -.105)], gloss('#4fa8ff', .05, 1), (x, 0, z), angle=180)


@pic('game_mod', '#c89fff', '#1b1050')
def _():
    def piece(c, loc, rot):
        out = [(-.6, -.6)]
        out += [(-.14, -.6)] + [(.2 * math.cos(a), -.74 - .2 * math.sin(a)) for a in (math.radians(d) for d in range(-215, 36, 25))][::1] + [(.14, -.6)]
        out += [(.6, -.6), (.6, -.14)] + [(.74 + .2 * math.sin(a), -.2 * math.cos(a)) for a in (math.radians(d) for d in range(-35, 216, 25))] + [(.6, .14)]
        out += [(.6, .6), (-.6, .6)]
        plate(out, .32, gloss(c, .12, 1), loc, (90, rot, 0), .06)
    piece('#8f5bff', (-.45, 0, .12), -12)
    piece('#ff6fb0', (.95, -.2, -.05), 20)
