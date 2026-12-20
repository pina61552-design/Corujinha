#!/usr/bin/env python3
"""1.a leva da semana 28/12 a 3/1 (seg 28 e ter 29): agenda + fila de renders/publicacoes. Uso: python3 scripts/montar_fila_21a27.py"""
import json, datetime as dt
D = dt.timedelta; fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
fila = json.load(open('agenda/fila.json', encoding='utf-8')); ja = {(x['json'], x.get('acao', 'render')) for x in fila}
ini = dt.datetime(2026, 12, 21, 12, 0, tzinfo=dt.timezone.utc)
ag = []; ig_tt = []; novos = []; kr = 0
def q(n): return 'data/lote_28a03/quiz_%03d.json' % n
def render(j, pl, slot):
    global kr
    if (j, 'render') in ja: return
    novos.append({'quando_utc': fmt(ini + D(minutes=20 * kr)), 'acao': 'render', 'json': j, 'formato': '9x16', 'plataforma': pl, 'slot_utc': fmt(slot)}); kr += 1
dias = [dt.datetime(2026, 12, 28, tzinfo=dt.timezone.utc), dt.datetime(2026, 12, 29, tzinfo=dt.timezone.utc)]
for d, dia in enumerate(dias):
    for j, (h, m) in enumerate([(14, 30), (20, 30)]):
        slot = dia + D(hours=h, minutes=m); n = 801 + 2 * d + j
        ag.append({'quando_utc': fmt(slot), 'plataforma': 'perfil', 'tipo': '1 min, 4 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'perfil', slot)
    for j, (h, m) in enumerate([(15, 0), (21, 30)]):
        slot = dia + D(hours=h, minutes=m); n = 851 + 2 * d + j
        ag.append({'quando_utc': fmt(slot), 'plataforma': 'youtube', 'tipo': '1 min, 6 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'youtube', slot)
        if (q(n), 'publicar') not in ja: novos.append({'quando_utc': fmt(slot), 'acao': 'publicar', 'json': q(n), 'destinos': 'youtube', 'plataforma': 'youtube'})
    for j, (h, m) in enumerate([(15, 30), (20, 30)]):
        slot = dia + D(hours=h, minutes=m); n = 831 + 2 * d + j
        ag.append({'quando_utc': fmt(slot), 'plataforma': 'pagina', 'tipo': '1 min, 6 perguntas', 'json': q(n), 'estado': 'criado'}); render(q(n), 'pagina', slot)
        if (q(n), 'publicar') not in ja: novos.append({'quando_utc': fmt(slot), 'acao': 'publicar', 'json': q(n), 'destinos': 'facebook_pagina', 'plataforma': 'pagina'})
    for j, (h, m) in enumerate([(11, 0), (16, 0), (20, 0)]):   # TikTok, hora de Brasilia -> UTC +3
        slot = dia + D(hours=h + 3, minutes=m); n = 901 + 3 * d + j
        ig_tt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'tiktok', 'tipo': '6 perguntas', 'json': q(n), 'publicacao': 'manual_windsor', 'estado': 'criado'}); render(q(n), 'tiktok', slot)
    for j, (h, m) in enumerate([(12, 0), (18, 0), (21, 0)]):   # Instagram: Pagina, TikTok, Pagina
        slot = dia + D(hours=h + 3, minutes=m); n = [831 + 2 * d, 901 + 3 * d, 832 + 2 * d][j]
        ig_tt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'instagram', 'tipo': '6 perguntas', 'json': q(n), 'publicacao': 'manual_windsor', 'estado': 'criado'})
json.dump(ag, open('agenda/agenda_28a03_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(sorted(ig_tt, key=lambda x: x['quando_utc']), open('agenda/agenda_ig_tt_28a03_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fila += novos; fila.sort(key=lambda x: x['quando_utc']); json.dump(fila, open('agenda/fila.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(ag), 'FB/YT/perfil;', len(ig_tt), 'IG/TikTok;', sum(1 for x in novos if x['acao'] == 'render'), 'renders;', sum(1 for x in novos if x['acao'] == 'publicar'), 'publicacoes')
