#!/usr/bin/env python3
"""Ganchos variados: o gancho 3 ("pegadinha na 1a pergunta") rodava sempre com 'Será que você cai nela?'.
Agora há várias frases e 'Será que você cai nela?' só sai em 1 de cada 7 vezes (regra do Lucas, 16/12/2026:
essa frase não pode aparecer em todos os vídeos).
gancho_v(tupla, g, k) -> (fala, texto_capa, texto_ecra) ; k = número do vídeo na rotação."""
V3 = [
    ("A primeira pergunta de {T} engana muita gente. Será que você cai nela?", "PEGADINHA NA 1ª",
     "A primeira pergunta de <b>{T}</b> engana muita gente. Será que você cai nela?"),
    ("A primeira pergunta de {T} parece fácil, mas não é. Qual será a resposta?", "PARECE FÁCIL, MAS NÃO É",
     "A primeira pergunta de <b>{T}</b> parece fácil, mas não é. Qual será a resposta?"),
    ("Cuidado com a primeira pergunta de {T}. Ela engana até quem sabe muito!", "CUIDADO COM A 1ª",
     "Cuidado com a primeira pergunta de <b>{T}</b>. Ela engana até quem sabe muito!"),
    ("Quem passa da primeira pergunta de {T} sem errar? Vamos ver!", "PASSA DA 1ª?",
     "Quem passa da primeira pergunta de <b>{T}</b> sem errar? Vamos ver!"),
    ("Tem uma pegadinha escondida logo na primeira pergunta de {T}. Consegue achar?", "PEGADINHA ESCONDIDA",
     "Tem uma <b>pegadinha</b> escondida logo na primeira pergunta de <b>{T}</b>. Consegue achar?"),
    ("Atenção na primeira pergunta de {T}. Muita gente erra logo aí!", "ATENÇÃO NA 1ª",
     "Atenção na primeira pergunta de <b>{T}</b>. Muita gente erra logo aí!"),
    ("Será que você acerta a primeira pergunta de {T} sem pensar duas vezes?", "SEM PENSAR DUAS VEZES",
     "Será que você acerta a primeira pergunta de <b>{T}</b> sem pensar duas vezes?"),
]
def gancho_v(tupla, g, k):
    if g != 3: return tupla
    return V3[(k // 5) % len(V3)]   # k%5 escolhe o tipo de gancho; k//5 roda as frases dentro do tipo 3
