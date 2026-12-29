"""Style options A (cel toon 3D) and B (soft film 3D): counter scene + hook frame."""
import sys, os, math
RD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RD, '..', '..', '..', 'style3d')); sys.path.insert(0, os.path.join(RD, '..', '..', '..', 'style'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from world import *; from humans import Human
import ui as U
R = Renderer(); Wd = World(R)
bar = Human(R, skin=(196, 134, 94), hair=(28, 20, 16), style='short', shirt=(252, 252, 248), pants=(40, 44, 56), shoes=(70, 44, 30), apron=(26, 160, 76), beard=True)
cus = Human(R, skin=(234, 186, 146), hair=(84, 46, 26), style='long', shirt=(252, 196, 52), pants=(52, 80, 150), shoes=(250, 250, 250), female=True)
cus2 = Human(R, skin=(170, 112, 76), hair=(20, 16, 14), style='curly', shirt=(226, 84, 70), pants=(40, 40, 46), glasses=True)
BG = np.full((1920, 1080, 3), (34, 92, 112), 'u1')
STY = {
 'A': dict(INTERIOR_ENV, toon=1, sky=(0.95, 0.9, 0.84), gnd=(0.55, 0.48, 0.42), sun=(0.5, 0.46, 0.4), rim=(0.3, 0.3, 0.3), fill=(0.0, 0.0, 0.0), outline=5, ink=(20, 14, 18), sat=1.3),
 'B': dict(INTERIOR_ENV, sky=(0.8, 0.76, 0.72), gnd=(0.42, 0.36, 0.32), sun=(0.68, 0.6, 0.5), rim=(0.42, 0.36, 0.28), fill=(0.12, 0.14, 0.2), outline=1.6, ink=(60, 40, 34), ink_mix=0.7, sat=1.12),
}
def render(its, eye, tgt, fov, light, env):
    a, VP = R.render(its, eye, tgt, fov=fov, light=light, env=env)
    img = grade(composite(BG, a), env.get('sat', 1.0), 1.06)
    return Image.fromarray(img).convert('RGBA'), VP
def subs(base, tokens, act): U.place(base, U.sub_sprite(tuple(tokens), act), 0, U.SUBY)
for k, env in STY.items():
    # counter scene: barista asks for a review
    its = Wd.interior(standee=1, extra=bar.items(0.35, -2.4, 0.1, look=0.2) + cus.items(0.05, -0.7, -2.45, look=-0.75))
    base, VP = render(its, (-1.35, 1.78, 2.1), (0.15, 1.38, -1.5), 40, INTERIOR_LIGHT, env)
    q = project(VP, (0.35, 2.18, -2.4)); U.place(base, U.bubble('Google Review द्याल?'), q[0], q[1])
    U.place(base, U.top_chip('रिव्ह्यू मागितला तर?'), 0, 0); subs(base, ['आणि', 'Google', 'Review', 'मागितला,'], 2); U.place(base, U.watermark(), 0, 0)
    base.convert('RGB').save(os.path.join(RD, f'style_{k}_counter.jpg'), quality=92)
    # hook frame: coin on the counter beside the latte
    coinM = chain(T(-0.17, 1.0845, -1.13), Ry(0.6), Rx(0.12))
    ex = [I(Wd.coin, coinM, gloss=1.0), I(Wd.coinface, chain(coinM, T(0, 0.0047, 0), Rx(-math.pi/2)), tex=Wd.t_coin, gloss=1.0, shadow=False, no_outline=True)]
    base, VP = render(Wd.interior(standee=0, extra=ex), (0.22, 1.3, -0.42), (-0.25, 1.13, -1.22), 40, dict(INTERIOR_LIGHT, radius=1.6, center=(-0.2, 1.1, -1.25)), env)
    U.counter(base, 9, 0, '₹5', 'रोजचा खर्च', 470, 'green'); subs(base, ['फक्त', '५', 'रुपयांत,'], 1); U.place(base, U.watermark(), 0, 0)
    base.convert('RGB').save(os.path.join(RD, f'style_{k}_hook.jpg'), quality=92)
    print(k, 'done')
