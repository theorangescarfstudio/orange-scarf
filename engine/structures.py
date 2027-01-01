"""영상 제목으로 이야기 구조를 어림 분류한다. trends.py(외부 급상승)와 analyze.py(우리 성적)가 같은 이름을 쓴다.
제목만 보는 규칙이라 근사치다. 구조를 더하거나 고치면 VERSION을 올린다(지난주와의 비교가 끊긴다)."""
import re
VERSION=1
S={ # 이름: (설명, 제목 규칙)
'versus':('둘을 맞붙여 누가 이기는지 끝까지 보게 함',r'\bvs\b|versus|who (really )?(wins|won|will win)|one winner|strongest|battle|\brace\b|which (one )?(wins|is (better|faster|stronger))|contra\b|quién (gana|ganará)|quem (ganha|vence)|wer gewinnt|qui (gagne|va gagner)|chi vince|कौन जीत|kaun jeet'),
'what_if':('이상한 가정 하나를 끝까지 밀어붙임',r'what (if|happens|would happen)|imagine if|(y|e) si\b|qué pas(a|aría) si|e se\b|o que aconte(ce|ceria)|was (wäre|passiert),? wenn|et si\b|que se passe|cosa succede|क्या होगा|अगर|kya hoga|\bagar\b'),
'viewer_choice':('시청자에게 고르게 하거나 묻고 답을 보여 줌',r'pick one|choose|which .*(would you|do you)|would you|guess|who is (the|lying)|can you (spot|find|guess)|who ends up|qué harías|cuál (elig|pref)|o que você faria|qual você|was würdest|welche[sr]? .*(du|würd)|que ferais|lequel|cosa faresti|आप क्या करते|aap kya|adivina|adivinhe'),
'only_one':('모두가 외면하거나 틀릴 때 한 사람만 다르게 행동함',r'(everyone|everybody|nobody|no one|they all|all of them).*|the only one|only one who|(todos|nadie|ninguém|todo mundo|jeder|niemand|alle|personne|tout le monde|nessuno|tutti)\b|सब(ने| लोग)|किसी ने|sabne|kisi ne'),
'kindness':('작은 친절이 돌아오거나 사람을 바꿈',r'kind(ness)?\b|helped|\bhelps?\b|held the door|gave (everyone|him|her|away|his|a)|shared? (his|her)|saved (him|her|a)|stranger|homeless|ayud(ó|a|ar)|bondad|ajud(ou|a|ar)|bondade|gentileza|geholfen|hilft|aid(é|e|er)\b|gentillesse|aiut(ò|a|are)|मदद|दया|madad|insaniyat|इंसानियत'),
'hidden_reason':('이상한 행동의 까닭을 마지막에 밝힘',r'why (did|does|is|was|he|she|they)|the (real )?reason|the truth|secret|nobody knew|found out|turns out|por qué|por que|la verdad|a verdade|warum|wahrheit|geheimnis|pourquoi|la vérité|perché|segreto|secreto|segredo|क्यों|सच्चाई|राज़|\bkyun?\b|sachai'),
'reversal':('잘되던 일이나 얕보던 쪽이 뒤집힘',r'\b(until|then)\b (he|she|they|one|it|this)|plot twist|twist|unexpected|regret|instantly|laughed at|wait for (it|the end)|lost everything|but then|never expected|hasta que|inesperad|se arrep|até que|inattendu|jusqu|unerwartet|bis (er|sie|es)|finché|inaspettat|लेकिन|फिर|अंत (में|तक)|\blekin\b|\bphir\b|end tak'),
'relatable_when':('누구나 겪은 순간을 과장해 보여 줌',r'^(when|pov)\b|\bpov\b|how (every|your)|every (sibling|mom|dad|teacher|couple|kid)|be like|types of|^cuando\b|^quando\b|^wenn\b|^quand\b|^जब\b|^jab\b|tipos de|typen von|types de'),
'challenge':('해낼 수 있을지 지켜보게 하는 도전',r'can (he|she|they|i|we|it|a|this)\b|last (one )?to|challenge|surviv|impossible|attempt|for \d+ (days|hours)|\d+ (days|hours)|\breto\b|desafío|desafio|sobreviv|imposible|impossível|schafft|unmöglich|défi\b|sfida|चैलेंज|मुश्किल'),
'scale_up':('점점 커지거나 많아지는 것을 눈으로 봄',r'from (a |an )?.+ to (a |the )?|\d+ ?x\b|biggest|bigger|smallest|tiny|giant|level \d|\d+ times|\$1\b|before (and|vs)|every (time|second|day)|0%? to|1 to|gigante|más grande|maior|größte|riesig|géant|più grande|सबसे (बड़ा|छोटा)'),
'object_lesson':('물건 하나가 마음이나 습관을 대신 보여 줌',r'\b(door|key|bridge|mask|roots?|wall|ladder|rope|fire|campfire|bag|mirror|stone|brick|seed|tree|heart|thread|weight)s?\b|\b(puerta|llave|puente|porta|chave|ponte|tür|schlüssel|brücke|porte|clé|chiave)\b'),
'outcast_wins':('무시당한 사람이 묵묵히 해냄',r'mocked|bullied|underestimat|laughed at|walked over|ignored|rejected|nobody believed|discipline beats|hard work|one more|remember who|only need 1 friend|se burl|humill|humilh|verspottet|ausgelacht|moqu|deriso|pobre|मज़ाक|गरीब|gareeb|garib|mazak'),
}
R={k:re.compile(r,re.I) for k,(_,r) in S.items()}
def classify(title):
    """해시태그를 뗀 제목에서 맞는 구조 이름들. 설명이 없는 제목은 빈 목록."""
    t=re.sub(r'#\S+','',title).replace('’',"'").strip()
    return [k for k,r in R.items() if r.search(t)] if len(t)>=8 else []
