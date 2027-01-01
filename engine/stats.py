"""유튜브 분석 API로 공개된 편의 비공개 성적(유효 조회수, 시청 지속, 나라, 유입 경로)을 모아 data/stats.json에 저장.
.github/workflows/stats.yml이 매일 실행. 수익 수치는 받지 않는다. `check`를 붙이면 저장하지 않고 권한만 확인한다.
로그가 공개되므로 열쇠 값과 성적 값은 찍지 않는다.
읽기 전용 권한(yt-analytics.readonly, youtube.readonly)만 쓰며, 번역용 YT_REFRESH_TOKEN과 따로 둔다."""
import os,json,sys,datetime as dt,urllib.parse,urllib.request,urllib.error
from zoneinfo import ZoneInfo
from translate import CHANNEL,call,find
OUT='data/stats.json'
def query(tok,vid,start,end,metrics,**k):
    """행을 dict 목록으로. 아직 집계 전이면 빈 목록, 거절되면 이유를 담은 RuntimeError."""
    u='https://youtubeanalytics.googleapis.com/v2/reports?'+urllib.parse.urlencode(dict(ids='channel==MINE',startDate=start,endDate=end,metrics=metrics,filters='video=='+vid,**k))
    try:r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Bearer '+tok}),timeout=30))
    except urllib.error.HTTPError as x:
        try:e=json.load(x)['error'];why=e.get('details',[{}])[0].get('reason') or e['errors'][0]['reason']
        except Exception:why='?'
        raise RuntimeError(f'{x.code} {why}')
    h=[c['name'] for c in r.get('columnHeaders',[])]
    return [dict(zip(h,x)) for x in r.get('rows') or []]
def drops(curve,length):
    """시청 지속 곡선을 10% 간격으로 줄이고, 가장 많이 빠진 구간 셋을 초로 돌려준다."""
    c=sorted((r['elapsedVideoTimeRatio'],r['audienceWatchRatio']) for r in curve)
    if len(c)<20:return None
    at=lambda x:min(c,key=lambda p:abs(p[0]-x))[1]
    step=[(at(i/10)-at((i+1)/10),i) for i in range(10)]
    return {'by_10pct':[round(at(i/10),3) for i in range(11)],
     'biggest_drops':[{'from_sec':round(i*length/10,1),'to_sec':round((i+1)*length/10,1),'lost':round(d,3)} for d,i in sorted(step,reverse=True)[:3] if d>0]}
def day3(pub):
    """공개일(태평양 시간) 사흘 뒤 날짜. 분석 API는 태평양 시간의 날짜 단위로만 끊을 수 있다."""
    return (pub.astimezone(ZoneInfo('America/Los_Angeles'))+dt.timedelta(days=3)).strftime('%Y-%m-%d')
def collect(tok,vid,start,end,length,pub):
    q=lambda m,**k:query(tok,vid,start,end,m,**k)
    M='views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained'
    t=q(M);d3=day3(pub);f=query(tok,vid,start,d3,M) if d3<end else None # 편끼리 같은 기간으로 견주는 공개 첫 3일 성적
    return {'total':t[0] if t and t[0].get('views') else None,'first3':f[0] if f and f[0].get('views') else None,
     'countries':q('views,engagedViews,averageViewDuration,averageViewPercentage',dimensions='country',sort='-views',maxResults=10),
     'traffic':q('views,engagedViews',dimensions='insightTrafficSourceType',sort='-views')[:5],
     'retention':drops(q('audienceWatchRatio',dimensions='elapsedVideoTimeRatio'),length)}
def main(check=False):
    S=[os.environ.get(k,'').strip() for k in('YT_CLIENT_ID','YT_CLIENT_SECRET','YT_ANALYTICS_REFRESH_TOKEN')]
    if not S[2]:print('분석 권한이 아직 없어 건너뜀');return
    if not all(S):sys.exit('YT_CLIENT_ID, YT_CLIENT_SECRET 중 빠진 값이 있음')
    a=call('https://oauth2.googleapis.com/token',dict(client_id=S[0],client_secret=S[1],refresh_token=S[2],grant_type='refresh_token'),form=True)
    tok=a['access_token'];print('권한 범위:',a.get('scope'))
    api=lambda p,**k:call('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(k),tok=tok)
    me=api('channels',part='id,contentDetails',mine='true').get('items',[])
    if [c['id'] for c in me]!=[CHANNEL]:sys.exit('권한을 준 채널이 Orange Scarf Stories가 아님')
    up=me[0]['contentDetails']['relatedPlaylists']['uploads']
    ids=[i['contentDetails']['videoId'] for i in api('playlistItems',part='contentDetails',playlistId=up,maxResults=50).get('items',[])]
    vids=api('videos',part='snippet,status',id=','.join(ids)).get('items',[]) if ids else []
    vids=[v for v in vids if v['snippet']['channelId']==CHANNEL and v['status']['privacyStatus']=='public']
    now=dt.datetime.now(dt.timezone.utc);end=now.strftime('%Y-%m-%d');bad=0
    try:D=json.load(open(OUT))['episodes']
    except FileNotFoundError:D={}
    for e in json.load(open('data/episodes.json')):
        v=find(e,vids)
        if not v:print(e['id'],'공개 영상 없음');continue
        # 분석 날짜는 태평양 시간 기준이라 공개일보다 하루 앞에서 시작한다
        pub=dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z','+00:00'));start=(pub-dt.timedelta(days=1)).strftime('%Y-%m-%d')
        try:r=collect(tok,v['id'],start,end,e['length_sec'],pub)
        except RuntimeError as x:print(e['id'],'분석 요청 실패',x);bad=1;continue
        print(e['id'],v['id'],{k:(len(x) if isinstance(x,list) else bool(x)) for k,x in r.items()})
        # 집계 전 빈 응답이 이미 받은 값을 지우지 않게 한다
        old=D.get(e['id'],{});D[e['id']]={'youtube_id':v['id'],'checked':now.isoformat(timespec='seconds'),**{k:x or old.get(k) or x for k,x in r.items()}}
    if not check:json.dump({'note':'유튜브 분석 API. 집계는 보통 하루 이틀 늦다. 수익 수치는 없음','episodes':D},open(OUT,'w'),ensure_ascii=False,indent=1)
    if bad:sys.exit(1)
if __name__=='__main__':main('check' in sys.argv[1:])
