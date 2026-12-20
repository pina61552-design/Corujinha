#!/usr/bin/env python3
"""Gera os JSON da semana 28/12 a 3/1 (1.a leva). Uso: python3 scripts/gerar_lote_28a03.py  (escreve em data/lote_21a27/)
Perfil quiz_601+ (4 perguntas) | Pagina quiz_631+ e YouTube quiz_651+ (mesmo conteudo S, 6 perguntas) | TikTok/Instagram quiz_701+ (6 perguntas).
Voz: Edge pt-BR-AntonioNeural (padrao do voz.py). Imagens: campo imagem_prompt por pergunta (render gera no GitHub Actions)."""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, 'data', 'lote_28a03'); os.makedirs(OUT, exist_ok=True)
from conteudo_28a03 import C
from ganchos_variados import gancho_v
FIN = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
TIPO = {1:'multipla',2:'verdadeiro-falso',3:'niveis',4:'tematico',13:'quem-sou-eu'}
NOMES = {1:'Fácil',2:'Médio',3:'Difícil',4:'Impossível'}; NUM = {1:'um',2:'dois',3:'três',4:'quatro'}; PN = {4:'quatro',6:'seis'}
PAL = [('#032a3a','#0f8a96','#04303f','rgba(40,200,210,.20)','rgba(2,30,40,.6)'),('#2a0a3a','#8a2be2','#1d0630','rgba(190,120,255,.20)','rgba(30,5,50,.6)'),
       ('#3a1a05','#e0701a','#2a1203','rgba(255,170,90,.20)','rgba(50,20,2,.6)'),('#062a14','#1faa59','#04200f','rgba(90,230,150,.20)','rgba(2,40,18,.6)'),
       ('#3a0a14','#d6284a','#2a050c','rgba(255,110,140,.20)','rgba(50,5,15,.6)'),('#0a1a3a','#2b6be2','#06122a','rgba(110,160,255,.20)','rgba(5,15,50,.6)')]
COR = ['#F97316','#22D3EE','#FACC15','#10B981','#EC4899','#A855F7']
SUF = ', realistic photograph, high detail, no text, no letters, no logos'
GANCHOS = {1:("Poucas pessoas acertam as {N} perguntas de {T}. Será que você consegue?","VOCÊ ACERTA TUDO?","Poucas pessoas acertam as {N} perguntas de <b>{T}</b>. Será que você consegue?"),
 2:("Aposto que você erra pelo menos uma de {T}. Prove que estou errado!","APOSTO QUE VOCÊ ERRA","Aposto que você erra <b>pelo menos uma</b> de {T}. Prove que estou errado!"),
 3:("A primeira pergunta de {T} engana muita gente. Será que você cai nela?","PEGADINHA NA 1ª","A primeira pergunta de <b>{T}</b> engana muita gente. Será que você cai nela?"),
 4:("Você tem só 5 segundos por pergunta. Um erro e o desafio acaba!","5 SEGUNDOS. SEM ERROS.","Você tem só <b>5 segundos</b> por pergunta. Um erro e o desafio acaba!"),
 5:("Todo mundo se acha bom em {T}. Vamos ver se você é mesmo?","SERÁ QUE ERRA?","Todo mundo se acha bom em <b>{T}</b>. Vamos ver se você é mesmo?")}
ordem_fin = [t for t in FIN if any(f['fala'] for f in FIN[t])]
def final_fb(k, tema):
    t = ordem_fin[k % len(ordem_fin)]; fr = FIN[t][(k // len(ordem_fin)) % len(FIN[t])]
    return t, fr['fala'].replace('{TEMA}', tema.lower()), fr['ecra'].replace('{TEMA}', tema.upper())
def op3(i, k, certa, e1, e2):
    ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, certa); return ops, 'ABC'[pos]
def montar(vid, ch, pl, k):
    m, tema, itens = C[ch]; g = (k % 5) + 1; T = tema.lower(); N = PN[len(itens)]
    gf, gc, gt = gancho_v(GANCHOS[g], g, k); p = PAL[k % 6]
    v = {'video_id': vid, 'tipo': TIPO[m], 'titulo': gc.capitalize() + ': Quiz de ' + tema, 'tema': tema, 'modelo': m, 'formato': ['9:16'], 'categoria': 'short',
         'duracao_alvo_s': 60, 'lingua': 'pt-AO', 'lingua_ecra': 'pt-BR', 'voz': 'Edge pt-BR-AntonioNeural', 'musica': 'tensao' if m in (3, 13) else 'curiosidade-leve', 'musica_db': -18,
         'gancho': g, 'gancho_texto': gt.replace('{T}', T).replace('{N}', N), 'gancho_fala': gf.replace('{T}', T).replace('{N}', N), 'total_perguntas': len(itens),
         'paleta': dict(zip(['a','b','c','vidro','sombra'], p)), 'cor_tema': COR[k % 6]}
    cont = []
    for i, it in enumerate(itens):
        img = it[-1] if isinstance(it[-1], str) and re.search(r'[a-z]{4,} [a-z]{3,}', it[-1]) and m != 0 and ((m == 2 and len(it) == 4) or (m != 2 and len(it) == 5)) else None
        if m in (1, 3, 4):
            q, ce, e1, e2 = it[:4]; ops, cor = op3(i, k, ce, e1, e2); pre = ('Nível %s. ' % NUM[i+1]) if m == 3 else ''
            d = {'pergunta': q, 'opcoes': ops, 'correta': cor, 'tempo': 5, 'narracao': pre + q + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': pre + q}
            if m == 3: d['nivel'] = i + 1; d['nome_nivel'] = NOMES[i+1]
        elif m == 13:
            pista, res, e1, e2 = it[:4]; ops, cor = op3(i, k, res, e1, e2)
            d = {'pistas': [pista], 'resposta': res, 'opcoes': ops, 'correta': cor, 'tempo': 5, 'narracao': 'Quem sou eu? ' + pista + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'Quem sou eu? ' + pista}
        elif m == 2:
            af, cor, ex = it[:3]
            d = {'afirmacao': af, 'correta': cor, 'tempo': 5, 'narracao': 'Verdadeiro ou falso? ' + af, 'pergunta_fala': 'Verdadeiro ou falso? ' + af, 'explicacao': ex}
        if img: d['imagem_prompt'] = img + SUF
        cont.append(d)
    v['conteudo'] = cont
    if pl == 'youtube':
        v['fecho'] = 'youtube'; v['conclusao_texto'] = 'Gostou? <b>Inscreva-se</b> no canal!'; v['conclusao_fala'] = 'Gostou do desafio? Inscreva-se no canal e ative o sininho!'
        v['publicacao'] = {'titulo_youtube': (v['titulo'] + ' #Shorts')[:100], 'descricao': 'Quiz de %s. Será que você acerta tudo? Novo quiz todos os dias no canal Teste Seu Conhecimento.' % tema, 'hashtags': ['#quiz', '#shorts', '#culturageral', '#desafio']}
    else:
        t, fala, ecra = final_fb(k, tema); v['final_tipo'] = t; v['conclusao_fala'] = fala; v['conclusao_texto'] = ecra
        v['publicacao'] = {'titulo_youtube': v['titulo'], 'descricao': 'Quiz de %s. Será que você acerta tudo?' % tema, 'hashtags': ['#quiz', '#culturageral', '#desafio', '#' + re.sub(r'\W', '', tema.lower())]}
    if pl != 'perfil': v['duracao_livre'] = True; v['duracao_alvo_s'] = 100
    v['capa'] = {'texto': gc, 'cor': '#facc15', 'imagem': 'assets/capas/%s.png' % vid}
    return v
lista = []
for ch in C:
    i = int(ch[1:]) - 1
    if ch[0] == 'P': lista.append((801 + i, ch, 'perfil', 140 + i))
    elif ch[0] == 'S': lista.append((831 + i, ch, 'pagina', 160 + i)); lista.append((851 + i, ch, 'youtube', 172 + i))
    else: lista.append((901 + i, ch, 'tiktok', 190 + i))
ind = {}
for n, ch, pl, k in lista:
    vid = 'quiz_%03d' % n; v = montar(vid, ch, pl, k)
    assert all('imagem_prompt' in x for x in v['conteudo']), vid + ': todas as perguntas tem de ter imagem'
    json.dump(v, open(os.path.join(OUT, vid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ind[vid] = {'plataforma': pl, 'conteudo': ch, 'modelo': C[ch][0], 'tema': C[ch][1], 'imagens': sum(1 for x in v['conteudo'] if 'imagem_prompt' in x)}
json.dump(ind, open(os.path.join(OUT, '_indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(lista), 'videos em', OUT)
