# Pedidos de ajuste prontos

Pedidos curtos pra quando o vídeo já está andando. Ofereça quando a pessoa estiver com dificuldade de explicar o que quer. Os campos entre colchetes são dela.

Pra você (IA): cada pedido diz o que fazer. Mexa só no que foi pedido, mostre o trecho mexido no estúdio e só renderize de novo no fim. Autorização em camadas: se a pessoa pediu pra ver antes, espere; se não, confira e siga.

## Corte, ritmo e trecho

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 1 | Tem pausa sobrando, está arrastado | `Deixa mais seco: pausas de no máximo [0,15] segundo e começa direto na primeira palavra.` | Aperta as emendas no corte pela onda (`references/corte.md`); no vídeo já pronto, `references/corte-seco.md` |
| 2 | Só um pedaço está errado | `Entre [00:12] e [00:18], [O QUE MUDAR]. Não mexe no resto.` | `references/revisao.md`, "Conserto num trecho": muda o mínimo, compara com a aprovada fora do trecho |
| 3 | Parece slide, sem ritmo | `Tá parado. Deixa mais dinâmico sem encher de coisa.` | Punch-ins nas ênfases, trocas visuais a cada 2 a 4 s, peças que mudam de estado no lugar de cartões novos |
| 4 | Imagens e textos fora da hora | `As imagens e os textos estão entrando fora da hora. Acerta pela minha fala, sem mudar o resto.` | `references/direcao-por-blocos.md`, "Auditoria de tempo": tabela elemento, frase, entrada, saída; órfão sai |

## Tela, pessoa e enquadramento

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 5 | Tem coisa demais na tela | `Não mexe em nada ainda. Me diz o que está sobrando ou brigando na tela, no máximo cinco coisas.` | `references/revisao.md`, "Diagnóstico só de leitura": até 5 prioridades, cada uma com uma saída (deixar, mover, encolher, atrasar ou remover) |
| 6 | Tá poluído e já pode mexer | `Tá poluído. Tira o que não ajuda e deixa uma ideia por vez.` | Diagnóstico e depois "Limpar sem esvaziar" (`references/direcao-por-blocos.md`), amostra de um bloco enxuto |
| 7 | Texto ou moldura em cima do rosto | `O texto tá em cima do meu rosto em [00:08]. Arruma pela posição do meu rosto.` | Acha a causa (posição, camada ou máscara) e refaz pelo `face_layout` |
| 8 | A pessoa anda e sai do meio | `Entre [00:20] e [00:26] eu me mexo e saio do meio. Me acompanha sem tremer.` | `references/enquadramento.md`, "Acompanhar a pessoa dentro da tomada" |
| 9 | Mudar de formato | `Faz esse mesmo vídeo em [16:9 ou 9:16] sem perder nenhum texto.` | `references/enquadramento.md`, "Mudar o formato": versão separada, amostra nos pontos que mais apertam |
| 10 | Testar o recorte | `Testa se dá pra me recortar do fundo em uns 5 segundos antes de fazer o resto.` | `references/enquadramento.md`, "Portão do recorte": mostra o teste e espera |
| 11 | Texto atrás da pessoa | `Em [00:12], quando eu falo "[FRASE]", põe a palavra [PALAVRA] grande atrás de mim.` | Modelo 11 (composição em planos), depois do teste de recorte; entrega diz 2,5D |

## Animação, texto e 3D

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 12 | Quer animação num ponto | `Em [00:21], quando eu falo "[PALAVRA]", põe [TIPO: lista, número, notificação, carimbo...].` | `references/animacao.md`, entra na palavra (tempo medido na onda com `palavras_na_onda.py`: o Whisper adianta até 0,3 s), com o som que combina |
| 13 | Animações aparecem e somem como slide | `As animações parecem slide. Faz uma virar a outra, mostrando o que muda.` | `references/animacao.md`, "Peças que mudam de estado" (cenas `k2d_arquivo` e `k2d_conversa` do kit 2D); transições em cadeia do plano |
| 14 | Explicação longa | `Quando eu explico [ASSUNTO], monta um esquema que vai crescendo a cada parte que eu falo.` | `references/animacao.md`, "Diagrama que cresce com a fala": cena `k2d_esquema` do kit 2D, com a forma que a fala tem |
| 15 | Lettering nas frases fortes | `Põe lettering nas minhas frases mais fortes, no estilo que eu já aprovei.` | Modelo 13 (`references/modelos.md`) com a peça `lettering`: lista de 2 a 4 expressões ditas antes, uma por vez, legenda fora desses trechos (`references/lettering.md`) |
| 16 | Texto com tudo do mesmo peso | `Os textos estão todos com o mesmo peso. Organiza o que é principal, o que é apoio e a chamada.` | `references/lettering.md`, "Revisão de hierarquia", com antes e depois |
| 17 | Explicação espacial | `Explica [O QUE] em 3D de verdade, ou me diz por que fica melhor no plano.` | Modelo 12 e `references/3d.md`: teste de 5 s antes do resto |

## Kit 2D e destaques grandes

Para você (IA): as cenas ficam em `compositions/cenas/2d/` do projeto; copie, renomeie e mude só o `PARAM`
(`references/animacao.md`, "Kit 2D"). Conte à pessoa, em uma linha por ação, o que muda e em que palavra.

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 36 | Mostrar que o mesmo arquivo mudou | `Quando eu falo de [O QUE MUDOU: os respiros, os erros, o tamanho], mostra o vídeo mudando no mesmo lugar, uma coisa de cada vez.` | `k2d_arquivo`: `marca`, `fecha` e `selo`, cada um na sua palavra; duração só se foi medida |
| 37 | Conversa que anda até o pedido | `Quando eu conto a conversa com [QUEM], mostra um celular com as mensagens chegando e terminando em [ESTADO: pedido confirmado, pago...]. As mensagens são: [TEXTO OU PRINT].` | `k2d_conversa`: cada balão no lugar reservado, selo do topo que muda; texto do print ou da fala; nome neutro sem autorização |
| 38 | Esquema com exemplo aceso | `Quando eu explico [ASSUNTO], monta um esquema com [AS ETAPAS / OS GRUPOS / AS CAUSAS] que cresce enquanto eu falo. No exemplo, acende o caminho de [PARTE] até [PARTE].` | `k2d_esquema` com a `forma` da fala, seta só na palavra da ligação, fim parado uns 2 s |
| 39 | Antes e depois desenhado | `Mostra [O ANTES] e [O DEPOIS] na mesma escala, com os nomes [RÓTULO DO ANTES] e [RÓTULO DO DEPOIS], e acende só o que mudou.` | `k2d_antes_depois` (faixas de tempo ou duas imagens do projeto); rótulo literal, nada piorado de um lado |
| 40 | Vídeo curto só com frases grandes | `Faz esse vídeo como fala curta com destaques grandes: de 2 a 4 frases minhas na tela, uma de cada vez, no estilo [ESTILO].` | Modelo 13 (`references/modelos.md`): mostra a lista de expressões antes, amostra de uma, depois o resto |
| 41 | Pedido que eu faço para a IA | `Quando eu falo o pedido que faço para a IA ([O PEDIDO]), mostra uma barra digitando esse pedido junto com a minha voz e, na palavra [A PALAVRA DO RESULTADO], o botão envia e aparece [O RESULTADO].` | `k2d_comando`: `texto` igual ao pedido falado, `inicio`, `fim` e `envio` em palavras da fala, `selo` só com o que o vídeo mostra ou mede; não prova que a IA fez o pedido nem em quanto tempo |
| 42 | Uma coisa numa escala | `Quando eu falo de [O QUE: custo, risco, nível, nota], mostra um medidor com a agulha indo para [A ZONA OU O VALOR] e a leitura [O TEXTO].` | `k2d_medidor`: `acoes` com `valor`, `leitura` e a palavra de cada uma, `zonas` com as cores; só valor e leitura que a fala ou um dado do projeto trazem |
| 43 | Busca digitada e chamada | `Quando eu falo o que [QUEM] busca ([O TERMO]), mostra uma barra de busca digitando esse termo junto com a minha voz e, na palavra [A PALAVRA DO RESULTADO], um cartão de resultado com [TÍTULO] e [LINHA CURTA]. Quando eu falo [A PALAVRA DA CHAMADA], entra o selo "[Comenta PALAVRA]".` | `k2d_busca`: `termo` igual ao que foi dito, `inicio` e `envio` em palavras da fala, `resultado` com `titulo` e `linha` só do que a fala diz, `chamada` com `texto` e a palavra em `em`; não é uma busca de verdade e não prova que o resultado existe |
| 44 | Lista de pontos que vão sendo concluídos | `Quando eu falo os pontos ([OS ITENS]), escreve cada um num bloco de notas na hora em que eu falo e, quando eu falo [A PALAVRA DO CHECK], a bolinha vira check. O último item fica em destaque.` | `k2d_notas`: `itens` com `texto` e a `palavra` de cada um, `check` com a palavra em que a bolinha vira check (sem `check` a bolinha fica aberta), `destaque: true` no último; só os itens que a fala diz e só marca como feito o que a fala diz que foi feito |

## Som e voz

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 18 | Som demais ou de menos | `Deixa só [5 ou 6] efeitos sonoros, nos momentos mais fortes.` / `Põe som em cada animação.` | `references/som-e-trilha.md`, respeitando o espaço mínimo entre sons |
| 19 | Trilha alta ou sumida | `A trilha tá [alta/sumida]. Deixa uns [22] dB abaixo da minha voz.` | `mixar_trilha.py` com o valor pedido e mede o resultado |
| 20 | Voz com chiado ou volume irregular | `Tem [chiado / volume subindo e descendo]. Limpa sem mudar minha voz e me mostra antes e depois no mesmo volume.` | `references/revisao.md`, "Voz": amostra com voz fraca, forte e silêncio, igualadas |

## Legenda, materiais e comparação

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 21 | Nome errado na legenda | `Na legenda, onde está [ERRADO] o certo é [CERTO]. Confere as outras palavras difíceis também.` | Corrige em `"correcoes"` no projeto e revisa nomes, números e marcas |
| 22 | Antes de entregar | `Confere a legenda palavra por palavra com o áudio e me lista as palavras que ficaram em dúvida.` | `references/revisao.md`, "Legendas checadas no áudio", com `palavras-duvidosas.md` |
| 23 | Antes de postar um vídeo com tela, conversa ou borrão | `Confere se não aparece nenhum dado pessoal no vídeo final. Não pode aparecer: [NOMES, CONVERSAS, PROJETOS].` | `references/revisao.md`, "Dado pessoal no arquivo exportado": `conferir_dados.py` lê todos os quadros e diz o quadro e o lugar de cada achado |
| 24 | Pasta cheia de arquivos | `Tenho muitos arquivos em [PASTA]. Escolhe só o que serve pra minha fala e me diz o que falta.` | `references/revisao.md`, "Triagem dos materiais": quatro tipos, duplicatas, lacunas |
| 25 | Antes e depois | `Faz um antes e depois de [O QUE] sem favorecer nenhum lado.` | `references/revisao.md`, "Comparação justa": dois vídeos no bloco `comparar`, algo que se desenha na cena `k2d_antes_depois` |

## Referência e padrão

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 26 | Tem uma referência | `Quero parecido com esse vídeo: [ARQUIVO OU LINK]. Mede o estilo e usa no meu, sem copiar o conteúdo.` | `references/referencia-medir.md` + `references/referencia-aplicar.md` |
| 27 | Guardar o estilo de uma referência | `Analisa esse vídeo e me deixa um pedido pronto pra usar esse estilo em outros vídeos.` | Só a medida, com `trechos.csv`, `leitura.md` e `pedido.md` de três lacunas. Não edita nada |
| 28 | Duas referências | `Usa a montagem do vídeo [A] e o lettering do vídeo [B].` | `references/referencia-aplicar.md`, "Várias referências": um papel para cada |
| 29 | Repetir o estilo aprovado | `Edita o vídeo da pasta [PASTA NOVA] com o padrão do vídeo da pasta [PASTA APROVADA].` | Lê o `padrao.json` do aprovado e começa dele |
| 30 | Aprovado, pode seguir | `Aprovado. Faz o vídeo inteiro nesse padrão e guarda o padrão pros próximos.` | Completo + salva `padrao.json` e anota o veredito no briefing do vídeo |

## Versões e lote

| # | Quando usar | Pedido | O que você faz |
|---|---|---|---|
| 31 | Trocar a abertura | `Troca o gancho escrito por "[NOVO GANCHO]" e deixa o resto igual.` | Muda só o texto do gancho, versão nova com nome que diz o que mudou |
| 32 | Várias aberturas pra testar | `Faz uma versão pra cada gancho da pasta [PASTA DOS GANCHOS], com o mesmo corpo.` | `references/variacoes.md`, "Lote de ganchos": um corte e um projeto por versão, corpo conferido com `comparar_corpo.py`, trilha mixada em cada uma |
| 33 | Testar uma coisa de cada vez | `Faz [N] versões mudando só [O QUE: o texto da abertura, a primeira frase, a chamada, o enquadramento].` | `references/variacoes.md`: uma hipótese por versão, planilha e registro de materiais |
| 34 | Muitas versões prontas | `Confere e exporta todas as versões da pasta [PASTA] e me dá a lista do que passou.` | `references/variacoes.md`, "Liberar muitas versões": checagem por item |
| 35 | Quanto gastou | `Quanto isso gastou até agora?` | `references/revisao.md`, "Custo, sem inventar": só números que existem |
