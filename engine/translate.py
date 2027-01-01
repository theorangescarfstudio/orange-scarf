"""data/episodes.json의 i18n(번역 제목·설명)을 공개된 유튜브 영상에 넣는다. .github/workflows/translate.yml이 매일 실행.
- 이미 있는 언어는 덮어쓰지 않는다. 영어 제목·설명은 바꾸지 않는다. 우리 채널이 아니면 멈춘다.
- 필요한 값: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (GitHub Secrets). 로그가 공개되므로 값은 찍지 않는다."""
import os,json,sys,urllib.parse,urllib.request,urllib.error
CHANNEL='UCizPYcT9W_j9F0xRL438xZA'
def norm(s):return ' '.join(s.split()).casefold()
def base(l):return l.lower().replace('_','-').split('-')[0]
def find(e,vids):
    """에피소드에 맞는 영상 하나. youtube_id 우선, 없으면 제목이 같은 영상이 딱 하나일 때만."""
    if e.get('youtube_id'):return next((v for v in vids if v['id']==e['youtube_id']),None)
    used=norm(e['title']);m=[v for v in vids if norm(v['snippet']['title']).startswith(used)]
    if len(m)>1:print(e['id'],'같은 제목이 여러 개라 건너뜀:',[v['id'] for v in m])
    return m[0] if len(m)==1 else None
def plan(e,v):
    """(part, body, 새 언어) 또는 None. update는 보낸 part 전체를 바꾸므로 기존 값을 그대로 함께 보낸다."""
    s=v['snippet'];old=v.get('localizations') or {};have={base(k) for k in old}
    new={k:{'title':x['title'],'description':x['description']} for k,x in (e.get('i18n') or {}).items() if base(k) not in have}
    if not new:return None
    for k,x in new.items():
        if len(x['title'])>100:sys.exit(f"{e['id']} {k} 제목이 100자를 넘음")
    body={'id':v['id'],'localizations':{**old,**new}};part='localizations'
    if not s.get('defaultLanguage'):
        part='snippet,localizations'
        body['snippet']={k:s[k] for k in('title','description','tags','categoryId','defaultAudioLanguage') if k in s};body['snippet']['defaultLanguage']='en'
    return part,body,sorted(new)
def call(url,data=None,method=None,tok=None,form=False):
    h={}
    if tok:h['Authorization']='Bearer '+tok
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
        data=(urllib.parse.urlencode(data) if form else json.dumps(data,ensure_ascii=False)).encode()
    try:return json.load(urllib.request.urlopen(urllib.request.Request(url,data=data,headers=h,method=method),timeout=30))
    except urllib.error.HTTPError as x:
        try:r=json.load(x).get('error');r=r if isinstance(r,str) else r['errors'][0]['reason']
        except Exception:r='?'
        sys.exit(f'요청 실패 {x.code} {r}')
def main():
    S=[os.environ.get(k,'').strip() for k in('YT_CLIENT_ID','YT_CLIENT_SECRET','YT_REFRESH_TOKEN')]
    if not any(S):print('유튜브 권한이 아직 없어 건너뜀');return
    if not all(S):sys.exit('YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN 중 빠진 값이 있음')
    a=call('https://oauth2.googleapis.com/token',dict(client_id=S[0],client_secret=S[1],refresh_token=S[2],grant_type='refresh_token'),form=True)
    tok=a['access_token'];print('권한 범위:',a.get('scope'))
    api=lambda p,**k:call('https://www.googleapis.com/youtube/v3/'+p+'?'+urllib.parse.urlencode(k),tok=tok)
    me=api('channels',part='id,contentDetails',mine='true').get('items',[])
    if [c['id'] for c in me]!=[CHANNEL]:sys.exit('권한을 준 채널이 Orange Scarf Stories가 아님')
    up=me[0]['contentDetails']['relatedPlaylists']['uploads']
    ids=[i['contentDetails']['videoId'] for i in api('playlistItems',part='contentDetails',playlistId=up,maxResults=50).get('items',[])]
    vids=api('videos',part='snippet,localizations,status',id=','.join(ids)).get('items',[]) if ids else []
    vids=[v for v in vids if v['snippet']['channelId']==CHANNEL and v['status']['privacyStatus']=='public']
    for e in json.load(open('data/episodes.json')):
        if not e.get('i18n'):continue
        v=find(e,vids)
        if not v:print(e['id'],'공개 영상 없음');continue
        p=plan(e,v)
        if not p:print(e['id'],v['id'],'이미 있음');continue
        part,body,langs=p
        r=call('https://www.googleapis.com/youtube/v3/videos?'+urllib.parse.urlencode({'part':part}),body,'PUT',tok)
        miss=[l for l in langs if base(l) not in {base(k) for k in r.get('localizations',{})}]
        if miss:sys.exit(f"{e['id']} 저장 확인 실패 {miss}")
        print(e['id'],v['id'],'추가',langs)
if __name__=='__main__':main()
