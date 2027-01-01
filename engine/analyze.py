"""data/episodes.json의 성적을 읽어 어떤 요소가 통했는지 계산 -> data/insights.json
점수 = 시청 유지율 50% + 조회수 순위 30% + 반응률 순위 20%. 게시 72시간 미만은 제외.
성적은 data/stats.json의 공개 첫 3일 수치(first3)를 먼저 쓴다. 먼저 공개한 편이 조회수를 더 쌓아 유리해지는 것을 막기 위해서다.
아직 집계 전이면 7일까지 기다리고, 그 뒤에는 메트리쿨 누적 수치로 대신한다(basis로 구분). 유행 구조 판정과 다음 후보는 data/weekly_brief.md에 짧게 쓴다.
표본이 적은 요소는 전체 평균 쪽으로 당겨서(k=3) 우연에 끌려가지 않게 함."""
import json,os,sys,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from structures import S as ST
K=3;E=json.load(open('data/episodes.json'));now=dt.datetime.now(dt.timezone.utc)
load=lambda p:json.load(open(p)) if os.path.exists(p) else {}
ST3={k:v for k,v in load('data/stats.json').get('episodes',{}).items()}
have3=any(v.get('first3') for v in ST3.values());R=[];wait=[]
for e in E:
    if not e.get('published_at'):continue
    age=(now-dt.datetime.fromisoformat(e['published_at'])).total_seconds()/86400
    if age<0:continue
    st=ST3.get(e['id'],{});f=st.get('first3');m=f or e.get('metrics') or {}
    if age<3 or (have3 and not f and age<7) or not m.get('views'):wait.append(e['id']);continue
    v=m['views'];ret=m['averageViewPercentage']/100 if f else m.get('avg_view_sec',0)/e['length_sec']
    R.append(dict(id=e['id'],attrs=e['attrs'],basis='first3' if f else 'total',views=v,ret=min(1.5,ret),eng=(m.get('likes',0)+2*m.get('comments',0)+3*m.get('shares',0))/v,
     stay=f['engagedViews']/v if f and f.get('engagedViews') else None,drop=((st.get('retention') or {}).get('biggest_drops') or [None])[0]))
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
    out['episodes']=sorted([{k:(round(r[k],3) if isinstance(r[k],float) else r[k]) for k in('id','basis','score','views','ret','eng','stay','drop')} for r in R],key=lambda x:-x['score'])
# 수익화 목표까지의 거리(어림값). 최근 90일에 공개한 편의 공개 조회수 합계라서 유튜브의 유효 조회수와 다르다.
W=[e for e in E if e.get('published_at') and 0<=(now-dt.datetime.fromisoformat(e['published_at'])).total_seconds()<=90*86400 and (e.get('metrics') or {}).get('views')]
tot=sum(e['metrics']['views'] for e in W);per=json.load(open('data/config.json'))['per_week']*90/7
out['monetization']={'note':'공개 조회수 기준 어림값. 정확한 값은 스튜디오 수익 창출 탭','episodes_90d':len(W),'views_90d':tot,'avg_per_episode':round(tot/len(W)) if W else None,'goals':[{'name':n,'subscribers':s,'views_90d':v,'progress_pct':round(100*tot/v,2),'needed_per_episode':round(v/per)} for n,s,v in (('팬 후원·쇼핑',500,3_000_000),('광고(2027-02-01부터)',1000,20_000_000),('쇼츠 광고 유지',1000,10_000_000))]}
# 유행 구조 판정: 그 편을 뺀 나머지 평균보다 점수가 높으면 성공. 비교할 편이 3편은 있어야 판정한다.
def verdict(r):
    o=[x['score'] for x in R if x['id']!=r['id']]
    return None if len(o)<3 else r['score']>sum(o)/len(o)
made={}
for e in E:
    k=e['attrs'].get('trend')
    if k:made.setdefault(k,[]).append(e['id'])
tests={}
for k,ids in made.items():
    w=[verdict(r) for r in R if r['id'] in ids];win=sum(x is True for x in w);lose=sum(x is False for x in w)
    tests[k]={'episodes':ids,'win':win,'lose':lose,'status':'버림' if lose>=3 and not win else '변형해서 계속' if win>lose else '판정 대기' if not win+lose else '더 시험'}
TR=load('data/trends/latest.json');cand=[s for s in TR.get('structures',[]) if tests.get(s['name'],{}).get('status')!='버림']
# 유행 두 자리: 잘된 구조가 있으면 하나는 그 변형, 나머지는 아직 안 써 본 구조 중 여러 지역에서 뜨는 순서
good=[s['name'] for s in cand if tests.get(s['name'],{}).get('status')=='변형해서 계속'];last=[k for k,t in tests.items() if E[-1]['id'] in t['episodes'] or set(t['episodes'])&{e['id'] for e in E[-4:]}]
fresh=[s['name'] for s in cand if s['name'] not in tests and s['regions']>=2]+[s['name'] for s in cand if s['name'] in tests and s['name'] not in good+last]
out['trend_tests']=tests;out['trend_candidates']={'keep':good[:2],'new':fresh[:4]}
avg=lambda v:round(sum(v)/len(v),3) if v else None
tr=[r['score'] for r in R if r['attrs'].get('source')=='trend'];ot=[r['score'] for r in R if r['attrs'].get('source')!='trend']
rv='아직(판정된 편 %d/8)'%len(R) if len(R)<8 else '비교 부족(유행 %d편, 그 밖 %d편, 각각 3편 필요)'%(len(tr),len(ot)) if min(len(tr),len(ot))<3 else '유행 평균 %s, 그 밖 평균 %s. %s'%(avg(tr),avg(ot),'유행을 3편으로 늘릴지 사용자에게 묻는다' if avg(tr)>avg(ot)*1.1 else '2편 유지')
if len(R)>=8 and max(r['views'] for r in R)<10000:rv+=' 모든 편이 조회 1만 미만이니 장르 변경도 사용자와 의논한다'
out['trend_share_review']=rv
json.dump(out,open('data/insights.json','w'),ensure_ascii=False,indent=1)
age=(now-dt.datetime.fromisoformat(TR['generated'])).days if TR.get('generated') else None
pc=lambda x:'-' if x is None else f'{x*100:.0f}%'
L=[f"# 주간 요약 {out['generated'][:10]}",'engine/analyze.py가 만든다. 원자료를 다시 읽지 말고 이것과 data/trends/brief.md로 기획한다.','','## 우리 성적(공개 3일 이상)']
L+=[f"- {e['id']}: 점수 {e['score']}, 조회 {e['views']}{'(첫 3일)' if e['basis']=='first3' else '(누적)'}, 유지율 {pc(e['ret'])}, 넘기지 않고 본 비율 어림 {pc(e['stay'])}"+(f", 가장 많이 나간 곳 {e['drop']['from_sec']}~{e['drop']['to_sec']}초" if e['drop'] else '') for e in out['episodes']] or ['- 아직 없음']
if wait:L.append('- 기다리는 편(3일 전이거나 집계 전): '+', '.join(wait))
L+=['','## 유행 구조 시험']+([f"- {k}: {t['status']} (성공 {t['win']}, 실패 {t['lose']}; {', '.join(t['episodes'])})" for k,t in tests.items()] or ['- 아직 없음'])
L+=['','## 이번 주 유행 두 자리 후보',f"- 잘된 구조 변형: {', '.join(good[:2]) or '없음'}",f"- 새로 시험할 순서: {', '.join(f'{k}({ST[k][0]})' for k in fresh[:4]) or '없음. data/trends/brief.md가 없거나 오래됐는지 본다'}",f"- 트렌드 자료: {'없음' if age is None else f'{age}일 전 수집'}",f"- 유행 비중 검토: {rv}"]
g=out['monetization'];L+=['',f"## 수익화 목표(어림값)",f"- 최근 90일 조회 {g['views_90d']}회, "+', '.join(f"{x['name']} {x['progress_pct']}%" for x in g['goals'][:2])]
open('data/weekly_brief.md','w').write('\n'.join(L)+'\n');print('\n'.join(L))
