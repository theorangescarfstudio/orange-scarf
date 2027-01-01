"""이어샷(github.com/Leonxlnx/earshot, MIT)으로 효과음의 재질감을 만든다. data/config.json의 sfx가 "earshot"일 때만 쓴다.
이어샷의 사실적인 소리는 공개 도메인(CC0) 녹음을 분석한 수치에서 코드로 새로 만든 것이다. 녹음 파일을 재생하지는 않는다.
설치: pip install --break-system-packages "earshot @ git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05"
찾기: earshot sounds --search "wood"   (이름과 길이 목록. 이름에 맞는 소리가 없으면 numpy로 만든다)
audio.py에서:
    import sys;sys.path.insert(0,ROOT+'/engine');from sfx import texture   # ROOT는 저장소 경로. audio.py는 임시 폴더에서 돌아가므로 __file__로 구한다
    x,at=texture('heavy_drop/floor',t,like=thud(62,.9),gain=.55,seed=j%4);add(x,at,1,.2)
seed를 바꾸면 같은 소리가 반복돼도 조금씩 다르게 난다."""
import os,tempfile,numpy as np
SR=48000;_c={}
def _loud(x):
    """가장 센 50ms의 크기"""
    w=2400
    return float(np.sqrt(np.convolve(x**2,np.ones(w)/w,'valid').max() if len(x)>w else np.mean(x**2)))
def _hit(x):
    """가장 가파르게 커지는 순간(초)"""
    w=240;e=np.sqrt(np.add.reduceat(x**2,np.arange(0,max(1,len(x)-w),w))/w)
    return float(np.argmax(np.diff(e[:200],prepend=0))*w/SR)
def texture(design,t,like=None,gain=1,seed=0,dur=None,tail=2.6,on_hit=True):
    """design 소리를 (파형, 넣을 시각)으로 돌려준다. like를 주면 그 numpy 소리와 같은 세기로 맞춘다.
    on_hit: 부딪히는 순간을 t에 맞춘다(바람처럼 이어지는 소리는 False). tail: 긴 여운이 조용한 장면을 덮지 않게 자르는 길이."""
    k=(design,seed,dur)
    if k not in _c:
        from earshot import api;import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            x,sr=sf.read(api.make(sound=design,out=d+'/x.wav',seed=seed,mono=True,dur=dur,loop=False if dur else None)['files'][0])
        assert sr==SR;_c[k]=x if x.ndim==1 else x.mean(1)
    x=_c[k].copy()
    if dur is None and len(x)>tail*SR:x=x[:int(tail*SR)]*np.clip((tail-np.arange(int(tail*SR))/SR)/(tail*.5),0,1)
    if dur is not None:
        q=np.arange(len(x))/SR;x*=np.minimum(1,q/.6)*np.minimum(1,(len(x)/SR-q)/.6)
    x*=gain*(_loud(like)/max(_loud(x),1e-9) if like is not None else 1)
    return x,max(0,t-_hit(x)) if on_hit else t
