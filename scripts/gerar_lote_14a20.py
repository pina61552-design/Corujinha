#!/usr/bin/env python3
"""Gera os JSONs dos videos do dia da semana 07/12 a 13/12 (perfil, Pagina e Shorts do YouTube).
Uso: python3 scripts/gerar_lote.py   (escreve em data/lote_14a20/)"""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, 'data', 'lote_14a20'); os.makedirs(OUT, exist_ok=True)
FIN = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
TIPO = {1:'multipla',2:'verdadeiro-falso',3:'niveis',4:'tematico',7:'bandeiras',8:'emojis',13:'quem-sou-eu',14:'relampago'}
MUS = {1:'curiosidade-leve',4:'curiosidade-leve',7:'curiosidade-leve',3:'tensao',13:'tensao',14:'rapida-120bpm',8:'leve-divertida'}
NOMES = {1:'Fácil',2:'Médio',3:'Difícil',4:'Impossível'}
PN = {4:'quatro', 6:'seis'}
NUM = {1:'um',2:'dois',3:'três',4:'quatro'}
PAL = [('#032a3a','#0f8a96','#04303f','rgba(40,200,210,.20)','rgba(2,30,40,.6)'),
       ('#2a0a3a','#8a2be2','#1d0630','rgba(190,120,255,.20)','rgba(30,5,50,.6)'),
       ('#3a1a05','#e0701a','#2a1203','rgba(255,170,90,.20)','rgba(50,20,2,.6)'),
       ('#062a14','#1faa59','#04200f','rgba(90,230,150,.20)','rgba(2,40,18,.6)'),
       ('#3a0a14','#d6284a','#2a050c','rgba(255,110,140,.20)','rgba(50,5,15,.6)'),
       ('#0a1a3a','#2b6be2','#06122a','rgba(110,160,255,.20)','rgba(5,15,50,.6)')]
COR = ['#F97316','#22D3EE','#FACC15','#10B981','#EC4899','#A855F7']
# ---- conteudo: (modelo, tema, itens) ----
# M1/M3/M4: (pergunta, certa, errada, errada)   M7: (cod, pais, capital, curiosidade, e1, e2)
# M8: (categoria, [emojis], leitura, resposta, e1, e2)   M13: (pista, resposta, e1, e2)   M14: (pergunta, certa, errada)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conteudo_14a20 import C

from ganchos_variados import gancho_v
GANCHOS = {1:("Poucas pessoas acertam as {N} perguntas de {T}. Será que você consegue?","VOCÊ ACERTA TUDO?","Poucas pessoas acertam as {N} perguntas de <b>{T}</b>. Será que você consegue?"),
 2:("Aposto que você erra pelo menos uma de {T}. Prove que estou errado!","APOSTO QUE VOCÊ ERRA","Aposto que você erra <b>pelo menos uma</b> de {T}. Prove que estou errado!"),
 3:("A primeira pergunta de {T} engana muita gente. Será que você cai nela?","PEGADINHA NA 1ª","A primeira pergunta de <b>{T}</b> engana muita gente. Será que você cai nela?"),
 4:("Você tem só 5 segundos por pergunta. Um erro e o desafio acaba!","5 SEGUNDOS. SEM ERROS.","Você tem só <b>5 segundos</b> por pergunta. Um erro e o desafio acaba!"),
 5:("Todo mundo se acha bom em {T}. Vamos ver se você é mesmo?","SERÁ QUE ERRA?","Todo mundo se acha bom em <b>{T}</b>. Vamos ver se você é mesmo?")}
ordem_fin = [t for t in FIN if any(f['fala'] for f in FIN[t])]
def final_fb(k, tema):
    t = ordem_fin[k % len(ordem_fin)]; fr = FIN[t][(k // len(ordem_fin)) % len(FIN[t])]
    return t, fr['fala'].replace('{TEMA}', tema.lower()), fr['ecra'].replace('{TEMA}', tema.upper())

def montar(vid, chave, plataforma, k):
    m, tema, itens = C[chave]; g = (k % 5) + 1; T = tema.lower()
    v = {'video_id': vid, 'tipo': TIPO[m], 'titulo': gancho_v(GANCHOS[g], g, k)[1].capitalize() + ': Quiz de ' + tema, 'tema': tema, 'modelo': m,
         'formato': ['9:16'], 'categoria': 'short', 'duracao_alvo_s': 60, 'lingua': 'pt-AO', 'lingua_ecra': 'pt-BR',
         'voz': 'Kokoro pm_alex', 'musica': MUS.get(m, 'curiosidade-leve'), 'musica_db': -18, 'gancho': g,
         'gancho_texto': gancho_v(GANCHOS[g], g, k)[2].replace('{T}', T).replace('{N}', PN[len(itens)]), 'gancho_fala': gancho_v(GANCHOS[g], g, k)[0].replace('{T}', T).replace('{N}', PN[len(itens)]), 'total_perguntas': len(itens)}
    if m == 14: v['voz_velocidade'] = 1.2
    p = PAL[k % len(PAL)]
    v['paleta'] = dict(zip(['a','b','c','vidro','sombra'], p)); v['cor_tema'] = COR[k % len(COR)]
    cont = []
    for i, it in enumerate(itens):
        if m in (1, 3, 4):
            q, ce, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, ce)
            pre = ('Nível %s. ' % NUM[i+1]) if m == 3 else ''
            d = {'pergunta': q, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': pre + q + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': pre + q}
            if m == 3: d['nivel'] = i + 1; d['nome_nivel'] = NOMES[i+1]
        elif m == 7:
            cod, pais, cap, cur, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, pais)
            d = {'imagem': 'assets/bandeiras/%s.png' % cod, 'pais': pais, 'capital': cap, 'curiosidade': cur, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'De que país é esta bandeira? ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'De que país é esta bandeira?'}
        elif m == 8:
            cat, em, leit, res, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, res)
            d = {'categoria': cat, 'emojis': em, 'resposta': res, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'Categoria %s. %s ' % (cat, leit) + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'Categoria %s. %s' % (cat, leit)}
        elif m == 13:
            pista, res, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, res)
            d = {'pistas': [pista], 'resposta': res, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'Quem sou eu? ' + pista + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'Quem sou eu? ' + pista}
        elif m == 14:
            q, ce, e1 = it; pos = (i + k) % 2; ops = [e1]; ops.insert(pos, ce)
            d = {'pergunta': q, 'opcoes': ops, 'correta': 'AB'[pos], 'tempo': 5, 'narracao': '%s A, %s, ou B, %s?' % (q, ops[0], ops[1]), 'pergunta_fala': q}
        cont.append(d)
    v['conteudo'] = cont
    if plataforma == 'youtube':
        v['fecho'] = 'youtube'; v['conclusao_texto'] = 'Gostou? <b>Inscreva-se</b> no canal!'
        v['conclusao_fala'] = 'Gostou do desafio? Inscreva-se no canal e ative o sininho!'
        v['publicacao'] = {'titulo_youtube': (v['titulo'] + ' #Shorts')[:100], 'descricao': 'Quiz de %s. Será que você acerta tudo? Novo quiz todos os dias.' % tema,
                           'hashtags': ['#quiz', '#shorts', '#culturageral', '#desafio']}
    else:
        t, fala, ecra = final_fb(k, tema); v['final_tipo'] = t; v['conclusao_fala'] = fala; v['conclusao_texto'] = ecra
        v['publicacao'] = {'titulo_youtube': v['titulo'], 'descricao': 'Quiz de %s. Será que você acerta tudo? Segue o perfil: tem quiz novo todos os dias.' % tema,
                           'hashtags': ['#quiz', '#culturageral', '#desafio', '#' + re.sub(r'\W', '', tema.lower())]}
    if plataforma != 'perfil': v['duracao_livre'] = True; v['duracao_alvo_s'] = 100   # Pagina e YouTube Shorts: 50 a 90 s, nada se encurta
    v['capa'] = {'texto': gancho_v(GANCHOS[g], g, k)[1], 'cor': '#facc15', 'imagem': 'assets/capas/%s.png' % vid}
    return v

lista = []
perf = ['P%d' % i for i in range(1, 16)]; sh = ['S%d' % i for i in range(1, 13)]
for i, ch in enumerate(perf):  lista.append((301 + i, ch, 'perfil', i + 5))
for i, ch in enumerate(sh):    lista.append((321 + i, ch, 'pagina', 20 + i)); lista.append((341 + i, ch, 'youtube', 32 + i))
indice = {}
for n, ch, pl, k in lista:
    vid = 'quiz_%03d' % n; v = montar(vid, ch, pl, k)
    json.dump(v, open(os.path.join(OUT, vid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    indice[vid] = {'plataforma': pl, 'conteudo': ch, 'modelo': C[ch][0], 'tema': C[ch][1]}
json.dump(indice, open(os.path.join(OUT, '_indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(lista), 'videos gerados em', OUT)
