"""Remotion に渡す素材と数値を用意する。使い方（ショートのフォルダの1つ上から）: python3 remotion/prep.py
work/plan.js（short_plan.py の結果）→ remotion/src/data.json、画像・音・大きいりなのコマ → remotion/public/"""
import glob, json, os, shutil, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import splprep, splev
def webp(x): Image.open(x[0]).save(x[1], quality=90, method=1)
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = D + '/../..'; P = D + '/remotion/public'
os.makedirs(P, exist_ok=True)
plan = json.loads(open(D + '/work/plan.js').read().split('=', 1)[1].rstrip().rstrip(';'))
json.dump(plan, open(D + '/remotion/src/plan.json', 'w'), ensure_ascii=False)
shutil.copy(D + '/work/audio.wav', P + '/audio.wav')
im = Image.open(D + '/img/hydrogen.jpg').convert('RGB').crop((790, 100, 1230, 630)).resize((880, 1060), Image.LANCZOS)
pt = np.array([(270,42),(390,58),(560,130),(690,195),(790,290),(835,380),(855,480),(840,570),(822,660),(810,760),(770,840),(640,965),(560,1010),(460,1035),(370,1020),(290,965),(190,860),(110,750),(65,640),(35,520),(30,380),(60,240),(110,130),(180,65),(270,42)], float)
tck, _ = splprep(pt.T, s=300, per=True); x, y = splev(np.linspace(0, 1, 400), tck)
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(list(zip(x, y)), fill=255); m = m.filter(ImageFilter.GaussianBlur(2.5))
im.putalpha(m); im.save(P + '/hydrogen_cut.webp', quality=92)
Image.open(D + '/img/carbon_cut.png').save(P + '/carbon_cut.webp', quality=92)
for k in ('carbon', 'hydrogen'):   # key art without its lettering: the left 55% is a plain gradient, so blur the whole picture
    a = Image.open(f'{D}/img/{k}.jpg').convert('RGB')
    a.resize((325, 183)).filter(ImageFilter.GaussianBlur(26)).resize((1080, 1920), Image.BICUBIC).save(f'{P}/{k}_bg.jpg', quality=90)
    a.save(f'{P}/{k}.jpg', quality=95)
for f in ('small_sticker',): shutil.copy(f'{R}/channel/rina_puppet/{f}.webp', P)
for sc in ('hook', 'verdict'):
    fs = sorted(glob.glob(f'{D}/big/{sc}/*.png'))
    if not fs: print('大きいりなのコマがない:', sc); continue
    os.makedirs(f'{P}/{sc}', exist_ok=True)
    todo = [(f, f"{P}/{sc}/{os.path.basename(f)[:-4]}.webp") for f in fs]; todo = [x for x in todo if not (os.path.exists(x[1]) and os.path.getmtime(x[1]) > os.path.getmtime(x[0]))]
    with Pool() as pool: pool.map(webp, todo)
    print(sc, len(fs))
for k in ('carbon', 'hydrogen'):   # 盗まれた「写し」の絵：同じ結晶を赤く
    a = np.asarray(Image.open(f'{P}/{k}_cut.webp').convert('RGBA')).astype(np.float32); g = a[..., :3] @ np.array([.3, .5, .2]) / 255
    lo, hi = np.percentile(g[a[..., 3] > 200], [3, 99.5]); x = np.clip((g - lo) / (hi - lo), 0, 1); c = np.dstack([np.interp(x, [0, .35, .7, 1], v) for v in ([52, 168, 255, 255], [0, 6, 58, 236], [10, 26, 66, 232])])
    Image.fromarray(np.dstack([c, a[..., 3]]).astype(np.uint8)).save(f'{P}/{k}_red.webp', quality=90)
