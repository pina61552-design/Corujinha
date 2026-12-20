#!/usr/bin/env python3
"""Agenda dos 12 videos longos da semana 21 a 27/12 (seg a sab): YouTube 18:00 UTC (quiz_671 a 676) e Pagina 22:30 UTC (quiz_681 a 686).
Renders escalonados a partir de 20/12 17:00 UTC; a publicacao entra na fila do agendador (Zapier -> YouTube / Pagina)."""
import json, datetime as dt
D = dt.timedelta; fmt = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ'); P = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
AG = 'agenda/agenda_21a27_dezembro.json'; ag = json.load(open(AG, encoding='utf-8')); fila = json.load(open('agenda/fila.json', encoding='utf-8'))
seg = dt.datetime(2026, 12, 21, tzinfo=dt.timezone.utc); ini = P('2026-12-20T17:00:00Z'); k = 0; novos = []
for d in range(6):
    for pl, base, h, m, fr in (('youtube', 671, 18, 0, '16x9'), ('pagina', 681, 22, 30, '9x16')):
        caminho = 'data/lote_21a27/quiz_%03d.json' % (base + d); slot = seg + D(days=d, hours=h, minutes=m)
        ag.append({'quando_utc': fmt(slot), 'plataforma': pl, 'tipo': 'Vídeo longo', 'json': caminho, 'estado': 'criado'})
        novos.append({'quando_utc': fmt(ini + D(minutes=30 * k)), 'acao': 'render', 'json': caminho, 'formato': fr, 'plataforma': pl, 'slot_utc': fmt(slot)}); k += 1
        novos.append({'quando_utc': fmt(slot), 'acao': 'publicar', 'json': caminho, 'destinos': 'facebook_pagina' if pl == 'pagina' else 'youtube', 'plataforma': pl})
ag.sort(key=lambda x: x['quando_utc']); fila += novos; fila.sort(key=lambda x: x['quando_utc'])
json.dump(ag, open(AG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(fila, open('agenda/fila.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(novos), 'entradas novas na fila (12 renders + 12 publicacoes)')
