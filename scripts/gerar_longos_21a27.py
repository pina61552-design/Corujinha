#!/usr/bin/env python3
"""Gera os 12 videos longos da semana 21 a 27/12: YouTube (16:9, 15 perguntas, quiz_671 a 676) e Pagina (9:16, 10 perguntas, quiz_681 a 686).
Uso: python3 scripts/gerar_longos_21a27.py   (escreve em data/lote_21a27/)"""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conteudo_longos_21a27 import YT, PG
OUT = os.path.join(RAIZ, 'data', 'lote_21a27'); os.makedirs(OUT, exist_ok=True)
FIN = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
ordem_fin = [t for t in FIN if any(f['fala'] for f in FIN[t])]
PAL = [('#041a3a','#1d6fd1','#031530','rgba(80,160,255,.20)','rgba(2,12,40,.6)'),('#2a0a3a','#8a2be2','#1d0630','rgba(190,120,255,.20)','rgba(30,5,50,.6)'),
       ('#3a1a05','#e0701a','#2a1203','rgba(255,170,90,.20)','rgba(50,20,2,.6)'),('#062a14','#1faa59','#04200f','rgba(90,230,150,.20)','rgba(2,40,18,.6)'),
       ('#3a0a14','#d6284a','#2a050c','rgba(255,110,140,.20)','rgba(50,5,15,.6)'),('#032a3a','#0f8a96','#04303f','rgba(40,200,210,.20)','rgba(2,30,40,.6)')]
COR = ['#F97316','#22D3EE','#FACC15','#10B981','#EC4899','#A855F7']
MUS = ['curiosidade-leve','leve-divertida','misterio','curiosidade-leve','leve-divertida','tensao']
NUMP = {10: 'Dez', 15: 'Quinze'}
GY = ["{N} perguntas de {T}. Será que você acerta todas?", "Você sabe tudo sobre {T}? São {n} perguntas, com quatro opções cada.",
      "Desafio de {T}: {n} perguntas e dez segundos para pensar em cada uma.", "{N} perguntas de {T}. Só os craques passam do meio!",
      "Pegue papel e caneta: {n} perguntas de {T} para testar o seu conhecimento.", "{N} perguntas de {T}. Vale chamar um amigo para competir!"]
GP = ["{N} perguntas de {T}. Poucas pessoas acertam todas!", "Você sabe tudo sobre {T}? São {n} perguntas.",
      "Desafio de {T}: {n} perguntas, quatro opções e dez segundos em cada.", "{N} perguntas de {T}. Será que você passa?",
      "Teste valendo: {n} perguntas de {T}.", "{N} perguntas de {T}. Chame alguém para jogar com você!"]
def montar(vid, tema, itens, k, yt):
    n = len(itens); T = tema if tema in ('Ásia', 'Brasil', 'Planeta Terra') else tema.lower(); g = (GY if yt else GP)[k % 6]
    fala = g.replace('{N}', NUMP[n]).replace('{n}', {10: 'dez', 15: 'quinze'}[n]).replace('{T}', T)
    texto = re.sub(r'^(\w+)', lambda m: m.group(1), fala)
    for w in (T,): texto = texto.replace(w, '<b>%s</b>' % w, 1)
    p = PAL[k % 6]; cont = []
    for i, (q, ce, e1, e2, e3, ex) in enumerate(itens):
        ops = [e1, e2, e3]; pos = (i + k) % 4; ops.insert(pos, ce)
        cont.append({'pergunta': q, 'opcoes': ops, 'correta': 'ABCD'[pos], 'tempo': 10,
                     'narracao': q + ' ' + ' '.join('%s, %s.' % ('ABCD'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': q, 'explicacao': ex})
    v = {'video_id': vid, 'tipo': 'multipla', 'titulo': 'Quiz de %s: %d perguntas, quantas você acerta?' % (tema, n), 'tema': tema, 'modelo': 1,
         'formato': ['16:9' if yt else '9:16'], 'categoria': 'longo', 'duracao_alvo_s': 420 if yt else 240, 'lingua': 'pt-AO', 'lingua_ecra': 'pt-BR',
         'voz': 'Edge pt-BR-AntonioNeural', 'musica': MUS[k % 6], 'musica_db': -18, 'gancho': 3, 'gancho_texto': texto, 'gancho_fala': fala}
    if yt:
        v['conclusao_texto'] = 'Gostou do desafio? <b>Inscreva-se</b> no canal!'
        v['conclusao_fala'] = 'Se você gostou deste quiz, inscreva-se no canal e ative o sininho. Até o próximo desafio!'; v['fecho'] = 'youtube'
    else:
        t = ordem_fin[(k + 3) % len(ordem_fin)]; fr = FIN[t][((k + 3) // len(ordem_fin)) % len(FIN[t])]
        v['final_tipo'] = t; v['conclusao_fala'] = fr['fala'].replace('{TEMA}', T); v['conclusao_texto'] = fr['ecra'].replace('{TEMA}', tema.upper())
    v.update({'total_perguntas': n, 'paleta': dict(zip(['a','b','c','vidro','sombra'], p)), 'cor_tema': COR[k % 6],
              'capa': {'texto': '%d PERGUNTAS' % n, 'cor': '#facc15', 'imagem': 'assets/capas/%s.png' % vid},
              'publicacao': {'titulo_youtube': 'Quiz de %s: %d perguntas, quantas você acerta?' % (tema, n),
                             'descricao': 'Teste seu conhecimento de %s com %d perguntas de 4 opções. Você tem 10 segundos em cada uma. Quantas você acertou?' % (T, n),
                             'hashtags': ['#quiz', '#' + re.sub(r'\W', '', T), '#culturageral', '#desafio']}, 'conteudo': cont})
    return v
c = 0
for base, d, yt in ((671, YT, True), (681, PG, False)):
    for i, ch in enumerate(sorted(d, key=lambda x: int(x[1:]))):
        tema, itens = d[ch]; vid = 'quiz_%03d' % (base + i); v = montar(vid, tema, itens, i + (0 if yt else 2), yt)
        json.dump(v, open(os.path.join(OUT, vid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); c += 1
print(c, 'videos longos gerados em', OUT)
