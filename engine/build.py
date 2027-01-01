"""사용법: python3 engine/build.py stills EP03 0 3 8 ...   (미리보기 -> episodes/EP03/preview.jpg)
         python3 engine/build.py video  EP03 31 출력.mp4 (초 단위 길이, 소리 포함 완성본)"""
import sys,os,base64,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
FPS=30;mode,ep=sys.argv[1:3];D=os.path.abspath(f'episodes/{ep}')
def page(p):
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('PAGE ERROR',e))
    g.goto('file://'+D+'/scene.html');g.evaluate("document.fonts.load('400 40px Anton')")
    return lambda t:base64.b64decode(g.evaluate(f'frame({t})').split(',')[1])
def part(a,z,out):
    with sync_playwright() as p:
        get=page(p);f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','18','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
        for i in range(a,z):f.stdin.write(get(i/FPS))
        f.stdin.close();assert f.wait()==0
if mode=='stills':
    from PIL import Image;import io
    with sync_playwright() as p:
        get=page(p);ims=[Image.open(io.BytesIO(get(float(t)))).resize((324,576)) for t in sys.argv[3:]]
    c=min(7,len(ims));s=Image.new('RGB',(c*330,-(-len(ims)//c)*582));[s.paste(m,(i%c*330,i//c*582)) for i,m in enumerate(ims)];s.save(D+'/preview.jpg');print(D+'/preview.jpg')
else:
    n=int(float(sys.argv[3])*FPS);out=os.path.abspath(sys.argv[4]);W=tempfile.mkdtemp();h=n//2
    with ThreadPoolExecutor(2) as x:list(x.map(lambda a:part(*a),[(0,h,W+'/0.mp4'),(h,n,W+'/1.mp4')]))
    run=lambda *a,**k:subprocess.run(a,check=True,**k)
    run('python3',D+'/audio.py',cwd=W)
    run('ffmpeg','-v','error','-y','-i',W+'/a.wav','-af','loudnorm=I=-15:TP=-1.5,aresample=48000',W+'/b.wav')
    open(W+'/l.txt','w').write('file 0.mp4\nfile 1.mp4\n')
    run('ffmpeg','-v','error','-y','-f','concat','-i',W+'/l.txt','-i',W+'/b.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out);print(out)
