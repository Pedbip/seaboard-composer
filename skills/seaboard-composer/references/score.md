# Partitura e painel

[Catálogo, kits, Airwave, acessórios e extensões de performance](gear.md)

## Resposta por timbre

Use `"response":"expressive"` na partitura ou em cada pista. Esse é o padrão. A opção `"response":"classic"` preserva o motor anterior para os 19 timbres originais. A escolha afeta o áudio, sem modificar as mensagens MIDI. O motor Python aplica as curvas aos timbres nativos. Perfis personalizados, bateria e reprodução integral de bancos conservam os controles anteriores. O teclado ao vivo no navegador usa uma síntese simplificada. Os botões de comparação tocam os renders do Python.

Veja o [mapa de gestos e fontes](demos.md) e a [partitura de teste](../assets/gestos.json). Para testar o acordeão com um único dedo, use o exemplo abaixo.

~~~json
{"model":"rise-2","tone":"accordion","bpm":72,"notes":[
  {"at":0,"note":"E4","dur":4,"press":[[0,0.12],[0.36,0.9],[0.6,0.35],[0.8,0.72],[1,0.12]]}
]}
~~~

## Superfície

Use `--models` para obter o número de teclas, primeira nota sugerida e dimensão de cada perfil. block e block-m têm 24 teclas. rise-25 tem 25, rise-49 e rise-2 têm 49. grand-studio, grand-stage e grand-lfe têm 37, 61 e 88. As origens são escolhas de edição. Defina `left` para outro registro. C4 é MIDI 60. Aumente `units` de 1 a 4 nos BLOCK para compor sobre uma superfície agregada. O limite de quatro unidades é documentado para M e aplicado como convenção ao BLOCK antigo. As emendas físicas não são simuladas.

`octave` aceita inteiro de −4 a 4 ou posições em degraus, como [[0,0],[8,1]]. `transpose` acrescenta semitons. Escreva as notas físicas dentro do alcance antes desses deslocamentos. A soma deve caber em MIDI 0 a 127. A janela de oitavas do editor é compartilhada entre os modelos. O M real oferece seis posições de oitava para uma unidade.

## Relógio e eventos

A raiz aceita uma única pista ou `tracks` com objetos que herdam as opções da raiz. Uma propriedade de pista substitui por inteiro a homônima da raiz. A unidade é uma semínima. `bpm` começa em 84. `tempoMap` substitui bpm e usa pares [tempo, BPM] em ordem crescente a partir do tempo zero. A faixa aceita é 10 a 400 BPM.

Dentro de `notes`, use [início, nota, duração, strike opcional] ou um objeto. Uma lista de notas no lugar da nota forma um acorde. Em um objeto, `at`, `dur` e `note` são obrigatórios. Curvas de gesto usam pares [fração da duração, valor], em ordem crescente de 0 a 1. O primeiro e o último valor permanecem fora dos pontos escritos. Os controles globais, em contraste, usam tempos absolutos em semínimas.

| Gesto | Campo | Efeito no áudio local | MIDI |
|---|---|---|---|
| Strike | strike, 0–1 | ataque, camada e nível inicial | velocidade de Note On |
| Press | press, 0–1 ou curva | intensidade e brilho | Channel Pressure ou Poly Pressure |
| Glide | glide, semitons ou curva | deslocamento horizontal relativo à nota | pitch bend de 14 bits |
| Slide | slide, 0–1 ou curva | brilho e distribuição de harmônicos | CC74 ou slideCC configurado |
| Lift | lift, 0–1 | encurta a cauda ao aumentar | velocidade de Note Off |

`vibrato` usa [profundidade em cents, Hz, fração inicial]. Exemplo [22,5.4,0.32]. Para glissando, use `"ribbon":["upper","G4"]` ou lower no lugar de glide. Com Glide ativo a nota dobra continuamente. Se Glide estiver zerado no início, upper rearticula a escala cromática e lower apenas as naturais. A resposta entre esses extremos é aproximada por atração aos semitons.

`sensitivity` controla strike, glide, slide, press e lift de 0 a 1 ou por curvas globais. GRAND permite ajustar apenas glide. Níveis menores comprimem a dinâmica de ataque e saída e encurtam o movimento necessário para Press e Slide. Em `slideMode` absolute, o valor inicial é a posição do dedo. Em relative ele parte do centro. No modo multi o padrão é relative. Com `semitoneLegato` ativo, dois vizinhos se fundem pela pressão de cada dedo. O padrão é ativo em Glide máximo. Use false para tocar segundas menores em 5D. No GRAND a fusão é obrigatória. `glideLock` no BLOCK liga notas sobrepostas em uma voz com portamento de até 85 ms.

## Painéis e modos

- RISE aceita `controls` com x, y, fader1, fader2, fader3 e pedal. Os padrões são CC113, 114, 107, 109, 111 e 64. Em `faderMode` midi os faders enviam CC e afetam brilho, desafinação de conjunto e ganho. Em expression alteram Glide, Slide e Press. XY altera panorama e brilho. Cada pista escolhe um modo de fader. Para mudar de modo, separe trechos em pistas.
- GRAND Studio aceita pedal e pedal2. Stage e Limited First Edition aceitam também pedal3. Atribuições iniciais do editor são CC64 sustain, CC66 sostenuto e CC67 una corda. Sostenuto captura as notas pressionadas quando o pedal baixa. Termine 64 e 66 abaixo de 0,5. `inverted` lista controles com polaridade invertida. `ccMap` remapeia os nomes de controles. Outros CC de pedal seguem para o destino MIDI. Uma entrada de pedal contínua pode ser atribuída a CC11.
- `programs` usa [tempo, banco 0–16383, programa 0–127]. Representa a seleção de presets, inclusive SoundDial do GRAND e botão lateral do M. A sequência sai em Bank Select e Program Change. Para trocar a voz local, use `"sounds":[[0,"silk"],[8,"glass"]]`. A troca vale para novos ataques. Um banco de gravações explícito continua ativo.
- Qualquer pista aceita CC externo em `controls`, por exemplo cc64 em um BLOCK sem entrada física ou cc11 para expressão. CC7 e CC11 afetam o nível. Use curvas como `"controls":{"pedal":[[0,0],[1,1],[4,0]],"x":[[0,0.2],[4,0.8]]}`.

## Roteamento

| mode | Aplicação |
|---|---|
| mpe | Um dedo por canal. global 1 ou 16, members de 1 a 15, canais contíguos. RPN 6 configura a zona e RPN 0 configura o bend. |
| multi | Sem zona MPE. channels define [primeiro, último] em 1–16. Controles comuns são replicados. |
| single | Um canal global para todas as notas e prioridade compartilhada. |
| piano | Velocidade e soltura sem modulação contínua, em um canal. |

`bend` usa 2 ou múltiplos de 12 até 96, padrão ±48 semitons. Configure o receptor para a mesma faixa. `pressure` pode ser channel ou poly fora do MPE. `glideTracking`, `slideTracking` e `pressTracking` aceitam last, high, low e off. Em conflito de canal, o padrão é interromper com erro. Com `overflow` share, notas dividem canais e a prioridade se aplica. A resolução das curvas é cerca de 100 Hz e a do MIDI é 960 pulsos por semínima.

~~~sh
python compose.py --ports
python compose.py --record "Nome da entrada" --seconds 30 --out output/take
python compose.py --import-mpe output/take.mid --model rise-49 --tone silk --out output/voz --mp3
python compose.py --play output/voz.mid --device "Nome da saída"
~~~

Conecte e configure o instrumento no sistema operacional. A captura guarda mensagens MIDI em arquivo. O importador reconstrói uma zona com uma nota ativa por canal, pitch bend, CC74, pressão de canal, velocidades, tempo, bancos, programas e controles padrão. Ele não restaura o painel, os efeitos, todos os CC arbitrários, posições físicas de oitava ou SysEx. Use um arquivo por porta. Guarde o original. Os canais poderão ser redistribuídos. Um instrumento externo define o significado acústico de cada gesto.

## Som

`tone` aceita os nomes de --tones. `adsr` usa [ataque em segundos, decaimento em segundos, sustentação 0–1, saída em segundos]. `pan` vai de −1 a 1, `gain` é linear. `a4` e `cents` ajustam só o áudio. Na raiz, `room` controla o retorno da sala, `tail` define o espaço final em segundos e `delay` ativa ecos alternados em segundos. `normalize` ajusta o pico com margem para os stems. Para comparar dinâmica entre arquivos, desligue a normalização e reduza `level` até evitar saturação.

## Fontes e fidelidade

A [ROLI documenta os nomes atuais](https://roli.com/eu/faq), os [recursos do M](https://roli.com/eu/experience/seaboard-m), o [painel do Seaboard 2](https://roli.com/us/manuals/seaboard-2), as [variantes GRAND](https://support.roli.com/en/support/solutions/articles/36000027928-measurements-of-the-seaboard-grand) e o [Dashboard](https://roli.com/us/manuals/dashboard). Consulte [semitons adjacentes](https://support.roli.com/en/support/solutions/articles/36000027671-playing-adjacent-semitones-minor-seconds-), [fitas](https://support.roli.com/en/support/solutions/articles/36000098219-types-of-glissando-possible-with-seaboards), [Glide Lock](https://support.roli.com/en/support/solutions/articles/36000061193-blocks-only-play-one-note-at-a-time), [mapeamento XY e faders](https://support.roli.com/en/support/solutions/articles/36000019137-expert-sleepers-using-the-seaboard-rise-grand-with-the-expert-sleepers-fh-1) e [mensagens de toque](https://support.roli.com/en/support/solutions/articles/36000028437-logic-using-the-seaboard-rise-grand-with-logic-s-built-in-instruments).

As curvas, transições, modulações de síntese, prioridades e reverberação são implementações próprias. A biblioteca não instala drivers, replica a mecânica de superfície, lê sensores diretamente nem configura firmware ou acessórios físicos. Não houve teste de bancada com hardware ROLI.
