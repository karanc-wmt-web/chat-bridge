"""Render the README pictures from scenes.html: one sharp PNG per scene, trimmed to the card.
Needs Google Chrome (or Chromium) and Pillow. Run from anywhere: python3 docs/images/src/render.py"""
import os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SCENES = ['overview', 'step1', 'step2', 'step3', 'step4', 'step5']
CHROME = next((c for c in ('google-chrome', 'chromium', 'chromium-browser') if shutil.which(c)), None)
if not CHROME:
    sys.exit('Google Chrome or Chromium is needed.')

for name in SCENES:
    shot = os.path.join(tempfile.mkdtemp(prefix='cb-shot-'), 'shot.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    '--window-size=1100,1800', '--user-data-dir=' + tempfile.mkdtemp(prefix='cb-chrome-'),
                    '--screenshot=' + shot, f'file://{HERE}/scenes.html#{name}'],
                   check=True, capture_output=True)
    im = Image.open(shot).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 0, 255))).getbbox()  # the page around the card is magenta
    im = im.crop(box)
    path = os.path.join(OUT, f'{name}.png')
    im.save(path, optimize=True)
    print(f'{path}  {im.size[0]}x{im.size[1]}  {os.path.getsize(path) // 1024} KB')
