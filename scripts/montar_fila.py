#!/usr/bin/env python3
"""Liga os JSONs do lote (data/lote_07a13) a agenda da semana e cria agenda/fila.json.
- perfil: so renderiza (o video e entregue no chat para o utilizador publicar)
- pagina / youtube: renderiza 3 h antes e publica (publicar.yml -> Zapier) a hora marcada
Uso: python3 scripts/montar_fila.py [HORA_INICIO_UTC ISO]  (inicio dos renders do perfil)"""
import json, sys, datetime as dt
A = 'agenda/agenda_07a13_dezembro.json'
ag = json.load(open(A, encoding='utf-8'))
ini = dt.datetime.fromisoformat(sys.argv[1].replace('Z', '+00:00')) if len(sys.argv) > 1 else dt.datetime(2026, 12, 5, 15, 30, tzinfo=dt.timezone.utc)
ids = {'perfil': iter(range(101, 116)), 'pagina': iter(range(121, 133)), 'youtube': iter(range(141, 153))}
fila = []; kp = 0
fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
for it in sorted(ag, key=lambda x: x['quando_utc']):
    pl = it['plataforma']; t = it['tipo']
    curto = pl == 'perfil' or (pl == 'pagina' and t.startswith('Vídeo de 1 min')) or (pl == 'youtube' and t.startswith('Short'))
    if not curto: continue
    n = next(ids[pl]); caminho = 'data/lote_07a13/quiz_%03d.json' % n
    it['json'] = caminho; it['estado'] = 'criado'
    slot = dt.datetime.fromisoformat(it['quando_utc'].replace('Z', '+00:00'))
    if pl == 'perfil':
        fila.append({'quando_utc': fmt(ini + dt.timedelta(minutes=30 * kp)), 'acao': 'render', 'json': caminho, 'formato': '9x16', 'plataforma': pl, 'slot_utc': it['quando_utc']}); kp += 1
    else:
        fila.append({'quando_utc': fmt(slot - dt.timedelta(hours=3)), 'acao': 'render', 'json': caminho, 'formato': '9x16', 'plataforma': pl, 'slot_utc': it['quando_utc']})
        fila.append({'quando_utc': it['quando_utc'], 'acao': 'publicar', 'json': caminho, 'destinos': 'facebook_pagina' if pl == 'pagina' else 'youtube', 'plataforma': pl})
fila.sort(key=lambda x: x['quando_utc'])
json.dump(fila, open('agenda/fila.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(ag, open(A, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(fila), 'entradas na fila;', sum(1 for x in fila if x['acao'] == 'render'), 'renders,', sum(1 for x in fila if x['acao'] == 'publicar'), 'publicacoes')
