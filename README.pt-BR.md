# Seaboard Composer · 1.3.0

[English](README.md) · [Instalação pelo marketplace](README.md#install) · [Baixar a skill 1.3.0](https://github.com/Pedbip/seaboard-composer/releases/download/v1.3.0/seaboard-composer-v1.3.0.zip)

Biblioteca independente para compor e editar performances polifônicas em Python. Cada dedo tem suas próprias curvas. O mesmo JSON produz áudio estéreo local e MIDI expressivo para um instrumento externo.

**[Abrir o guia interativo offline](Seaboard.html)** · [Maré de vidro em MP3](previews/mare.mp3) · [Partitura JSON](skills/seaboard-composer/assets/mare.json) · [MIDI multipista](previews/mare.mid) · [Teste para calibração](previews/calibracao.mid)

[Comparação dos cinco timbres em MP3](previews/comparacao.mp3) — cada par começa com a síntese e termina com a gravação. Violino em 0:00, violoncelo em 0:10, flauta em 0:20, clarinete em 0:30 e trompete em 0:39.

## Resposta expressiva do Seaboard

[Ouvir A · clássico](previews/gestos-antes.mp3) · [Ouvir B · expressivo](previews/gestos-depois.mp3) · [Comparar no mesmo ponto](Seaboard.html#gestos) · [Partitura](skills/seaboard-composer/assets/gestos.json) · [Vídeos, critérios e medições](skills/seaboard-composer/references/demos.md)

O modo expressivo é o padrão. Experimente Slide no timbre silk para passar de cordas a metais, Lift em glass para realçar a soltura e Press em accordion para controlar o fole. Para reproduzir o comportamento anterior, use `"response":"classic"`. As demonstrações anteriores conservam essa escolha. Os exemplos são sínteses independentes orientadas pelos capítulos dos vídeos e pela documentação técnica da ROLI. Nenhum áudio do YouTube ou do Equator2 foi incorporado.

~~~sh
python compose.py --score skills/seaboard-composer/assets/gestos.json --out output/seis-gestos --mp3
~~~

## Sax tenor, guitarra e baixo

[Ouvir as gravações](previews/trio.mp3) · [Ouvir a síntese medida](previews/trio-sintese.mp3) · [Partitura](skills/seaboard-composer/assets/trio.json) · [Fontes, medições e comparação com o Equator2](skills/seaboard-composer/references/roli.md)

A versão 1.2 acrescenta 153 gravações independentes da VCSL e Karoryfer. A partitura Depois da chuva usa esses três bancos. Os arquivos MIDI numerados podem controlar instrumentos externos. Os presets comerciais permanecem externos.

~~~sh
python compose.py --score skills/seaboard-composer/assets/trio.json --out output/trio --mp3 --stems
python compose.py --compare referencia.wav output/trio.wav --out output/trio
~~~

## Catálogo interativo

[Pesquisar por teclado ou acessório](Seaboard.html#catalog) · [Manual de kits e controles](skills/seaboard-composer/references/gear.md) · [Ouvir Correntes de ar](previews/airwave.mp3) · [JSON](skills/seaboard-composer/assets/airwave.json) · [MIDI](previews/airwave.mid)

Há 22 configurações tocáveis, incluindo oito modelos de base. O catálogo reúne 131 registros entre teclados, kits, recursos, acessórios, conexões, software e pacotes comerciais de som para consulta. A demonstração Correntes de ar usa M ×2 com Airwave, dois arpejadores, Loop Block, bateria de Lightpad e o SoundDial do GRAND Stage.

~~~sh
python compose.py --catalog "Airwave"
python compose.py --catalog "pedal" --model grand-studio
python compose.py --rig "Seaboard M x2 + Airwave" --out output/air --mp3
python compose.py --score skills/seaboard-composer/assets/airwave.json --out output/correntes --mp3 --stems
~~~

## Primeiro uso

Abra Seaboard.html em um navegador. Escolha um modelo, deslize sobre a superfície e experimente gravar. A versão para navegador usa uma síntese simples para tocar ao vivo. Os exemplos de áudio embutidos foram gerados pelo motor Python. Os oito timbres acústicos têm uma comparação com gravações.

Para renderizar uma gravação, instale Python 3.10 ou posterior. No terminal, dentro desta pasta, execute os comandos abaixo. O primeiro cria um ambiente isolado, baixa dependências e realiza os testes. As renderizações seguintes funcionam offline.

~~~sh
python setup.py --test
python compose.py --demo --out output/mare --mp3 --stems
python compose.py --models
python compose.py --tones
python compose.py --score toque-seaboard.json --out output/toque --mp3
python compose.py --audition violin --model "Seaboard M" --out output/sintese --mp3
python compose.py --audition violin --model "Seaboard M" --bank violin --out output/amostras --mp3
~~~

Use um prefixo diferente em cada versão. O programa grava WAV estéreo de 24 bits, MIDI, CSV de gestos e cópia editável do JSON. Use --mp3 para ouvir no celular, --stems para separar pistas secas e efeitos, --midi-only para sequenciar sem renderizar áudio e --rate 48000 para vídeo. Em sessões com várias pistas, cada MIDI numerado usa uma zona independente. Carregue cada um em uma instância MPE separada se o seu programa ignorar as portas do MIDI principal.

## Escolha o instrumento e a voz

| Perfil | Modelo | Teclas | Controles |
|---|---|---:|---|
| block | Seaboard BLOCK, inclusive no Songmaker Kit | 24 | 5D, oitava e Glide Lock |
| block-m | Seaboard BLOCK M ou Seaboard M | 24 | 5D, módulos, programas e oitava |
| rise-25 | Seaboard RISE 25 | 25 | 5D, três faders, XY e pedal |
| rise-49 | Seaboard RISE 49 | 49 | 5D, três faders, XY e pedal |
| rise-2 | Seaboard RISE 2 ou Seaboard 2 | 49 | 5D, três faders, XY e pedal |
| grand-studio | Seaboard GRAND Studio | 37 | 4D, SoundDial e dois pedais |
| grand-stage | Seaboard GRAND Stage | 61 | 4D, SoundDial e três pedais |
| grand-lfe | GRAND Limited First Edition | 88 | 4D, SoundDial e três pedais |

“Tiny Seaboard” e “Mini Seaboard” são atalhos locais para block-m. O nome com RISE 2 explícito seleciona rise-2. Edições e kits com a mesma superfície usam o perfil do teclado. Não encontrei um modelo oficial separado chamado Tiny.

Os 20 timbres incluem oito vozes com perfis medidos. Há 282 amostras CC0 portáteis em FLAC. Experimente tenor, archtop, jbass, cello, violin, flute, reed e brass como valores de tone e de bank. Sem bank, o áudio é síntese. Use sampleMix entre 0 e 1 para combinar os dois.

## Um gesto por dedo

Salve este exemplo como frase.json. A nota superior sobe enquanto a inferior desce.

~~~json
{
  "model":"rise-2", "tone":"cello", "bpm":78,
  "notes":[
    {"at":0,"note":"E4","dur":3,"strike":0.63,"lift":0.36,
     "glide":[[0,0],[0.6,0],[1,3]],"slide":[[0,0.2],[1,0.86]],
     "press":[[0,0.18],[0.5,0.87],[1,0.1]],"vibrato":[19,5.2,0.21]},
    {"at":0.12,"note":"A3","dur":2.8,"glide":[[0,0],[1,-2]],"press":0.4}
  ]
}
~~~

~~~sh
python compose.py --score frase.json --out output/frase --mp3
~~~

## Uso com agentes

Para instalar a skill no Codex, rode `python setup.py --agent codex --user`. Para Claude Code, use `--agent claude --user`. O instalador preserva cópias locais diferentes. Abra outra sessão e invoque `$seaboard-composer`. Também há manifestos locais de plugin.

## Documentação e limites

- [Partitura, painel, conexões e limites por modelo](skills/seaboard-composer/references/score.md)
- [Bancos, licenças, medidas e calibração de presets MPE](skills/seaboard-composer/references/calibration.md)
- [Guia da skill](skills/seaboard-composer/SKILL.md)

O software representa os gestos musicais e mensagens MIDI. A resposta das curvas é uma aproximação. A física do silicone, sensores, frets, firmware, conectores, emparelhamento e telas de configuração dependem do equipamento. BLOCK e RISE controlam um gerador externo. O GRAND tem um motor embarcado próprio. Equator, Equator2, ROLI Studio e seus presets de fábrica não estão incluídos. A equivalência acústica e tátil com o hardware não foi comprovada.
