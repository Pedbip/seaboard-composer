# Catálogo e acessórios

O catálogo inclui oito superfícies, cinco variações comerciais, sete kits e duas montagens. São 22 configurações selecionáveis. As cores, edições de software, revisões comerciais e unidades recondicionadas compartilham os parâmetros do modelo de origem.

A busca em [catalog.json](../assets/catalog.json) é offline. Cada registro possui nome, identificador, grupo, modelos associados, uso e fonte. “Perfil” seleciona uma configuração tocável. “Gestos” indica controles que podem ser escritos no Composer. “Físico” identifica partes ou acessórios do equipamento. “Externo” identifica programas, licenças e outros dispositivos. A associação a um teclado pode envolver um intermediário, como Airwave, cabo ou DAW. Confira a descrição do item.

~~~sh
python compose.py --catalog
python compose.py --catalog "pedal" --model grand-studio
python compose.py --catalog "Airwave"
python compose.py --catalog "Sound Pack"
python compose.py --rig "Seaboard M x2 + Airwave" --out output/duplo --mp3
python compose.py --rig "Songmaker Kit Studio Edition" --out output/kit --mp3
python compose.py --score skills/seaboard-composer/assets/airwave.json --out output/correntes --mp3 --stems
~~~

No JSON, selecione o identificador ou o nome da configuração em `model`. Para validar a compatibilidade dos acessórios, declare `"gear":["touch-block","loop-block","snapcase-38"]` em uma pista BLOCK. Essa lista registra a configuração. Os controles abaixo definem o que ela faz. O uso independente de recursos de produção como acordes e arpejos não requer um acessório físico.

## Configurações adicionais

| Identificador | Seleção |
|---|---|
| block-studio | Seaboard BLOCK Studio Edition |
| rise-2-blue, rise-2-black | Platinum Blue e Ebony Black |
| seaboard-m-refurbished, seaboard-2-refurbished | Recondicionados |
| seaboard-m-x2-bundle | Dois M, 48 teclas |
| seaboard-m-airwave-bundle | M e Airwave |
| seaboard-m-x2-airwave-bundle | Dois M e Airwave |
| seaboard-2-airwave-bundle | Seaboard 2 e Airwave |
| seaboard-m-x3, seaboard-m-x4 | Três ou quatro M, 72 ou 96 teclas |
| songmaker, songmaker-studio, songmaker-garageband | Songmaker Kit original, Studio Edition e GarageBand Edition |

[Catálogo de kits](https://roli.com/us/product/collection/create/bundles) · [Acessórios](https://roli.com/us/product/collection/create/accessories) · [Studio Editions](https://roli.com/blog/watch-blocks-and-roli-studio-in-action) · [Nova nomenclatura](https://roli.com/eu/faq)

## Airwave

Use `air` com valores de 0 a 1 ou pares [tempo, valor] em semínimas. O guia permite registrar os seis controles manualmente. Os controles do navegador são uma forma de escrever os movimentos. Para ouvir as seis modulações completas, renderize o JSON no Composer. Mantenha a seção Airwave aberta ao iniciar a gravação. Para gravar dados de câmera, use o aplicativo e o driver da ROLI com hardware compatível.

| Dimensão | Campos | MIDI | Interpretação local |
|---|---|---|---|
| Air Grasp | grasp ou graspL e graspR | CC21 | reduz o volume, fecha completamente em 1 |
| Air Slide | slideL e slideR | CC22 e 23 | abre o brilho |
| Air Glide | glideL e glideR | CC24 e 25 | desloca o panorama |
| Air Raise | raiseL e raiseR | CC26 e 27 | amplia o volume |
| Air Tilt | tiltL e tiltR | CC28 e 29 | aumenta o vibrato |
| Air Flex | flexL e flexR | CC30 e 31 | aumenta o tremolo |

L e R são as mãos esquerda e direita. Grasp soma as duas curvas e limita o resultado a 1. Para Raise, Tilt, Flex e Slide o sintetizador considera o valor maior. Para Glide usa a diferença. A gravação MIDI preserva os canais de controle separados para o receptor. Evite remapear os CC21 a 31 quando estiver usando Airwave. Use `airPedal` para sustain pelo Airwave. No [manual do Airwave](https://roli.com/us/manuals/airwave), o M aceita conexão frontal com adaptador magnético. O RISE, o Seaboard 2 e o BLOCK original se conectam ao computador.

## BLOCKS, Studio e Live

Consulte a [descrição dos módulos](https://roli.com/us/manuals/piano-m) e o [ROLI Studio](https://roli.com/us/product/roli-studio). Os algoritmos abaixo são versões próprias de recursos musicais. O software oficial controla LEDs, aplicativos, transporte da DAW, detalhes dos kits e edição de efeitos proprietários.

- **Touch Block**. Use `"touch":{"press":0.8,"glide":0.9,"glideLock":false}`. Aceita os cinco eixos de sensitivity, mode e semitoneLegato.
- **Loop Block**. Use `"loop":{"beats":4,"count":3}` e `"quantize":0.25`. O quantizador ajusta os inícios. O loop repete os eventos de nota e suas curvas internas. O pedal, Airwave e os macros usam a linha do tempo global. A gravação de MIDI está em --record.
- **Live Block e Smart Chords**. Defina `"scale":{"root":"C4","mode":"major"}` para aproximar cada nota da escala. Use major, minor, dorian, mixolydian, pentatonic ou chromatic. Use `"chords":{"type":"triad","bass":true,"adaptive":true}` para gerar vozes com baixo e inversões. Tipos diatônicos disponíveis são triad e seventh. Os intervalos fixos aceitam maj, min, dim, sus2, sus4, 7, m7, maj7 e power. Escreva uma nota de entrada para cada acorde e reserve espaço na superfície para todas as vozes.
- **Arpejador**. Use até três camadas. Exemplo `"arp":[{"step":0.5,"gate":0.75,"order":"bounce"},{"step":1,"order":"down","offset":0.25,"gain":0.6}]`. Outras ordens incluem up e asPlayed. step e offset usam semínimas. gate determina a fração da duração. octave desloca a camada. As curvas de expressão acompanham a posição dentro do gesto original.
- **Lightpad**. Use `"lightpad":{"mode":"notes","root":"C3","stride":4}` com eventos `{"at":0,"pad":[1,2],"dur":0.5}`. A primeira coordenada indica linha e a segunda indica coluna. Ambas vão de 0 a 3. Use `"lightpad":{"mode":"drums"}` numa pista própria. A matriz de notas MIDI por linha é 36/38/42/46, 41/45/48/50, 39/37/49/51 e 54/56/60/64. Os sons locais incluem bumbo, caixa, chimbal e percussão sintetizada.

## GRAND

Use `"soundDial":[[0,"A01"],[8,"B04"]],"slots":{"A01":"sub","B04":"cello"}`. O mapeamento local de A01 a D12 segue o formato histórico de bancos do [manual GRAND](https://www.allfordj.ru/upload/iblock/46d/rukovodstvo_polzovatelya_roli_grand_stage.pdf#page=25). O editor numera banco e programa a partir de zero no MIDI. Para equipamentos com outro mapa, use programs. Não há bancos originais de fábrica no Composer. O Studio tem duas entradas de pedal. Stage e Limited First Edition têm três.

## Cobertura e fontes

O inventário inclui as linhas pertinentes das coleções [Creator Instruments](https://roli.com/us/product/collection/create/instruments), [Software](https://roli.com/us/product/collection/create/software) e os 40 títulos da coleção [Sounds](https://roli.com/us/product/collection/create/sounds) encontrados na consulta à loja dos EUA. Os títulos e as etiquetas de compatibilidade dos pacotes são apenas metadados. Não há áudio nem licença desses produtos no arquivo. O inventário histórico usa também manuais, suporte e anúncios arquivados. Não foi possível confirmar a totalidade de promoções regionais, cores descontinuadas ou SKUs antigos. Consulte o link de cada item para confirmar a disponibilidade. Acessórios de uso geral associados à cadeia MIDI aparecem com sua finalidade e não são apresentados como fabricação da ROLI.
