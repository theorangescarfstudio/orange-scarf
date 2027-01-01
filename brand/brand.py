import base64,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file://'+os.path.abspath('scene.html'))
    pg.evaluate("Promise.all([document.fonts.load('400 40px Anton'),document.fonts.load('600 33px Inter')])")
    for k,v in pg.evaluate(open('brand.js').read()).items(): open(f'orange_scarf_{k}.png','wb').write(base64.b64decode(v.split(',')[1]))
