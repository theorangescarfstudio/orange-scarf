"""YouTube 공식 API로 최근 14일 쇼츠를 모아 '급상승' 순으로 정리 -> data/trends/latest.json
급상승 점수 = log10(시간당 조회수) + log10(조회수/구독자). 구독자 덕이 아니라 소재 덕에 터진 영상을 위로 올림."""
import os,json,math,re,sys,datetime as dt,urllib.parse,urllib.request
KEY=os.environ.get('YT_API_KEY','').strip()
if not KEY:print('YT_API_KEY 없음: 건너뜀');sys.exit(0)
Q=json.load(open('data/trend_queries.json'));now=dt.datetime.now(dt.timezone.utc)
def api(p,**k):
    return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode({**k,'key':KEY}),timeout=30))
def secs(s):
    m=re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',s or '');return sum(int(x or 0)*y for x,y in zip(m.groups(),(86400,3600,60,1))) if m else 0
found={};after=(now-dt.timedelta(days=14)).strftime('%Y-%m-%dT%H:%M:%SZ')
for q in Q[:30]:
    try:
        for it in api('search',part='id',q=q,type='video',videoDuration='short',order='viewCount',publishedAfter=after,maxResults=50)['items']:found.setdefault(it['id']['videoId'],q)
    except Exception as e:print('검색 실패',q,type(e).__name__,getattr(e,'code',''))
ids=list(found);V=[]
for i in range(0,len(ids),50):V+=api('videos',part='snippet,statistics,contentDetails',id=','.join(ids[i:i+50]))['items']
ch=sorted({v['snippet']['channelId'] for v in V});S={}
for i in range(0,len(ch),50):
    for c in api('channels',part='statistics',id=','.join(ch[i:i+50])).get('items',[]):S[c['id']]=int(c['statistics'].get('subscriberCount',0))
def rows(V,S):
    out=[]
    for v in V:
        n=int(v['statistics'].get('viewCount',0));L=secs(v['contentDetails'].get('duration'))
        if n<30000 or not 5<=L<=180:continue
        h=max(24,(now-dt.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z','+00:00'))).total_seconds()/3600);sub=S.get(v['snippet']['channelId'],0)
        out.append({'id':v['id'],'title':v['snippet']['title'],'channel':v['snippet']['channelTitle'],'subs':sub,'views':n,'likes':int(v['statistics'].get('likeCount',0)),'length':L,'age_days':round(h/24,1),'views_per_hour':round(n/h),'score':round(math.log10(n/h+1)+math.log10(n/(sub+1000)+1),2),'query':found.get(v['id'])})
    return sorted(out,key=lambda x:-x['score'])
T=rows(V,S);R={'generated':now.isoformat(timespec='seconds'),'scanned':len(V),'top':T[:60]}
if not V:sys.exit('수집 결과가 없어 기존 파일을 유지함')
for f in('latest',now.strftime('%Y-%m-%d')):json.dump(R,open(f'data/trends/{f}.json','w'),ensure_ascii=False,indent=1)
print(len(T),'건 저장')
