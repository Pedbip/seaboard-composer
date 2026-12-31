# Referências de timbre · versão 1.2

## Qual som está sendo comparado?

O [Seaboard 2](https://roli.com/us/manuals/seaboard-2) envia os gestos por MIDI e precisa de um instrumento sonoro. O [GRAND](https://roli.com/us/manuals/dashboard) também pode usar o motor embarcado. O nome do teclado sozinho não identifica o preset.

A [ROLI identifica três timbres de suas demonstrações](https://support.roli.com/en/support/solutions/articles/36000028424-guitar-and-saxophone-sounds-in-demo-videos). O saxofone vem de SWAM, a guitarra é Jazz Guitar do Kontakt e o baixo é Scarbee Pop Bass com processamento no Guitar Rig. Essas referências orientaram a escolha de famílias sonoras independentes. As amostras abaixo foram gravadas em instrumentos reais por outras equipes, sem vínculo de identidade sonora com esses produtos.

| Voz do Composer | Fonte CC0 | Alturas | Camadas | Gravações | Erro inicial | Erro ajustado |
|---|---|---:|---:|---:|---:|---:|
| tenor | [Tenor Saxophone, VCSL](https://github.com/sgossner/VCSL) | 23 | 2 | 46 | 0,5019 | 0,4479 |
| archtop | [Karoryfer Shinyguitar](https://github.com/sfzinstruments/karoryfer.shinyguitar) | 17 | 3 | 51 | 0,4471 | 0,3675 |
| jbass | [Karoryfer Growlybass](https://github.com/sfzinstruments/karoryfer.growlybass) | 14 | 4 | 56 | 0,5523 | 0,2860 |

O [manifesto](../assets/banks/open-sources.json) guarda a revisão, o arquivo original e o identificador de cada gravação. O sax usa tomadas sem vibrato para que o gesto controle a oscilação. As cordas usam o sinal elétrico com decaimento natural e sem repetição. Os recortes em mono têm no máximo 3,3 s no sax e 5,5 s nas cordas. O sax usa loop com transição. As notas da guitarra seguem a oitava do nome do arquivo. Para obter C4 = 60, o sax foi corrigido em +12 semitons e o baixo em −12 após medição da fundamental.

Na síntese, o perfil combina 16 parciais e 65 medidas de amplitude espaçadas em 50 ms. O teste da tabela retirou todas as tomadas de uma altura antes de prever seus harmônicos pelos registros vizinhos. A distância é a norma da diferença entre os vetores de amplitudes normalizadas, comparada com o ponto de partida da voz sintética. É uma medida interna de interpolação de harmônicos. Ela não compara o áudio com o Equator2, o SWAM ou o Kontakt. Para tocar as gravações, especifique tone e bank com o mesmo nome. Para ouvir só a síntese medida, omita bank.

~~~sh
python compose.py --audition tenor --bank tenor --out output/sax --mp3
python compose.py --audition archtop --bank archtop --out output/guitarra --mp3
python compose.py --audition jbass --bank jbass --out output/baixo --mp3
python compose.py --score skills/seaboard-composer/assets/trio.json --out output/trio --mp3 --stems
~~~

## Referências oficiais do Equator2

A série [OneSound](https://roli.com/blog/equator2-onesound-series-sculpt-your-sound-in-minutes) apresenta demonstrações de timbres individuais. O [exemplo de arranjo](https://roli.com/blog/building-an-ambient-track-in-equator2) documenta o uso de presets no contexto musical. Nenhum trecho das demonstrações foi importado ou transformado em banco de reprodução.

Não foi encontrada uma biblioteca pública de notas do Equator2 com permissão verificável de reutilização no Composer. As [condições da ROLI, seções 4.4 e 5.2](https://roli.com/us/legal/terms-of-service), distinguem a criação musical da criação de bibliotecas e restringem a reutilização de sons e derivados. Use o plugin licenciado para ouvir os presets de fábrica. Reserve --learn-probe e --calibrate a materiais próprios ou com autorização para essa finalidade.

## Comparar uma execução real sem criar um banco

Use a [partitura do trio](../assets/trio.json) ou outra execução original. Os MIDIs numerados levam cada instrumento a uma instância independente. Para o trio use 88 BPM e uma pista por arquivo, sem converter a expressão para canal único. Configure MPE com canal global 1, membros 2–16, bend por nota ±48 e global ±2. Confira o [manual do Equator2, página 31](https://assets.roli.com/equator2/support/manual/Equator2_User_Manual.pdf#page=31). Escolha o preset desejado e anote o nome, a versão e a posição dos macros. Preserve o início da sessão ao exportar a execução original, em WAV ou FLAC.

~~~sh
python compose.py --compare referencia.wav output/trio.wav --out output/trio
~~~

O resultado é um JSON de comparação, sem recortes ou dados de reprodução. O primeiro arquivo é a referência. O atraso positivo indica que a pista local entrou depois. O ajuste de nível positivo recomenda aumentar o áudio local. A diferença por faixa é a energia relativa local menos a de referência, em dB. Valores positivos indicam excesso naquela região. O cálculo alinha a envoltória em passos de 10 ms, com atraso máximo de 1 segundo. Compare execuções de 1 a 600 segundos da mesma partitura, preferencialmente uma pista por vez. O resultado depende da mixagem, dos efeitos e da execução. Não é uma nota de fidelidade perceptual.
