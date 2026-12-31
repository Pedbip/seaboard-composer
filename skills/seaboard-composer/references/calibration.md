# Calibração de timbres e bancos gravados

## Material incluído

O conjunto completo tem 282 notas. As 153 de sax tenor, guitarra e baixo estão detalhadas em [referências sonoras e comparação com o Equator2](roli.md). Esta seção descreve as primeiras 129 notas.

### Cordas e sopros da VSCO

As gravações são notas sustentadas da [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/), disponibilizadas sob CC0 por Versilian Studios. Créditos a Sam Gossner, Simon Dalzell / Ivy Audio e Elan Hickler. [Revisão usada](https://github.com/sgossner/VSCO-2-CE/tree/52ceb8232052f43e60090dbdccc6eff7d0252ac2) e [lista de arquivos e identificadores de origem](../assets/banks/sources.json).

O banco VSCO contém 129 recortes de até 3,25 segundos, convertidos para mono e FLAC 16 bits, com nível ajustado, fade final e pontos de repetição. As notas originais de violino usam C4 para o dó central. Nos outros quatro conjuntos, C3 representa o mesmo som. A medição espectral confirmou a diferença de oitava. Cada banco guarda a afinação estimada, a camada dinâmica e os limites de loop. O sampler interpola a leitura ao longo do Glide, mistura o fim e início do loop, seleciona a camada pelo Strike e alterna tomadas disponíveis.

| Voz | Referência | Arquivos | Alturas | Ataque mediano | Erro inicial | Erro ajustado |
|---|---|---:|---:|---:|---:|---:|
| cello | naipe de violoncelos | 27 | 13 | 270 ms | 0,4202 | 0,4194 |
| violin | violino solo | 30 | 15 | 225 ms | 0,5123 | 0,4647 |
| flute | flauta sem vibrato | 19 | 10 | 70 ms | 0,2414 | 0,1834 |
| reed | clarinete | 33 | 11 | 100 ms | 0,6126 | 0,3724 |
| brass | trompete | 20 | 10 | 50 ms | 0,4497 | 0,2493 |

As [medidas](../assets/profiles/) usam uma janela RMS de 10 ms para estimar ataque e cinco janelas espectrais de até 320 ms para procurar a fundamental e integrar 16 parciais. Na síntese, o ataque é adaptado à duração e à intensidade. As proporções harmônicas são interpoladas por nota e camada.

Na [avaliação interna](validation.json), todas as camadas de uma altura foram temporariamente retiradas a cada previsão. Comparamos a distância euclidiana média entre amplitudes normalizadas de 16 parciais da referência e as previstas com e sem ajuste. Menor é melhor. O resultado mede o formato espectral. A diferença no violoncelo foi mínima. Essa validação orientou o ajuste de interpolação e não é um ensaio independente nem uma medida de semelhança perceptual. Não mede a resposta tátil, latência, presets do [Equator2](https://roli.com/us/product/equator2) ou sensores ROLI.

## Reproduzir ou sintetizar

~~~sh
python compose.py --audition reed --out output/clarinete --mp3
python compose.py --audition reed --bank reed --out output/gravado --mp3
~~~

Use tone sem bank para a síntese com ajuste automático das oito vozes. Use `"profile":null` para desligar o ajuste. Para mesclar, use por exemplo `"tone":"flute","bank":"flute","sampleMix":0.65`. Perfis personalizados podem ser aplicados por caminho JSON.

## Medir um preset externo autorizado

Use apenas gravações e instrumentos cuja licença permita criar bancos. Para o Equator2, use a [comparação de uma execução musical](roli.md) sem extração de notas.

1. Use previews/calibracao.mid ou gere o mesmo MIDI com `python compose.py --probe --out output/teste`.
2. Abra em uma pista MPE com o preset desejado. Escolha som tonal sustentado e seco, sem arpejador, delay, reverberação ou compressor de saída. O teste contém quatro alturas, dois ataques, duas pressões e duas posições verticais. São 32 notas isoladas de dois segundos a cada três segundos.
3. Exporte o WAV desde o tempo zero até 96 segundos, sem cortar o silêncio inicial e sem saturação. Mantenha 60 BPM. O instrumento precisa permitir esse uso das gravações.
4. Execute os comandos abaixo. O primeiro cria o banco e os recortes. O segundo usa a grade de quatro combinações Press × Slide de cada camada, com interpolação durante a nota.

~~~sh
python compose.py --learn-probe meu-preset.wav --out output/banco
python compose.py --audition silk --bank output/banco.json --out output/escuta --mp3
~~~

Este teste usa Lift fixo e Glide neutro. A reprodução posterior aplica afinação e soltura locais. A sequência mede o som do preset. A curva de força física exigiria ensaios de pressão e velocidade conhecidos em cada teclado. O processo de leitura foi verificado com áudio sintético.

## Usar outras notas isoladas

Nomeie WAV, FLAC ou AIFF usando a nota real, como C4.wav e A4_forte.wav. A varredura cria um mapa com caminhos absolutos. Ajuste as camadas manualmente por low e high de 0 a 1. Acrescente loop em segundos e gain quando necessário. Arquivos sem loop terminam ao chegar ao fim da amostra. Não use faixas musicais inteiras.

~~~sh
python compose.py --make-bank minhas-notas --out output/local
python compose.py --calibrate output/local.json --out output/perfil
python compose.py --audition flute --profile output/perfil.json --out output/ajuste --mp3
~~~

O perfil personalizado agrega camadas por altura para representar o espectro médio. Para sintonia por camada use os bancos de reprodução. Um caminho de banco ou perfil no JSON é resolvido em relação à partitura. Os arquivos de uma amostra são relativos ao manifesto do banco.
