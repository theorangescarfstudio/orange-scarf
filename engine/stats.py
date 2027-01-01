"""유튜브 분석 API로 공개된 편의 비공개 성적(유효 조회수, 시청 지속, 나라, 유입 경로)을 모아 data/stats.json에 저장.
.github/workflows/stats.yml이 매일 실행. 수익 수치는 받지 않는다. `check`를 붙이면 저장하지 않고 권한만 확인한다.
로그가 공개되므로 열쇠 값과 성적 값은 찍지 않는다."""
import os,json,sys,datetime as dt,urllib.parse,urllib.request,urllib.error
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
def collect(tok,vid,start,end):
    q=lambda m,**k:query(tok,vid,start,end,m,**k)
    t=q('views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained')
    return {'total':t[0] if t else None,
     'countries':q('views,engagedViews,averageViewDuration,averageViewPercentage',dimensions='country',sort='-views',maxResults=25),
     'traffic':q('views,engagedViews,averageViewDuration',dimensions='insightTrafficSourceType',sort='-views'),
     'retention':q('audienceWatchRatio,relativeRetentionPerformance',dimensions='elapsedVideoTimeRatio')}
def main(check=False):
    S=[os.environ.get(k,'').strip() for k in('YT_CLIENT_ID','YT_CLIENT_SECRET','YT_REFRESH_TOKEN')]
    if not all(S):sys.exit('YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN 중 빠진 값이 있음')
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
        start=(dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z','+00:00'))-dt.timedelta(days=1)).strftime('%Y-%m-%d')
        try:r=collect(tok,v['id'],start,end)
        except RuntimeError as x:print(e['id'],'분석 요청 실패',x);bad=1;continue
        print(e['id'],v['id'],{k:(len(x) if isinstance(x,list) else bool(x)) for k,x in r.items()})
        # 집계 전 빈 응답이 이미 받은 값을 지우지 않게 한다
        old=D.get(e['id'],{});D[e['id']]={'youtube_id':v['id'],'checked':now.isoformat(timespec='seconds'),**{k:x or old.get(k) or x for k,x in r.items()}}
    if not check:json.dump({'note':'유튜브 분석 API. 집계는 보통 하루 이틀 늦다. 수익 수치는 없음','episodes':D},open(OUT,'w'),ensure_ascii=False,indent=1)
    if bad:sys.exit(1)
if __name__=='__main__':main('check' in sys.argv[1:])
