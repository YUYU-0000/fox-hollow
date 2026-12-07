# 预览录屏脚本，支持导出 mp4 或 gif。
import base64
import json
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

out, parts = sys.argv[1], json.loads(sys.argv[2])
FPS = 20
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')
tmp = tempfile.mkdtemp()
font = None
for f in ('C:/Windows/Fonts/msyh.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'):
    if os.path.exists(f):
        font = ImageFont.truetype(f, 18)
        break

frames = []
errors = []
with sync_playwright() as p:
    chrome = os.environ.get('CHROME')
    b = p.chromium.launch(
        executable_path=chrome or None,
        channel=None if chrome else 'chrome',
        args=['--allow-file-access-from-files', '--disable-gpu'],
    )
    pg = b.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    for part in parts:
        pg.goto(f"file:///{root}/index.html?preview&hour={part.get('hour', 20)}&warp={part.get('warp', 0)}")
        pg.wait_for_function('window.__ready === true')
        if part.get('js'):
            pg.evaluate(part['js'])
        for _ in range(int(part.get('sec', 4) * FPS)):
            d = pg.evaluate(f'(() => {{ __step({1 / FPS}); return document.getElementById("room").toDataURL(); }})()')
            raw = os.path.join(tmp, 'raw.png')
            with open(raw, 'wb') as fh:
                fh.write(base64.b64decode(d.split(',')[1]))
            im = Image.open(raw).convert('RGB').resize((480, 360), Image.NEAREST)
            frame = Image.new('RGB', (480, 396), (42, 26, 16))
            frame.paste(im, (0, 36))
            if font and part.get('title'):
                ImageDraw.Draw(frame).text((10, 8), part['title'], font=font, fill=(246, 231, 210))
            if out.lower().endswith('.gif'):
                frames.append(frame)
            else:
                frame.save(os.path.join(tmp, f'{len(frames):05d}.png'))
                frames.append(None)
    b.close()

if out.lower().endswith('.gif'):
    frames[0].save(
        out,
        save_all=True,
        append_images=frames[1:],
        duration=int(round(1000 / FPS)),
        loop=0,
        optimize=False,
    )
else:
    subprocess.run(
        [
            'ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS),
            '-i', os.path.join(tmp, '%05d.png'),
            '-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out,
        ],
        check=True,
    )
print('frames', len(frames), 'errors', errors)
