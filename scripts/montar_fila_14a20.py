#!/usr/bin/env python3
"""Agenda da semana 14 a 20/12 (perfil, Pagina, YouTube) + Instagram e TikTok (seg 14 a sab 19/12) e acrescenta os renders a agenda/fila.json.
Instagram/TikTok: o render e automatico (GitHub Actions); a publicacao e feita pelo Claude com o Windsor (nao ha agendador).
Uso: python3 scripts/montar_fila_14a20.py"""
import json, datetime as dt
D = dt.timedelta; fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ'); P = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
ag1 = sorted(json.load(open('agenda/agenda_07a13_dezembro.json', encoding='utf-8')), key=lambda x: x['quando_utc'])
ids = {('perfil', 'c'): iter(range(301, 316)), ('pagina', 'c'): iter(range(321, 333)), ('youtube', 'c'): iter(range(341, 353)),
       ('youtube', 'l'): iter(range(361, 367)), ('pagina', 'l'): iter(range(381, 387))}
fila = json.load(open('agenda/fila.json', encoding='utf-8')); ag2 = []; novos = []
ini_perfil = P('2026-12-12T09:00:00Z'); kp = 0
for it in ag1:
    pl = it['plataforma']; longo = 'longo' in it['tipo'].lower()
    n = next(ids[(pl, 'l' if longo else 'c')]); pasta = 'lote_14a20'
    caminho = 'data/%s/quiz_%03d.json' % (pasta, n); slot = P(it['quando_utc']) + D(days=7)
    reg = {'quando_utc': fmt(slot), 'plataforma': pl, 'tipo': ('Vídeo longo' if longo else ('1 min, 6 perguntas' if pl != 'perfil' else '1 min, 4 perguntas')), 'json': caminho, 'estado': 'criado'}
    ag2.append(reg)
    fmt_r = '16x9' if (pl == 'youtube' and longo) else '9x16'
    if pl == 'perfil':
        novos.append({'quando_utc': fmt(ini_perfil + D(minutes=30 * kp)), 'acao': 'render', 'json': caminho, 'formato': fmt_r, 'plataforma': pl, 'slot_utc': fmt(slot)}); kp += 1
    else:
        novos.append({'quando_utc': fmt(slot - D(hours=6 if longo else 3)), 'acao': 'render', 'json': caminho, 'formato': fmt_r, 'plataforma': pl, 'slot_utc': fmt(slot)})
        novos.append({'quando_utc': fmt(slot), 'acao': 'publicar', 'json': caminho, 'destinos': 'facebook_pagina' if pl == 'pagina' else 'youtube', 'plataforma': pl})
json.dump(ag2, open('agenda/agenda_14a20_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# ---- Instagram e TikTok (seg 14 a sab 19/12). Horas de Brasilia -> UTC (+3)
seg = dt.datetime(2026, 12, 14, tzinfo=dt.timezone.utc); igtt = []; kr = 0; ini_r = P('2026-12-13T08:00:00Z')
for d in range(6):
    dia = seg + D(days=d)
    tt = [(11, 0), (16, 0), (20, 0)]; ig = [(12, 0, '6'), (18, 0, '10'), (21, 0, '6')]
    for j, (h, m) in enumerate(tt):
        n = 401 + 3 * d + j; caminho = 'data/lote_ig_tt_14a19/quiz_%03d.json' % n; slot = dia + D(hours=h + 3, minutes=m)
        igtt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'tiktok', 'tipo': '10 perguntas', 'json': caminho, 'publicacao': 'manual_windsor', 'estado': 'criado'})
        novos.append({'quando_utc': fmt(ini_r + D(minutes=40 * kr)), 'acao': 'render', 'json': caminho, 'formato': '9x16', 'plataforma': 'tiktok', 'slot_utc': fmt(slot)}); kr += 1
    for j, (h, m, q) in enumerate(ig):
        slot = dia + D(hours=h + 3, minutes=m)
        if q == '10': caminho = 'data/lote_ig_tt_14a19/quiz_%03d.json' % (401 + 3 * d)     # o 1.o TikTok do dia
        else: caminho = 'data/lote_14a20/quiz_%03d.json' % (321 + 2 * d + (0 if j == 0 else 1))   # video da Pagina (6 perguntas)
        igtt.append({'quando_utc': fmt(slot), 'hora_brasilia': '%02d:%02d' % (h, m), 'plataforma': 'instagram', 'tipo': q + ' perguntas', 'json': caminho, 'publicacao': 'manual_windsor', 'estado': 'criado'})
igtt.sort(key=lambda x: x['quando_utc'])
json.dump(igtt, open('agenda/agenda_ig_tt_14a19_dezembro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
novos.sort(key=lambda x: x['quando_utc']); fila += novos; fila.sort(key=lambda x: x['quando_utc'])
json.dump(fila, open('agenda/fila.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(ag2), 'itens FB/YT/perfil;', len(igtt), 'itens IG/TikTok;', len(novos), 'novas entradas na fila;', sum(1 for x in novos if x['acao'] == 'render'), 'renders')
