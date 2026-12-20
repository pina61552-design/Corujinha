#!/usr/bin/env python3
"""2.a leva da semana 21 a 27/12 (qua 23 a dom 27): agenda + fila. Uso: python3 scripts/montar_fila_21a27b.py"""
import json, datetime as dt
D = dt.timedelta; fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
fila = json.load(open('agenda/fila.json', encoding='utf-8')); ja = {(x['json'], x.get('acao', 'render')) for x in fila}
agora = dt.datetime.now(dt.timezone.utc) - D(minutes=2)
ag = json.load(open('agenda/agenda_21a27_dezembro.json', encoding='utf-8')); igtt = json.load(open('agenda/agenda_ig_tt_21a27_dezembro.json', encoding='utf-8')); novos = []; kr = 0
q = lambda n: 'data/lote_21a27/quiz_%03d.json' % n
def render(j, pl, slot):
    global kr
    if (j, 'render') in ja: return
    novos.append({'quando_utc': fmt(agora + D(seconds=kr)), 'acao': 'render', 'json': j, 'formato': '9x16', 'plataforma': pl, 'slot_utc': fmt(slot)}); kr += 1
def pub(j, dest, pl, slot):
    if (j, 'publicar') not in ja: novos.append({'quando_utc': fmt(slot), 'acao': 'publicar', 'json': j, 'destinos': dest, 'plataforma': pl})
for d in range(2, 7):   # 23 a 27/12
    dia = dt.datetime(2026, 12, 21, tzinfo=dt.timezone.utc) + D(days=d); dom = d == 6
    perf = [601 + 2 * d, 602 + 2 * d]
    for n, (h, m) in zip(perf, [(14, 30), (20, 30)]):
        slot = dia + D(hours=h, minutes=m); ag.append({'quando_utc': fmt(slot), 'plataforma': 'perfil', 'tipo': '1 min, 4 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'perfil', slot)
    s_idx = [13, 14, 15] if dom else [5 + 2 * (d - 2), 6 + 2 * (d - 2)]
    ytt = [(15, 0), (18, 30), (21, 30)] if dom else [(15, 0), (21, 30)]
    pgt = [(15, 30), (19, 0), (22, 0)] if dom else [(15, 30), (20, 30)]
    for s, (h, m) in zip(s_idx, ytt):
        slot = dia + D(hours=h, minutes=m); n = 650 + s; ag.append({'quando_utc': fmt(slot), 'plataforma': 'youtube', 'tipo': '1 min, 6 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'youtube', slot); pub(q(n), 'youtube', 'youtube', slot)
    for s, (h, m) in zip(s_idx, pgt):
        slot = dia + D(hours=h, minutes=m); n = 630 + s; ag.append({'quando_utc': fmt(slot), 'plataforma': 'pagina', 'tipo': '1 min, 6 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'pagina', slot); pub(q(n), 'facebook_pagina', 'pagina', slot)
    tt = [700 + 3 * (d - 2) + 7 + j for j in range(3)]   # T7.. : quiz_707+
    for n, (h, m) in zip(tt, [(11, 0), (16, 0), (20, 0)]):
        slot = dia + D(hours=h + 3, minutes=m); igtt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'tiktok', 'tipo': '6 perguntas', 'json': q(n), 'publicacao': 'manual_windsor', 'estado': 'criado'}); render(q(n), 'tiktok', slot)
    ig = [630 + s_idx[0], tt[0], 630 + s_idx[1]] if not dom else [630 + 13, 630 + 14, 630 + 15]
    for n, (h, m) in zip(ig, [(12, 0), (18, 0), (21, 0)]):
        slot = dia + D(hours=h + 3, minutes=m); igtt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'instagram', 'tipo': '6 perguntas', 'json': q(n), 'publicacao': 'manual_windsor', 'estado': 'criado'})
ag.sort(key=lambda x: x['quando_utc']); igtt.sort(key=lambda x: x['quando_utc'])
json.dump(ag, open('agenda/agenda_21a27_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(igtt, open('agenda/agenda_ig_tt_21a27_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fila += novos; fila.sort(key=lambda x: x['quando_utc']); json.dump(fila, open('agenda/fila.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(ag), 'FB/YT/perfil;', len(igtt), 'IG/TikTok;', sum(1 for x in novos if x['acao'] == 'render'), 'renders novos;', sum(1 for x in novos if x['acao'] == 'publicar'), 'publicacoes novas')
