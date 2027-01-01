"""사용법: python3 engine/build.py stills EP03 0 3 8 ...   (미리보기 -> episodes/EP03/preview.jpg)
         python3 engine/build.py video  EP03 31 출력.mp4 (초 단위 길이, 소리 포함 완성본)
         python3 engine/build.py draft  EP03 31             (작은 시험 영상 draft.mp4 + 0.5초 간격 전체 장면표 draft.jpg)
         python3 engine/build.py strip  EP03 4 7            (4~7초를 0.15초 간격으로 -> strip_4_7.jpg, 걷기와 물건 놓기 확인용)
         python3 engine/build.py series EP01 EP02 EP03 ...  (편마다 한 줄, 처음부터 끝까지 10장면 -> series.jpg, 5편 이어 보기용)"""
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
def sheet(ims,name,c):
    from PIL import Image
    w,h=ims[0].size;c=min(c,len(ims));s=Image.new('RGB',(c*(w+6),-(-len(ims)//c)*(h+6)))
    for i,m in enumerate(ims):s.paste(m,(i%c*(w+6),i//c*(h+6)))
    s.save(D+'/'+name);print(D+'/'+name)
def shots(ts,size):
    from PIL import Image;import io
    with sync_playwright() as p:
        get=page(p);return [Image.open(io.BytesIO(get(t))).convert('RGB').resize(size) for t in ts]
if mode=='stills':sheet(shots([float(t) for t in sys.argv[3:]],(324,576)),'preview.jpg',7)
elif mode=='strip':
    a,z=map(float,sys.argv[3:5]);sheet(shots([a+.15*i for i in range(int((z-a)/.15+1e-6)+1)],(324,576)),f'strip_{sys.argv[3]}_{sys.argv[4]}.jpg',7)
elif mode=='draft':
    n=int(float(sys.argv[3])*10);ims=shots([i/10 for i in range(n)],(360,640));o=D+'/draft.mp4'
    f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','360x640','-framerate','10','-i','-','-c:v','libx264','-crf','26','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for m in ims:f.stdin.write(m.tobytes())
    f.stdin.close();assert f.wait()==0;print(o)
    sheet([m.resize((180,320)) for m in ims[::5]],'draft.jpg',10)
elif mode=='series':
    from PIL import Image,ImageDraw;import glob,io
    ims=[]
    for e in sys.argv[2:]:
        # 이번 주 시험 영상이 있으면 그것을, 없으면 완성본(가장 최신 판)을 쓴다
        v=([p for p in [f'episodes/{e}/draft.mp4'] if os.path.exists(p)] or sorted(glob.glob(f'videos/{e}_*.mp4'))[-1:])
        if not v:sys.exit(f'{e}: 영상이 없음')
        L=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v[0]]))
        for i in range(10):
            m=Image.open(io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-ss',str(i*(L-.5)/9),'-i',v[0],'-frames:v','1','-vf','scale=180:320','-f','image2pipe','-c:v','png','-']))).convert('RGB')
            if i==0:ImageDraw.Draw(m).text((6,302),e,fill='white',stroke_width=2,stroke_fill='black')
            ims.append(m)
    sheet(ims,'../../series.jpg',10)
else:
    n=int(float(sys.argv[3])*FPS);out=os.path.abspath(sys.argv[4]);W=tempfile.mkdtemp();h=n//2
    with ThreadPoolExecutor(2) as x:list(x.map(lambda a:part(*a),[(0,h,W+'/0.mp4'),(h,n,W+'/1.mp4')]))
    run=lambda *a,**k:subprocess.run(a,check=True,**k)
    run('python3',D+'/audio.py',cwd=W)
    run('ffmpeg','-v','error','-y','-i',W+'/a.wav','-af','loudnorm=I=-15:TP=-1.5,aresample=48000',W+'/b.wav')
    open(W+'/l.txt','w').write('file 0.mp4\nfile 1.mp4\n')
    run('ffmpeg','-v','error','-y','-f','concat','-i',W+'/l.txt','-i',W+'/b.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out);print(out)
