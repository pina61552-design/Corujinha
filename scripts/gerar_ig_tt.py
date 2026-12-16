#!/usr/bin/env python3
"""Gera os 18 videos de 10 perguntas (TikTok 3/dia, seg 14 a sab 19/12; o 1.o de cada dia tambem vai ao Instagram).
Uso: python3 scripts/gerar_ig_tt.py   (escreve em data/lote_ig_tt_14a19/ quiz_401 a quiz_418)"""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conteudo_ig_tt import T
OUT = os.path.join(RAIZ, 'data', 'lote_ig_tt_14a19'); os.makedirs(OUT, exist_ok=True)
FIN = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
ordem_fin = [t for t in FIN if any(f['fala'] for f in FIN[t])]
TIPO = {1: 'multipla', 4: 'tematico'}
PAL = [('#032a3a','#0f8a96','#04303f','rgba(40,200,210,.20)','rgba(2,30,40,.6)'),('#2a0a3a','#8a2be2','#1d0630','rgba(190,120,255,.20)','rgba(30,5,50,.6)'),
       ('#3a1a05','#e0701a','#2a1203','rgba(255,170,90,.20)','rgba(50,20,2,.6)'),('#062a14','#1faa59','#04200f','rgba(90,230,150,.20)','rgba(2,40,18,.6)'),
       ('#3a0a14','#d6284a','#2a050c','rgba(255,110,140,.20)','rgba(50,5,15,.6)'),('#0a1a3a','#2b6be2','#06122a','rgba(110,160,255,.20)','rgba(5,15,50,.6)')]
COR = ['#F97316','#22D3EE','#FACC15','#10B981','#EC4899','#A855F7']
MUS = ['curiosidade-leve', 'leve-divertida', 'curiosidade-leve', 'misterio', 'leve-divertida', 'tensao']
from ganchos_variados import gancho_v
G = {1: ("Poucas pessoas acertam as dez perguntas de {T}. Será que você consegue?", "VOCÊ ACERTA TUDO?", "Poucas pessoas acertam as dez perguntas de <b>{T}</b>. Será que você consegue?"),
     2: ("Aposto que você erra pelo menos uma de {T}. Prove que estou errado!", "APOSTO QUE VOCÊ ERRA", "Aposto que você erra <b>pelo menos uma</b> de {T}. Prove que estou errado!"),
     3: ("A primeira pergunta de {T} engana muita gente. Será que você cai nela?", "PEGADINHA NA 1ª", "A primeira pergunta de <b>{T}</b> engana muita gente. Será que você cai nela?"),
     4: ("Você tem só 5 segundos por pergunta. Dez perguntas, um erro e o desafio acaba!", "5 SEGUNDOS. SEM ERROS.", "Você tem só <b>5 segundos</b> por pergunta. Dez perguntas!"),
     5: ("Todo mundo se acha bom em {T}. Vamos ver se você é mesmo?", "SERÁ QUE ERRA?", "Todo mundo se acha bom em <b>{T}</b>. Vamos ver se você é mesmo?")}
def final_fb(k, tema):
    t = ordem_fin[k % len(ordem_fin)]; fr = FIN[t][(k // len(ordem_fin)) % len(FIN[t])]
    return t, fr['fala'].replace('{TEMA}', tema.lower()), fr['ecra'].replace('{TEMA}', tema.upper())
indice = {}
for k, (tema, m, itens) in enumerate(T):
    vid = 'quiz_%03d' % (401 + k); g = (k % 5) + 1; Tm = tema.lower(); p = PAL[k % 6]
    v = {'video_id': vid, 'tipo': TIPO[m], 'titulo': gancho_v(G[g], g, k)[1].capitalize() + ' Quiz de ' + tema, 'tema': tema, 'modelo': m, 'formato': ['9:16'],
         'categoria': 'short', 'duracao_alvo_s': 150, 'duracao_livre': True, 'lingua': 'pt-AO', 'lingua_ecra': 'pt-BR', 'voz': 'Kokoro pm_alex',
         'musica': MUS[k % 6], 'musica_db': -18, 'gancho': g, 'gancho_texto': gancho_v(G[g], g, k)[2].replace('{T}', Tm), 'gancho_fala': gancho_v(G[g], g, k)[0].replace('{T}', Tm),
         'total_perguntas': 10, 'paleta': dict(zip(['a','b','c','vidro','sombra'], p)), 'cor_tema': COR[k % 6]}
    cont = []
    for i, (q, ce, e1, e2) in enumerate(itens):
        ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, ce)
        cont.append({'pergunta': q, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                     'narracao': q + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': q})
    v['conteudo'] = cont
    t, fala, ecra = final_fb(k + 7, tema); v['final_tipo'] = t; v['conclusao_fala'] = fala; v['conclusao_texto'] = ecra
    tag = '#' + re.sub(r'\W', '', tema.lower())
    v['publicacao'] = {'titulo_youtube': v['titulo'], 'descricao': 'Quiz de %s com 10 perguntas. Será que você acerta tudo?' % tema,
                       'hashtags': ['#quiz', '#culturageral', '#desafio', tag]}
    v['capa'] = {'texto': gancho_v(G[g], g, k)[1], 'cor': '#facc15', 'imagem': 'assets/capas/%s.png' % vid}
    json.dump(v, open(os.path.join(OUT, vid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    indice[vid] = {'tema': tema, 'modelo': m, 'plataformas': ['tiktok'] + (['instagram'] if k % 3 == 0 else [])}
json.dump(indice, open(os.path.join(OUT, '_indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(indice), 'videos gerados em', OUT)
