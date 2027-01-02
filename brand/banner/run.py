import base64,io,os
from playwright.sync_api import sync_playwright
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));js=open(D+'/banner.js').read().replace('@@',base64.b64encode(open(D+'/block.png','rb').read()).decode())
T="Small troubles. Long scarf. Warm endings."
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.on('pageerror',lambda e:print(e));g.goto('file://'+D+'/scene.html');g.add_script_tag(content=js)
    g.evaluate("Promise.all([IMG.decode(),document.fonts.load('400 40px Anton'),document.fonts.load('600 33px Inter')])")
    for m in 'DC':Image.open(io.BytesIO(base64.b64decode(g.evaluate("([t,m])=>banner(t,m)",[T,m]).split(',')[1]))).convert('RGB').save(f'{D}/{m}.png')
    b.close()
