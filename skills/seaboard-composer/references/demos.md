# Seaboard e Equator2 · resposta ao toque

Use [Seis gestos](../assets/gestos.json) para ouvir as mudanças. A partitura é original. Consultei as descrições, os capítulos e os créditos de quatro vídeos da ROLI no YouTube e os artigos técnicos abaixo. Não ouvi nem analisei a trilha dos vídeos. Não há amostras, transcrições ou presets extraídos. As fontes identificam instrumentos e gestos. Os valores de síntese, tempos, curvas e intensidades são escolhas do Composer.

## O que ouvir na comparação

| Tempo local | Timbre | Referência publicada | Interpretação no Composer |
|---|---|---|---|
| 0:00 | pluck | [BLOCK M, 0:00](https://www.youtube.com/watch?v=jktUwzxoXaI) · Big Steel String Guitar | Compare dois ataques na mesma altura. Um Strike forte acentua os harmônicos agudos, que recuam nos primeiros 65 ms. |
| 0:04 | tide | [BLOCK M, 0:29](https://www.youtube.com/watch?v=jktUwzxoXaI&t=29s) · Analog Chase Pulsation | O Slide acima de 0,52 introduz duas pulsações por tempo, com profundidade independente por dedo. |
| 0:08 | silk | [RISE 2, 5:00](https://www.youtube.com/watch?v=mPeWdxrCsLg&t=300s) · Strings – Slide to Brass | A pressão faz o crescendo. Deslizar de 0,48 a 0,96 troca gradualmente cordas por metais, sem reiniciar a nota. Graves um pouco à esquerda e agudos à direita. |
| 0:12 | ember | [BLOCK M, 0:44](https://www.youtube.com/watch?v=jktUwzxoXaI&t=44s) e [1:10](https://www.youtube.com/watch?v=jktUwzxoXaI&t=70s) · Density Polyscar e Juno Synth Pop | A pressão abre o espectro de cada voz. O Glide mantém a afinação contínua que já existia na versão 1.2. |
| 0:16 | glass | [BLOCK M, 1:30](https://www.youtube.com/watch?v=jktUwzxoXaI&t=90s) · Ice Keys | Duas notas iguais. A segunda soltura é rápida e excita uma ressonância curta. Com sustain, a ressonância aguarda o fim da sustentação. |
| 0:20 | velvet | [Perguntas sobre o RISE 2, 15:08](https://www.youtube.com/watch?v=s0cC3MocTek&t=908s) · Smoky Rhodes | O ataque ganha um componente metálico que decai antes do corpo do piano elétrico. |

A nova voz **accordion** pode ser ouvida separadamente no seletor do guia. O [RISE 2 aos 4:12](https://www.youtube.com/watch?v=ac51qKyCYk8&t=252s) identifica o acordeão do Equator2. A [descrição da ROLI](https://roli.com/blog/see-the-new-all-black-seaboard-rise-2-keyboard-in-action) sugere o gesto do fole. Aqui a pressão controla o volume das palhetas e seu brilho. Teste uma nota longa com pressão de 0,12 a 0,9 e volta a 0,12.

A ROLI descreve [pressão para abrir o filtro e Slide para introduzir modulação periódica](https://roli.com/blog/best-house-presets-in-equator2) em outros presets. Essa é a inspiração dos mapeamentos de ember e tide. A distribuição estéreo em silk segue a ideia de [Orchestral Ensembles](https://roli.com/blog/how-we-made-the-stunning-sounds-of-orchestral-ensembles). Os créditos separam o Equator2 dos instrumentos de [outras bibliotecas](roli.md).

## Verificação local

Os MP3 do guia têm 26,03 s e volume integrado de −18 LUFS, com diferença inferior a 0,01 LU entre A e B. A mesma sequência produz MIDI e registros de eventos idênticos. O WAV clássico desta partitura foi comparado byte a byte com o produzido pelo pacote 1.2.0.

Energia acima de 1.100 Hz como fração da energia total de um Lá 4 seco, sintetizado a 44,1 kHz. O teste usa uma janela de Hann, sem normalização do render. A nota dura um segundo, com Strike 0,8, Press 0,6, Slide 0,5 e Lift 0,9, exceto o controle indicado.

| Timbre e controle | Janela a partir do ataque | Clássico | Expressivo |
|---|---|---:|---:|
| pluck · Strike 1 | 0–45 ms | 14,58% | 22,16% |
| silk · Slide 1 | 300–800 ms | 21,15% | 32,28% |
| ember · Press 1 | 300–800 ms | 10,22% | 23,29% |
| glass · Lift 1 | 1.010–1.080 ms | 0,39% | 17,40% |
| velvet · Strike 1 | 0–90 ms | 1,51% | 6,44% |

Essas medidas mostram o efeito dos controles no áudio local. Elas não quantificam semelhança com o Equator2. Para medir a distância de uma referência externa, use o [procedimento de comparação](roli.md) com um registro autorizado da mesma execução.
