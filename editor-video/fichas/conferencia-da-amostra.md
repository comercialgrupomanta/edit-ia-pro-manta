# Conferência da amostra (e do vídeo final)

Como conferir: o vídeo rodando, com som, numa janela do tamanho de um celular, do primeiro ao último segundo do
trecho (é nas bordas que o erro mais escapa). Cada item ganha um x ou um problema anotado. O conserto de um item
que falhou fica preso ao intervalo em que ele falhou; o que já estava aprovado em volta não se mexe.

Print não serve para ticar movimento. Um quadro parado mostra onde as coisas estão, mas não diz se a palavra
bateu com a fala, se a troca piscou ou se a peça fez o caminho certo. Para trocas e transformações, gere uma tira
a 30 qps (`helpers/tira_de_quadros.py`) e olhe quadro a quadro.

Trecho conferido: [de] a [até] s, em [estúdio | arquivo exportado].

**Fidelidade ao material**
- [ ] Data, valor, nome, prova e chamada iguais ao que a pessoa falou ou mandou.
- [ ] A inserção principal ajuda a entender a fala e é um arquivo que a pessoa mandou.
- [ ] Nada de clique, tela de sucesso, depoimento, reação ou número que não existe no material.
- [ ] Dado privado de outra pessoa (nome, telefone, e-mail, senha) borrado ou fora; no arquivo exportado, o
      `conferir_dados.py` saiu com 0 achado (`references/revisao.md`).

**Imagem**
- [ ] Nada em cima dos olhos e da boca (a não ser que o efeito seja no rosto).
- [ ] Todo texto dentro da zona segura e legível no celular.
- [ ] O texto em destaque diz o que importa e não cobre rosto nem legenda.
- [ ] Uma ideia por vez: dá para entender sem ler muita coisa ao mesmo tempo.
- [ ] Cada elemento entra na palavra que chama e sai antes do próximo bloco.
- [ ] A animação termina a explicação antes da fala mudar de assunto, sem clarão.
- [ ] Legenda some quando a cena escreve a fala grande.
- [ ] A última frase escrita fica na tela o tempo de ler antes do fim.
- [ ] A pessoa segue bem enquadrada, sem salto de recorte nas trocas; mãos e gestos que contam cabem.
- [ ] Transições sem piscar preto e sem quadro vazio; moldura e zoom voltam ao normal quando acabam.

**Recorte e profundidade** (se houver)
- [ ] Recorte conferido no cabelo, nas pontas dos dedos e em movimento.
- [ ] Texto atrás da pessoa só com o teste de recorte aprovado, e a palavra continua legível.
- [ ] O que se chama de 3D tem profundidade de verdade (laterais, luz, oclusão); camadas planas vêm rotuladas
      como 2,5D na entrega.

**Fala e corte**
- [ ] Emendas curtas (uns 0,12 s) e nenhum respiro de 0,25 s ou mais sobrando.
- [ ] Nenhuma palavra cortada no começo ou no fim (a fala do `conferir_corte.py` bate com o quote de cada trecho).
- [ ] Nenhuma frase repetida, nenhuma ressalva perdida, nenhuma frase montada que não foi dita.
- [ ] Legenda bate com o áudio (nomes, marcas e números iguais à fala), lê bem e não cobre informação.

**Som**
- [ ] Voz inteligível do começo ao fim.
- [ ] Cada som bate no quadro do movimento, sem cobrir a voz.
- [ ] Nada de som empilhado (espaço mínimo entre sons respeitado).
- [ ] Trilha audível no celular, mas uns 22 a 24 dB abaixo da voz.
- [ ] Volume final em torno de -14 LUFS.

**Veredito** (anote um)
- [ ] aprovado
- [ ] ajustar um ponto: [qual, com o intervalo]
- [ ] repensar a direção: [por quê]

Aprovado pela pessoa ou conferido por você? [pessoa, na mensagem de ... | conferência interna, autorização de ...]
