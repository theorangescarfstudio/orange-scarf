"""data/episodes.json의 성적을 읽어 어떤 요소가 통했는지 계산 -> data/insights.json
점수 = 시청 유지율 50% + 조회수 순위 30% + 반응률 순위 20%. 게시 72시간 미만은 제외.
표본이 적은 요소는 전체 평균 쪽으로 당겨서(k=3) 우연에 끌려가지 않게 함."""
import json,datetime as dt
K=3;E=json.load(open('data/episodes.json'));now=dt.datetime.now(dt.timezone.utc)
R=[]
for e in E:
    m=e.get('metrics') or {}
    if not m.get('views') or not e.get('published_at'):continue
    if (now-dt.datetime.fromisoformat(e['published_at'])).total_seconds()<72*3600:continue
    R.append(dict(id=e['id'],attrs=e['attrs'],views=m['views'],ret=min(1.5,m.get('avg_view_sec',0)/e['length_sec']),eng=(m.get('likes',0)+2*m.get('comments',0)+3*m.get('shares',0))/m['views']))
def rank(k):
    v=sorted(r[k] for r in R)
    for r in R:r[k+'_r']=(sum(x<r[k] for x in v)+.5*sum(x==r[k] for x in v))/len(v)
out={'generated':now.isoformat(timespec='seconds'),'n':len(R),'ready_to_adapt':len(R)>=8,'episodes':[],'attributes':{}}
if R:
    rank('views');rank('eng')
    for r in R:r['score']=round(.5*min(1,r['ret'])+.3*r['views_r']+.2*r['eng_r'],3)
    g=sum(r['score'] for r in R)/len(R);out['channel_avg_score']=round(g,3)
    A={}
    for r in R:
        for k,v in r['attrs'].items():A.setdefault(k,{}).setdefault(str(v),[]).append(r['score'])
    for k,d in A.items():out['attributes'][k]=sorted([{'value':v,'n':len(s),'raw':round(sum(s)/len(s),3),'adjusted':round((sum(s)+K*g)/(len(s)+K),3),'vs_avg':round((sum(s)+K*g)/(len(s)+K)-g,3)} for v,s in d.items()],key=lambda x:-x['adjusted'])
    out['episodes']=sorted([{k:(round(r[k],3) if isinstance(r[k],float) else r[k]) for k in('id','score','views','ret','eng')} for r in R],key=lambda x:-x['score'])
# 수익화 목표까지의 거리(어림값). 최근 90일에 공개한 편의 공개 조회수 합계라서 유튜브의 유효 조회수와 다르다.
W=[e for e in E if e.get('published_at') and 0<=(now-dt.datetime.fromisoformat(e['published_at'])).total_seconds()<=90*86400 and (e.get('metrics') or {}).get('views')]
tot=sum(e['metrics']['views'] for e in W);per=json.load(open('data/config.json'))['per_week']*90/7
out['monetization']={'note':'공개 조회수 기준 어림값. 정확한 값은 스튜디오 수익 창출 탭','episodes_90d':len(W),'views_90d':tot,'avg_per_episode':round(tot/len(W)) if W else None,'goals':[{'name':n,'subscribers':s,'views_90d':v,'progress_pct':round(100*tot/v,2),'needed_per_episode':round(v/per)} for n,s,v in (('팬 후원·쇼핑',500,3_000_000),('광고(2027-02-01부터)',1000,20_000_000),('쇼츠 광고 유지',1000,10_000_000))]}
json.dump(out,open('data/insights.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False,indent=1)[:3000])
