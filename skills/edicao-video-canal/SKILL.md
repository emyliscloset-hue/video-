---
name: edicao-video-canal
description: Edita um vídeo de câmera falando (canal de devocional/reflexão) no mesmo estilo do vídeo do Salmo 23 de dezembro de 2026. Abertura com título, telas de versículo com a câmera num card, frases de ênfase em itálico, telas de cards (sem recorte da pessoa), música calma criada do zero, efeitos sonoros e mixagem a -14 LUFS. Use quando a pessoa pedir "edita esse vídeo igual ao último", "no mesmo estilo" ou mandar um vídeo novo para editar.
---

# Edição de vídeo do canal: o estilo do vídeo do Salmo 23

Fale com a pessoa em português do Brasil, simples e sem jargão. Diga o que conferiu e o que não conferiu.
Você não escuta áudio: peça para a pessoa ouvir a música e os efeitos.

## O estilo (aprovado pela pessoa)

Referência: 3 prints que ela mandou (fala com palavra grande em itálico; câmera com cards; texto com câmera ao lado).
Paleta: creme `#F4EEE3`, tinta `#1E2621`, verde-sálvia `#5F7F57` (único destaque), fundo escuro `#241c16` / `#4a3a2c`.
Fontes (Google Fonts): **Instrument Serif** itálico para as palavras grandes e **Inter** para o texto pequeno.

1. **Abertura**: véu creme à esquerda, câmera desliza para a direita, "HOJE NO CANAL" + título grande em itálico (letra por letra) + subtítulo.
2. **Ênfase** (1ª referência): frase pequena em Inter + palavra/frase grande em Instrument Serif itálico, embaixo, sobre a câmera, com sombra suave. Entra palavra por palavra (sobe + desfoque some). ~15 a 17 por vídeo, nas frases fortes.
3. **Versículo** (3ª referência): fundo creme, câmera vira card arredondado à esquerda (borda branca, sombra), texto à direita. O versículo que está sendo lido fica escuro e ganha um sublinhado verde que acompanha a leitura; os outros ficam claros. Texto da **NVI** (a versão que ela lê). Se ela misturar versículos ao ler, mostrar o texto certo.
4. **Tela de cards** (no lugar da 2ª referência): **NÃO recortar a pessoa (sem chroma key)** — ela pediu isso. A tela vira fundo escuro com título no alto e 5 cards creme centralizados que aparecem um a um quando ela fala cada item; depois volta para a câmera normal. A tela entra logo antes do primeiro item (não deixar a tela vazia por segundos).
5. **Momentos pessoais / testemunho**: zoom lento e luz quente nas bordas, poucas palavras.
6. **Oração**: quase nada na tela, luz suave, "um momento de oração" pequeno e "*Amém*" grande no fim.
7. **Final**: "Que tema você quer ouvir?" + botões Deixe o like / Inscreva-se (verde) / Comente.
8. **Som**: voz limpa (passa-alta 80 Hz, redução de ruído leve, compressor), música calma de piano e pads criada do zero (sem direitos autorais) ~20 dB abaixo da voz, efeitos suaves (whoosh nas ênfases, pop nos cards, sininho nos versículos), tudo normalizado a -14 LUFS, pico -1,5 dB.
9. Sem legenda corrida (só as ênfases), a não ser que ela peça.

## Passo a passo

1. **Receber o vídeo.** O chat não aceita ~30 MB. Peça para ela subir numa **Release** do repositório `emyliscloset-hue/video-`
   pelo Safari (modo "site para computador"): `github.com/emyliscloset-hue/video-/releases/new`, criar tag, anexar na caixa
   **tracejada** ("Attach binaries…", não na caixa de texto, que só aceita 10 MB), Publish. Baixe com
   `curl -fL -o ../bruto/V1.MP4 https://github.com/emyliscloset-hue/video-/releases/download/<TAG>/<ARQUIVO>`.
   Lembre que o repositório é público: ela deve apagar a release depois.
2. **Ferramentas**: ffmpeg e Node 22 já existem. Instale o whisper.cpp (clone `ggml-org/whisper.cpp`, `cmake`, modelo `small`
   via `models/download-ggml-model.sh small`). GSAP: `npm i gsap@3` e copie `gsap.min.js` para o projeto (o CDN jsdelivr é bloqueado).
   HyperFrames: `npx --yes hyperframes@0.8.181`.
3. **Converter e transcrever**: `ffmpeg -i ../bruto/V1.MP4 -vf fps=30 -c:v libx264 -crf 18 -c:a aac cam30.mp4`;
   áudio 16 kHz mono; `whisper-cli -m ggml-small.bin -l pt -ml 1 -sow -ojf -of transcricao`. Gere `palavras.json` (lista [início, fim, texto])
   e use `scripts/acha.py "frase"` para achar o tempo exato de cada frase.
4. **Plano + cards parados para aprovar**: monte 4 quadros (abertura, ênfase, versículo, tela de cards) com quadros reais do vídeo e
   mostre uma tabela com o que entra e quando. Espere o "sim" antes de animar.
5. **Projeto**: pasta de trabalho `trabalho/` com `scripts/` (desta skill), `timeline.json` (veja `scripts/timeline-exemplo.json`),
   `projeto/` (desta skill + `gsap.min.js` + `media/cam.mp4` = cam30). Em `scripts/template.html` troque o conteúdo do vídeo:
   título da abertura (`'Salmo 23'`), `#osub`, `VERSES`, o texto de `#p2`, os títulos `.stitle` e as listas de `buildCards`.
   Todos os tempos ficam no `timeline.json` (emph = [início, fim, frase pequena, frase grande, tamanho px]).
   `cd projeto && python3 build.py && npx --yes hyperframes@0.8.181 lint .` e `snapshot . --at t1,t2,...` para conferir.
6. **Música e efeitos**: `python3 scripts/musica.py` (ajuste `DUR` para a duração do vídeo + 2 s) e `python3 scripts/sfx.py` → pasta `audio/`.
   `python3 scripts/mixa.py` gera `out/som.m4a` a partir do `timeline.json` (confira com `ebur128`: ~-14 LUFS).
7. **Render**: rode com a opção de **segundo plano do próprio Bash** (não `nohup … &`, que cancela o render):
   `npx --yes hyperframes@0.8.181 render . -o ../out/video.mp4 -q looks -w 3` (~17 min para 6 min de vídeo).
   Depois `ffmpeg -i out/video.mp4 -i out/som.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart out/final.mp4`.
8. **Conferir**: quadros em vários tempos (folha de contato) e sincronia (comparar quadro do final com o cam30 no mesmo tempo).
9. **Entregar**: o envio pelo chat aceita no máximo **400 MiB**. Faça a versão de alta qualidade em 2 passadas a
   **8200k** (`-preset slow -b:v 8200k -maxrate 13M -bufsize 16M`), que dá ~381 MiB para 6 min, e uma leve (`-crf 27 -maxrate 3M`).
   Esta máquina não consegue subir vídeo para a release do GitHub (a API recusa arquivo binário).
10. Ofereça os cortes para Reels (verticais, princípios: familiaridade, novidade/quebra de padrão, identificação).
