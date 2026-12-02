# Quiz Factory — Passos 1 a 4 (estrutura, validador, componentes, motor)

## O que já está feito
- Estrutura de pastas completa.
- `src/engine/validator.js`: valida os 15 modelos. Se houver 1 erro, o motor PARA.
- `data/*_exemplo.json`: 1 exemplo válido por modelo (15 ficheiros) + `video_mestre_exemplo.json` (modelo vazio).
- `tests/testar_validador.js`: 31 casos de erro que o validador tem de apanhar.

## Passo 3: componentes partilhados (src/components/)
- `base.css`: cores, formatos 16:9 e 9:16, zonas seguras (250 px em cima e em baixo no vertical), fundo vivo, partículas, temas.
- `header.css`: canal + tema + "Pergunta X/Y" + Corujinha pequena no canto superior direito.
- `timer.css`: relógio redondo + barra. Conta de N a 0 só com CSS (testado com 3, 8 e 10 segundos); nos últimos 3 s fica vermelho.
- `options.css`: cartão da pergunta e opções A B C D, Verdadeiro/Falso e 2 opções.
- `reveal.css`: pop, verde a brilhar, shake leve no erro, faixa da resposta, "Boa!" e confete.
- `progress.css`: Nível 1/5 a 5/5 (5 cores) ou bolinhas.
- `_galeria.html`: vê todos os componentes. Abre com `?f=16x9` ou `?f=9x16`, `&rev=1` para a revelação e `&t=2000` para ver o instante (em ms).
- `previews/`: 4 capturas da galeria.
- `assets/marca/corujinha_sprite.html`: a Corujinha com 3 expressões (normal, pensando, feliz).

## Passo 4: o motor (src/engine/)
- `timeline.js`: transforma o JSON numa timeline (abertura 3 s, leitura, contagem, revelação, final 8 s). Usa tempos estimados pela voz; se existir `data/<video_id>.marcas.json` usa os tempos reais do áudio. Avisa se o vídeo ficar curto ou longo demais.
- `player.js`: corre no navegador e põe o ecrã exatamente como deve estar em cada instante (`renderAt(ms)`), por isso o vídeo sai certo mesmo em computadores lentos.
- `renderer.js`: valida (se falhar, PARA), desenha os fotogramas e cria o MP4 com ffmpeg. Aceita `--formato`, `--de`, `--ate` (pré-visualizar um troço) e `--audio`.
- `src/templates/multipla/`: o Modelo 1 (único template feito até agora).
- `src/components/cenas.css`: abertura com gancho e final com SUBSCREVER clicado.
- `scripts/criar_video.py`: cria os vídeos de um JSON nos formatos que ele indica.

Requisitos: Node 18+, ffmpeg e `npm i playwright && npx playwright install chromium`.
Velocidade medida (1 CPU): cerca de 4 s de trabalho por cada segundo de vídeo.

## Como usar
    node src/engine/validator.js data/multipla_exemplo.json   # 1 vídeo
    python3 scripts/validar_tudo.py                           # todos
    node tests/testar_validador.js                            # testes
    python3 scripts/criar_video.py data/multipla_exemplo.json --formato 9x16 --ate 20   # pré-visualização de 20 s
    python3 scripts/criar_video.py data/multipla_exemplo.json                           # vídeo completo

## Campos novos (além do JSON do Lucas)
- `categoria`: "short" ou "longo" e `duracao_alvo_s` (short 50-60 s; longo 300-600 s, ideal 480).
- `gancho`: 1 a 4 (os 4 ganchos do canal).
- `musica`: uma das 5 músicas da biblioteca.

## Ainda por fazer
Os outros 14 templates (passo 5), voz (Speko) e áudio -18 dB, legendas, capa e lote semanal (passo 6).

---
## Passo 5 · Os 14 templates restantes (modelos 2 a 15)

| Nº | Pasta em src/templates | Mecânica |
|---|---|---|
| 1 | multipla | A/B/C/D (passo 4) |
| 2 | verdadeiro-falso | 2 botões grandes ✓ / ✗ |
| 3 | niveis | selo "NÍVEL n · nome" colorido + barra de 5 níveis |
| 4 | tematico | cor e imagem do tema em todo o vídeo |
| 5 | sombra | silhueta preta → revelação a cores |
| 6 | zoom | imagem abre de 3x para 1x durante a contagem (com ou sem opções) |
| 7 | bandeiras | bandeira com zoom suave de 3 % |
| 8 | emojis | emojis aparecem um a um |
| 9 | logotipo-personagem | imagem desfocada 18 → 8 → 0 px |
| 10 | ache-o-erro | círculo vermelho no erro (variante B = duas imagens) |
| 11 | complete-a-palavra | letras escondidas viram a verde na revelação |
| 12 | personalidade | 3 opções sem certa; revelação mostra o perfil de cada letra |
| 13 | quem-sou-eu | 3 pistas que entram à medida que a voz as lê |
| 14 | relampago | 2 opções, só barra, 3 s |
| 15 | verdade-ou-mentira | como o 2, com imagem de apoio |

**Como funciona:** `src/engine/comum.js` tem tudo o que é igual (ecrã, relógio, destaque das opções, revelação, Corujinha). Cada template é só um bloco curto em `scripts/gerar_templates.py`. Para mudar um template, edita lá e corre `python3 scripts/gerar_templates.py`.

**Imagens:** as de `assets/` são **placeholders de teste** (escritas "TESTE"). Substitui-as por imagens reais com o mesmo nome (`python3 scripts/gerar_placeholders.py` nunca apaga imagens que já existam). Se faltar uma imagem, o vídeo mostra uma caixa amarela "FALTA IMAGEM" com o caminho.

**Previsões rápidas (sem gerar vídeo):** `node scripts/previa.js [nº do modelo]` → `previews/`.

---
## Biblioteca de música (5 faixas originais, sem direitos de autor)
Geradas por `python3 scripts/gerar_musicas.py` e guardadas em `assets/musica/<nome>.mp3` (estéreo, 192 kbps, cerca de 86 a 96 s, fazem loop sem corte).
| Nome (campo `musica`) | Tom e ritmo | Ambiente |
|---|---|---|
| curiosidade-leve | Dó maior, 100 bpm | marimba suave e sinos, calmo e simpático |
| tensao | Lá menor, 110 bpm | pulso grave e tiquetaque de relógio |
| rapida-120bpm | Sol maior, 120 bpm | batida alegre e apito, enérgica mas leve |
| misterio | Ré dórico, 80 bpm | pad largo e sinos esparsos |
| leve-divertida | Fá maior, 112 bpm | swing, estaladas e apito, divertida |
Saem com volume normal (cerca de -12 LUFS); o motor mistura-as a -18 dB (`musica_db`).
Para vídeos mais longos que a faixa, o motor deve repetir a música em loop.

---
## Nível da música (corrigido 21/11/2026)
A música é normalizada para -16 LUFS (o mesmo nível da voz) e depois baixada `musica_db - 2` dB. Com `musica_db: -18` fica a cerca de -36 LUFS, ou seja, 20 dB abaixo da voz (antes ficava só 14 dB abaixo e soava alta).

---
## v3 · Visual 3D (29/11/2026)
- Corujinha 3D (assets/marca/corujinha3d.png, fundo recortado). Estados: n normal, p pensando (contagem), f feliz (revelação). Fala: `--fala` (0..1) mexe a Corujinha ao ritmo da voz.
- Para fala real: `python3 scripts/gerar_fala.py voz_alinhada.wav quiz_NNN` cria `data/quiz_NNN.fala.json` (o renderer usa-o sozinho). Sem ficheiro, usa boca falsa durante abertura, leitura e fecho.
- Fundo roxo com bokeh, cartões com volume, cor de acento por modelo (ACENTOS em player.js).
- Falta: relógio realista com números maiores; testar os outros 14 modelos.
- v3.1: no vertical (9x16) o relógio é um cronómetro realista no topo (coroa, ponteiro vermelho que gira, número grande) e o Corujinha fica grande em baixo à direita. O horizontal (16x9) ainda não foi adaptado.
