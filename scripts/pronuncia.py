#!/usr/bin/env python3
"""Prepara o texto para o Kokoro (pt-BR): corrige palavras que ele le mal e escreve numeros por extenso.
Para corrigir uma palavra nova: acrescenta uma linha em data/pronuncia.json  {"palavra": "como se deve ler"}.
"""
import json, os, re
from num2words import num2words
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = {
    'Wi-Fi': 'uai-fai', 'WiFi': 'uai-fai', 'Wireless Fidelity': 'uáirles fidéliti', 'e-mail': 'i-meiu', 'email': 'i-meiu',
    'mouse': 'máuse', 'site': 'saite', 'online': 'onláin', 'internet': 'internéti', 'Google': 'Gúgol', 'YouTube': 'Iutúbi',
    'Facebook': 'Feicibuque', 'Instagram': 'Instagrã', 'TikTok': 'Tiquetóque', 'Wall-E': 'Uóli', 'WALL-E': 'Uóli',
    'Jurassic Park': 'Jurássic Párqui', 'Hollywood': 'Rólividi', 'Olympus Mons': 'Olímpus Mons', 'Reykjavik': 'Rêquiavique',
    'Uagadugu': 'Uagadugu', 'Ulan Bator': 'Ulã Bátor', 'Camberra': 'Camberra', 'Nobel': 'Nobél', 'QI': 'quê í',
    'DNA': 'dê ene á', 'USB': 'u ésse bê', 'PC': 'pê cê', 'GPS': 'gê pê ésse', 'IA': 'í á', 'CPU': 'cê pê u',
    'TV': 'tê vê', 'ONU': 'Onu', 'NASA': 'Nása', 'FIFA': 'Fífa', 'UFC': 'u éfe cê', 'km': 'quilômetros', 'kg': 'quilos',
    'Corujinha': 'Corujinha', 'ok': 'ôquei', 'OK': 'ôquei',
}
def _dic():
    d = dict(BASE); p = os.path.join(RAIZ, 'data', 'pronuncia.json')
    if os.path.exists(p): d.update(json.load(open(p, encoding='utf-8')))
    return d
def _num(m):
    s = m.group(0)
    try:
        if re.fullmatch(r'\d+%', s): return num2words(int(s[:-1]), lang='pt_BR') + ' por cento'
        n = int(s.replace('.', ''))
        if 1100 <= n <= 2100 and '.' not in s: return num2words(n, lang='pt_BR', to='year').replace(',', '')
        return num2words(n, lang='pt_BR')
    except Exception: return s
def preparar(txt):
    for k, v in sorted(_dic().items(), key=lambda kv: -len(kv[0])):
        txt = re.sub(r'(?<![\wÀ-ÿ])' + re.escape(k) + r'(?![\wÀ-ÿ])', v, txt)
    txt = re.sub(r'\d+(?:\.\d{3})*%?', _num, txt)
    return re.sub(r'\s+', ' ', txt).strip()
if __name__ == '__main__':
    import sys; print(preparar(' '.join(sys.argv[1:])))
