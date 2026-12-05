# Alterações para o Facebook (passo 5 → 5.1)
- Relógio fixo em 5 s (validador recusa outro valor).
- 3 opções (A, B, C) nos modelos de escolha; verdadeiro/falso e os modelos sem opções mantêm-se.
- Shorts de 1 minuto: exatamente 4 perguntas, 50 a 60 s, só formato 9:16 nos exemplos.
- Abertura 3 s, revelação mínima 2,5 s, fecho 7 s (Comenta, Segue, Partilha, Desafia).
- A voz lê só a pergunta e as opções (sem "Pergunta número X" nem "Tens 5 segundos"); a revelação diz "É a C, Camberra!"; a curiosidade fica só escrita.
- Capa: `node scripts/capa.js data/<video>.json` → output/capas/<id>.png (1080x1920).
- Movimento constante (câmara, luz, Corujinha, relógio, partículas) + teste: `sh scripts/testar_movimento.sh output/<video>.mp4`.
- Só o exemplo do Modelo 1 foi encurtado até caber em 58,5 s. Os outros exemplos ainda passam de 60 s porque têm perguntas/narrações longas: o aviso da linha do tempo diz quais.
- Por fazer: voz (Speko), legendas, música e imagens reais.

## Atualização 05/12/2026 - sem isca de engajamento (só Facebook)
- Fecho do Facebook: já não mostra Comenta/Partilha/Desafia; só o texto do final + cartão "SEGUE o perfil" (src/engine/player.js, cenas.css).
- Gancho 2 já não pede "comenta EU ERREI".
- Novos finais variados: data/finais_facebook.json (8 tipos) e scripts/escolher_final.py. Guia em docs/tipos_de_final.pdf.
- YouTube (fecho: "youtube") não foi alterado.
- Por fazer: tipo 8 (só animação) precisa que voz.py aceite conclusao_fala vazia; vídeos já feitos (quiz_003, 011, 015, 016...) mantêm o fecho antigo.
