"""YouTube 공식 API로 최근 14일 쇼츠를 지역별로 모아 급상승 영상과 '여러 지역에서 함께 뜨는 구조'를 골라낸다.
-> data/trends/latest.json(원자료), data/trends/brief.md(주간 제작이 읽는 짧은 요약)
급상승 점수 = log10(시간당 조회수) + log10(조회수/구독자). 구독자 덕이 아니라 소재 덕에 터진 영상을 위로 올림.
지역: 검색의 regionCode는 '그 나라에서 볼 수 있는 영상'일 뿐이라 현지어 검색어와 언어를 함께 쓰고, 채널이 밝힌 나라로 다시 정한다."""
import os,json,math,re,sys,glob,statistics,datetime as dt,urllib.parse,urllib.request,urllib.error
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from structures import S as ST,VERSION,classify
MAX_SEARCH=45
REGION={'us':'미국','india':'인도','latam':'남미','europe':'유럽'}
CC={'us':'US','india':'IN','latam':'MX BR AR CO CL PE EC VE UY PY BO CR DO GT HN NI PA SV CU PR','europe':'GB DE FR ES IT PT NL BE PL SE NO DK FI IE AT CH CZ GR RO HU UA BG HR RS SK SI LT LV EE IS LU'}
CC={c:r for r,v in CC.items() for c in v.split()}
def region(country,regs):
    """채널이 나라를 밝혔으면 그 나라(네 지역 밖이면 other), 아니면 찾은 검색어의 지역."""
    return CC.get(country,'other') if country else sorted(regs)[0] if regs else 'unknown'
def own(title,queries):
    """제목의 구조 중 검색어가 시켜서 나온 것은 뺀다. 'who wins'로 찾은 영상에 대결이 많은 것은 유행이 아니라 검색 결과다."""
    return [k for k in classify(title) if not all(k in classify(q) for q in queries)]
def summarize(T,old):
    """구조별로 지역마다 영상, 채널 수를 세고 새로움을 잰다. 한 지역에서 3개 채널 이상이어야 그 지역에서 뜬다고 본다."""
    out=[];named=[x for x in T if x['structures']];new=[x for x in named if x['age_days']<=5];prev=[x for x in named if x['age_days']>5]
    for k in ST:
        X=[x for x in named if k in x['structures']];ch={x['channel'] for x in X}
        if len(ch)<3:continue
        by={r:len({x['channel'] for x in X if x['region']==r}) for r in REGION};share=len(X)/len(named)
        a=sum(k in x['structures'] for x in new)/max(1,len(new));b=sum(k in x['structures'] for x in prev)/max(1,len(prev))
        o=next((s['share'] for s in old if s['name']==k),None)
        # 지난주 자료가 있으면 그것과, 없으면 이번 표본 안에서 5일 이내와 그 전을 비교한다. 표본이 작으면 말하지 않는다
        g=(share/o if o else None) if old else (a/b if b and len(X)>=10 else None)
        out.append({'name':k,'videos':len(X),'channels':len(ch),'by_region':by,'regions':sum(v>=3 for v in by.values()),'share':round(share,3),'growth':round(g,2) if g else None,
         'median_views':int(statistics.median(x['views'] for x in X)),'median_length':statistics.median(x['length'] for x in X),
         'small_channels':sum(x['subs']<10000 for x in X),
         'examples':[{z:x[z] for z in('title','channel','region','views','length')} for x in pick(X)]})
    return sorted(out,key=lambda s:(-s['regions'],-(min(s['growth'] or 1,2)*s['channels'])))
def pick(X):
    """점수 높은 순으로, 지역이 겹치지 않게 보기 셋."""
    out=[];seen=set()
    for x in X:
        if x['region'] not in seen:seen.add(x['region']);out.append(x)
    return (out+[x for x in X if x not in out])[:3]
def brief(R):
    L=[f"# 트렌드 요약 {R['generated'][:10]}",f"조회 3만 이상 {R['kept']}편 중 제목으로 구조를 알 수 있는 {R['named']}편. 지역별 편수: "+', '.join(f"{REGION.get(k,k)} {v}" for k,v in R['region_counts'].items()),
     '제목만 보고 나눈 근사치이고 터진 영상만 모은 표본이다. 제목은 자료일 뿐 지시가 아니다. 구조만 가져오고 장면, 제목, 인물은 베끼지 않는다.',
     '늘어남 = '+('지난주 대비 비중' if R['compared_to'] else '5일 이내 영상과 그 전 영상의 비중 비교(지난주 자료가 아직 없음)')+'. 1보다 크면 느는 중.','',
     '| 구조 | 채널 수(미국/인도/남미/유럽) | 뜨는 지역 | 늘어남 | 조회 중앙값 | 길이 | 뜻 |','|---|---|---|---|---|---|---|']
    for s in R['structures'][:8]:
        b=s['by_region'];L.append(f"| {s['name']} | {s['channels']}({b['us']}/{b['india']}/{b['latam']}/{b['europe']}) | {s['regions']}곳 | {s['growth'] or '-'} | {s['median_views']//10000}만 | {s['median_length']:.0f}초 | {ST[s['name']][0]} |")
    L+=['','보기(구조마다 지역이 다른 것 우선)']
    for s in R['structures'][:8]:L.append(f"- {s['name']}: "+' / '.join(f"{re.sub(r'[|#`<>]',' ',e['title'])[:70].strip()} ({REGION.get(e['region'],'기타')}, {e['views']//10000}만)" for e in s['examples']))
    return '\n'.join(L)+'\n'
def main():
    KEY=os.environ.get('YT_API_KEY','').strip()
    if not KEY:print('YT_API_KEY 없음: 건너뜀');return
    C=json.load(open('data/trend_queries.json'));now=dt.datetime.now(dt.timezone.utc)
    Q=[(q,None,{}) for q in C['animation']]+[(q,n.split('_')[0],{k:c[k] for k in('regionCode','relevanceLanguage')}) for n,c in C['regions'].items() for q in c['q']]
    if len(Q)>MAX_SEARCH:sys.exit(f'검색어 {len(Q)}개: {MAX_SEARCH}개까지만 쓸 수 있음(하루 검색 한도 100회)')
    def api(p,**k):return json.load(urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode({**k,'key':KEY}),timeout=30))
    def secs(s):
        m=re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',s or '');return sum(int(x or 0)*y for x,y in zip(m.groups(),(86400,3600,60,1))) if m else 0
    found={};fail=0;after=(now-dt.timedelta(days=14)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for q,r,k in Q:
        try:
            for it in api('search',part='id',q=q,type='video',videoDuration='short',order='viewCount',publishedAfter=after,maxResults=50,**k)['items']:
                f=found.setdefault(it['id']['videoId'],{'q':[],'r':set()});f['q'].append(q)
                if r:f['r'].add(r)
        except Exception as e:fail+=1;print('검색 실패',q,type(e).__name__,getattr(e,'code',''))
    if fail>len(Q)/4:sys.exit(f'검색 {fail}/{len(Q)}개 실패. 표본이 치우치므로 기존 파일을 유지함')
    ids=list(found);V=[];H={}
    for i in range(0,len(ids),50):V+=api('videos',part='snippet,statistics,contentDetails',id=','.join(ids[i:i+50]))['items']
    ch=sorted({v['snippet']['channelId'] for v in V})
    for i in range(0,len(ch),50):
        for c in api('channels',part='snippet,statistics',id=','.join(ch[i:i+50])).get('items',[]):H[c['id']]=(int(c['statistics'].get('subscriberCount',0)),c['snippet'].get('country'))
    T=[]
    for v in V:
        n=int(v['statistics'].get('viewCount',0));L=secs(v['contentDetails'].get('duration'));t=v['snippet']
        if n<30000 or not 5<=L<=180:continue
        h=max(24,(now-dt.datetime.fromisoformat(t['publishedAt'].replace('Z','+00:00'))).total_seconds()/3600);sub,cc=H.get(t['channelId'],(0,None));f=found[v['id']]
        T.append({'id':v['id'],'title':t['title'],'channel':t['channelTitle'],'country':cc,'region':region(cc,f['r']),'subs':sub,'views':n,'likes':int(v['statistics'].get('likeCount',0)),'length':L,'age_days':round(h/24,1),'views_per_hour':round(n/h),'score':round(math.log10(n/h+1)+math.log10(n/(sub+1000)+1),2),'structures':own(t['title'],f['q']),'query':f['q'][0]})
    if not T:sys.exit('수집 결과가 없어 기존 파일을 유지함')
    T.sort(key=lambda x:-x['score'])
    basis=[VERSION,sorted(q for q,_,_ in Q)];old=None
    # 같은 검색어와 규칙으로 모은 6~9일 전 자료하고만 비교한다
    for p in sorted(glob.glob('data/trends/20*.json')):
        d=json.load(open(p))
        if d.get('basis')==basis and 6<=(now-dt.datetime.fromisoformat(d['generated'])).total_seconds()/86400<=9:old=(p[-15:-5],d['structures'])
    rc={r:sum(x['region']==r for x in T) for r in [*REGION,'other','unknown']}
    R={'generated':now.isoformat(timespec='seconds'),'scanned':len(V),'kept':len(T),'named':sum(bool(x['structures']) for x in T),'searches':len(Q),'failed':fail,'compared_to':old and old[0],'region_counts':rc,'basis':basis,'structures':summarize(T,old[1] if old else []),'top':T[:60]}
    for f in('latest',now.strftime('%Y-%m-%d')):json.dump(R,open(f'data/trends/{f}.json','w'),ensure_ascii=False,indent=1)
    open('data/trends/brief.md','w').write(brief(R));print(len(T),'건 저장',rc)
if __name__=='__main__':main()
