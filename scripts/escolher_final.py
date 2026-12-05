#!/usr/bin/env python3
"""Escolhe o final (conclusao_fala / conclusao_texto) de um video do Facebook.
Uso: python3 scripts/escolher_final.py data/quiz_NNN.json
- sorteia um tipo diferente do ultimo usado (agenda/ultimo_final.txt)
- escolhe uma frase do tipo e substitui {TEMA}
- NAO mexe em videos com fecho 'youtube'
"""
import json, os, random, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caminho = sys.argv[1]
V = json.load(open(caminho, encoding='utf-8'))
if V.get('fecho') == 'youtube':
    print('Fecho do YouTube: nada a alterar.'); sys.exit(0)
F = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
ultimo_f = os.path.join(RAIZ, 'agenda', 'ultimo_final.txt')
ultimo = open(ultimo_f).read().strip() if os.path.exists(ultimo_f) else ''
tipos = [t for t, frases in F.items() if t != ultimo and any(fr['fala'] for fr in frases)]
tipo = random.choice(tipos)
fr = random.choice([x for x in F[tipo] if x['fala']])
tema = V.get('tema', 'este tema')
V['conclusao_fala'] = fr['fala'].replace('{TEMA}', tema.lower())
V['conclusao_texto'] = fr['ecra'].replace('{TEMA}', tema.upper())
V['final_tipo'] = tipo
json.dump(V, open(caminho, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(ultimo_f, 'w').write(tipo)
print('Final escolhido:', tipo, '|', V['conclusao_fala'])
