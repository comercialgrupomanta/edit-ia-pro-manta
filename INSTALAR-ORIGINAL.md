# INSTALAR.md · EDIT IA PRO

Quem lê este arquivo é a IA do comprador (Claude Code ou Codex), não a pessoa. Siga do começo ao fim.

## Pra você, IA

Você vai instalar o EDIT IA PRO neste computador pra uma pessoa que não é técnica. Ela colou uma mensagem pedindo isso e espera que você faça tudo.

- Português do Brasil simples, frases curtas. Nunca cole comando, log ou caminho comprido na conversa.
- Nunca peça pra ela digitar comando. O máximo que ela faz é clicar em "permitir" ou trocar a permissão do app.
- Antes de uma etapa demorada, diga mais ou menos quanto tempo leva. Comando que passa de 2 minutos: rode em segundo plano (ou com tempo limite longo) e vá conferindo.
- Deu erro: leia a seção "Erros conhecidos" no fim deste arquivo antes de tentar outra coisa. Se em 3 tentativas não resolver, pare e mostre um texto curto pra ela mandar pro suporte, com: sistema, app (Claude ou Codex), etapa e a mensagem de erro.
- **Não use sudo, não use "Executar como administrador" e não instale nada que peça senha de administrador.** O instalador foi feito pra não precisar.
- **Nunca mexa em segurança do sistema:** não desligue o Controle Inteligente de Aplicativos, o antivírus ou o Firewall, não crie exceção, não troque a política de execução do PowerShell (`Set-ExecutionPolicy`). Se for preciso, explique e deixe a decisão com a pessoa.

## Etapa 0 · O app deixa instalar? (30 segundos)

Antes de tudo, confira se você consegue gravar um arquivo na pasta pessoal dela e acessar a internet (por exemplo, baixar `https://pypi.org/simple/`).

- **Codex:** se der "Access denied", "Acesso negado", "os error 5", `SEC_E_NO_CREDENTIALS`, "403" ou falta de internet, o Codex está no modo protegido. No Windows, confira também com `whoami` (se o usuário tiver `codexsandbox` no nome, é o modo protegido) e se dá pra gravar um arquivo dentro da pasta `.codex` dela (no modo protegido ela fica só pra leitura, mesmo quando a pasta pessoal grava e a internet funciona). Pare e diga pra ela: "Embaixo da caixa de mensagem tem o seletor de permissão. Troque para **Full access** (Acesso total), abra uma conversa nova e cole a mensagem de novo." Não tente contornar com outra pasta: as pastas de skills (`.codex` e `.agents`) não podem ser gravadas no modo protegido.
- **Codex no Mac:** o modo protegido também atrapalha quando tudo parece funcionar: ele não deixa usar a placa de vídeo nem mudar a prioridade dos processos, e a edição para depois ("No Metal device available", "EPERM ... uv_os_setpriority"). Se a variável de ambiente `CODEX_SANDBOX` existir, é o modo protegido. Peça o **Full access** (Acesso total) também no Mac, antes de começar.
- **Claude:** ele pede permissão comando por comando. Diga pra ela clicar em "permitir" quando aparecer.

## Etapa 1 · Conferir o computador (1 minuto)

Aceitos:
- Mac com chip Apple (M1 ou mais novo), macOS 13 ou mais novo.
- Mac com processador Intel, macOS 14 ou mais novo.
- Windows 10 ou 11 de 64 bits, processador Intel ou AMD.

Não aceitos: Windows em processador ARM (Snapdragon; no Windows, `PROCESSOR_IDENTIFIER` ou `PROCESSOR_ARCHITECTURE` com "ARM"), Windows de 32 bits, Linux, Chromebook, celular. Se for um desses, explique com calma que o EDIT IA PRO não roda nesse computador e que ela pode pedir o reembolso pela plataforma de pagamento.

Precisa de uns 5 GB livres e internet.

## Etapa 2 · Deixar o pacote no lugar certo (1 minuto)

A pasta final tem que ser `EDIT-IA-PRO` dentro da pasta pessoal dela (no Mac, `~/EDIT-IA-PRO`; no Windows, `%USERPROFILE%\EDIT-IA-PRO`).
- Se ela mandou um link, baixe o zip **pelo terminal** (`curl -fL -o <arquivo> <link>`; no Windows, `curl.exe`), não pelo navegador nem pela ferramenta de ler páginas.
- Se ela disse que já baixou, procure `EDIT-IA-PRO*.zip` em Downloads e, se não achar, na Mesa (Área de Trabalho). Não achou: peça pra ela dizer onde salvou. Não peça pra ela anexar o zip no chat (ele passa do limite de anexo).
- Descompacte e mova a pasta pra dentro da pasta pessoal. No Windows, descompacte com `tar -xf "<zip>" -C "%USERPROFILE%"` (vem no Windows 10 e 11). Se você já descompactou pra ler este arquivo, só confira o lugar.
- No Mac, o sistema pode perguntar se o app pode acessar a pasta Downloads. Diga pra ela clicar em "Permitir".

## Etapa 3 · Ferramenta de instalação (1 a 3 minutos, sem senha)

**Mac:** se o comando `uv` já existe, pule. Senão: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Depois, até o fim desta instalação, use o caminho completo `~/.local/bin/uv`.

**Windows:** não use o script do uv nem o `uv run` aqui (o Python que o uv baixa sozinho não tem assinatura e o Windows pode bloquear: "os error 4551"). Rode o preparador do Python oficial. Ele baixa o Python oficial em zip (o pacote da Python Software Foundation no nuget.org, assinado), confere e descompacta em `%USERPROFILE%\.editor-video\python312`: sem instalador, sem senha e sem o Windows Installer. Só se o zip não vier ele tenta o instalador do python.org, só pra este usuário.

```
powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\EDIT-IA-PRO\windows\preparar-python.ps1"
```

(No Git Bash, troque `%USERPROFILE%` por `$USERPROFILE`.) A última linha mostra `PYTHON=<caminho>`. Guarde esse caminho: é ele que roda o instalador. Se ele já achar um Python oficial 3.10 a 3.13, usa esse.

## Etapa 4 · Rodar o instalador (10 a 20 minutos)

**Mac**, dentro da pasta `EDIT-IA-PRO`:

```
uv run --no-project python instalar.py
```

**Windows**, com o caminho que a Etapa 3 mostrou:

```
& "<PYTHON>" "$env:USERPROFILE\EDIT-IA-PRO\instalar.py"        (PowerShell)
"<PYTHON>" "$USERPROFILE/EDIT-IA-PRO/instalar.py"              (Git Bash)
```

Ele faz tudo sozinho, sem senha: confere a permissão do app, baixa (no Windows) o uv, o ffmpeg e o Node de versões fixas e conferidas pra `~/.editor-video` e `~/.local/bin`, deixa isso no PATH dos próximos apps, instala o Chip Editor (skill `editor-video`, que já traz a direção de edição com animações dentro) com as dependências, tira as skills da Sala de Corte de uma instalação antiga e instala as skills oficiais do HyperFrames, no Claude Code e no Codex. Por último baixa o navegador sem tela que o HyperFrames usa pra renderizar (uns 120 MB); se o download parar, ele apaga o pedaço e tenta de novo.

Leia o resumo no fim. Todas as linhas têm que estar "ok". Se alguma disser "falta", leia a nota (ela diz a causa quando é um erro conhecido), resolva e rode de novo (ele só refaz o que falta). Se ele parar logo no começo com "PAREI ANTES DE COMEÇAR", é a Etapa 0: a pessoa precisa trocar a permissão do app.

## Etapa 5 · Teste de verdade (5 minutos; obrigatório)

Rode o mesmo comando da Etapa 4 com `--teste` no fim. Ele grava um vídeo com o ffmpeg, abre as bibliotecas, transcreve 8 segundos do vídeo de teste com um modelo pequeno (uns 75 MB) e renderiza 2 segundos no HyperFrames (a primeira vez baixa o navegador sem tela, uns 120 MB). Tem que terminar com "Teste aprovado". Vale no Mac também: só siga quando ele disser "Teste aprovado".

Se o resumo falar do **Controle Inteligente de Aplicativos**, leia pra ela o texto que o instalador mostrou, em palavras simples, e deixe a decisão com ela. Você não desliga nada.

## Etapa 6 · Abrir de novo e testar a edição (5 minutos)

1. Diga pra ela fechar o app INTEIRO (Claude ou Codex, não só a conversa) e abrir de novo, no Windows e no Mac: o app só enxerga o PATH novo e as skills novas depois disso.
2. Numa conversa NOVA (as skills só aparecem em conversa nova) ela escreve: "edita o vídeo de teste que está na pasta EDIT-IA-PRO/teste".
3. Avise que a primeira transcrição de verdade baixa o modelo de voz (uns 1,6 GB) e demora mais, só dessa vez.

## Etapa 7 · Explicar o uso (na última mensagem desta conversa)

Em até 5 linhas:
- Pra editar: abra uma conversa nova e escreva "edita o vídeo da pasta" e o nome da pasta.
- Pode gravar do jeito que sair, com erro e repetição: o Chip fica com a última tomada certa e tira os respiros.
- Ele faz tudo e mostra pronto. Se quiser aprovar o corte antes, é só pedir "me mostra o corte antes de pôr legenda".
- Animações, moldura, lettering, efeitos e trilha (se ela tiver uma música) vêm no mesmo pedido.
- O vídeo pronto fica dentro da pasta dos vídeos, na pasta do projeto (com o nome do vídeo), em `renders`.

## Erros conhecidos (Windows)

| O erro diz | O que é | O que fazer |
|---|---|---|
| "Access to the path is denied", "Acesso negado", "os error 5" | O Codex no modo protegido (ou o antivírus protegendo uma pasta) | Codex: a pessoa troca a permissão para **Full access** e recomeça numa conversa nova. Se já está em Full access e a pasta é Documentos ou Área de Trabalho: pode ser o "Acesso controlado a pastas" do antivírus; use outra pasta (a pessoal, por exemplo). |
| `SEC_E_NO_CREDENTIALS`, `0x8009030e`, "403", sem internet | O modo protegido do Codex bloqueia a internet; ou proxy da empresa/escola | Codex: **Full access**. Rede da empresa: outra internet. |
| "os error 4551", "Uma política de Controle de Aplicativo bloqueou este arquivo" | O Controle Inteligente de Aplicativos (Smart App Control) ou uma política da empresa barrando programa sem assinatura | Confira se a Etapa 3 foi feita (Python oficial, nunca o do uv). Se o bloqueio for no ffmpeg, nas bibliotecas ou no navegador do render, leia pra ela o texto do instalador: só funciona com o controle desligado, e quem decide é ela, em Segurança do Windows > Controle de aplicativos e navegador. Computador da empresa: outro computador. |
| "modo protegido (sandbox)", usuário `codexsandboxonline` ou `codexsandboxoffline`, ou o preparador do Python saiu com o código 7 | O Codex está rodando os comandos como outro usuário do Windows, sem acesso às pastas dela | A pessoa troca a permissão para **Full access**, abre uma conversa nova e cola a mensagem de novo. Não tente contornar. |
| `0x80070003`, "caminho não encontrado", "Failed to install MSI package", ou o instalador do Python terminou com o código 3 | O instalador do python.org (Windows Installer) não achou uma pasta. Acontece com o Codex no modo protegido e em alguns Windows | Confira o modo protegido (linha de cima). Se o arquivo `windows\preparar-python.ps1` não fala em "nuget", o pacote é antigo: baixe o zip de novo pelo link e recomece da Etapa 2. O preparador novo não usa esse instalador. |
| "a instalação do Python ficou parada esperando uma janela do Windows" | Já existe um Python 3.12 "para todos os usuários" com defeito, e o Windows pediu a senha de administrador numa janela | Peça pra ela fechar a janela do Windows, se estiver aberta. Não peça senha de administrador: mostre o texto pro suporte. |
| "npm.ps1 cannot be loaded", "execução de scripts foi desabilitada" | O PowerShell não roda `npx` | Use `npx.cmd` (ou o `build.py`), nunca mude a política de execução. |
| `python3` abre a Microsoft Store ou "Python não foi encontrado" | O Windows não tem `python3` | Feche e abra o app (o instalador criou o atalho `python3`). Até lá, use o caminho do Python da Etapa 3. |
| `uv` ou `ffmpeg` "não reconhecido" logo depois de instalar | O app foi aberto antes do PATH novo | Feche o app inteiro e abra de novo. Até lá, use `%USERPROFILE%\.local\bin\uv.exe`. |
| "DLL load failed", `MSVCP140.dll`, `VCRUNTIME140.dll`, `onnxruntime_pybind11_state`, "Uma rotina de inicialização da biblioteca de vínculo dinâmico (DLL) falhou" | Falta o Visual C++ da Microsoft, ou ele está velho | Peça pra ela baixar e instalar o Visual C++ pelo link oficial `https://aka.ms/vs/17/release/vc_redist.x64.exe` (se disser que já está instalado, clicar em Reparar) e reiniciar o computador. Depois rode o `--teste` de novo. Você não instala: o Windows pede a confirmação dela. |
| `0xC0000005`, "access violation", "Windows fatal exception" na transcrição | A biblioteca de voz (CTranslate2) caiu | A skill já tenta de novo sozinha num modo seguro. Se ela disser que caiu de novo, siga o texto dela: Visual C++ (linha de cima), reiniciar e mandar de novo. Se continuar, mostre o texto pro suporte. |
| "WinError 32", "sendo usado por outro processo" na segunda montagem do mesmo vídeo | Projeto criado com um pacote antigo (antes de 17/11/2026) | Rode `python3 "<pasta da skill>/modelo-projeto/build.py" atualizar "<pasta do projeto>"` e monte de novo. |

## Erros conhecidos (Mac)

| O erro diz | O que é | O que fazer |
|---|---|---|
| "No Metal device available", `metal::load_device` | O app da IA está no modo protegido (no Codex, permissão diferente de Full access) e não deixa usar a placa de vídeo | A skill transcreve pelo processador, mais devagar. Peça pra ela trocar pra **Full access** e abrir uma conversa nova. |
| "EPERM", `uv_os_setpriority` no render | HyperFrames antigo (0.8.79) no modo protegido | Este pacote usa o 0.8.231, que não para por isso. Projeto criado antes: `python3 "<pasta da skill>/modelo-projeto/build.py" atualizar "<pasta do projeto>"`. E **Full access**. |
| "git not found", "xcrun: error: invalid active developer path" | Faltam as ferramentas de linha de comando da Apple | Rode `xcode-select --install`: abre uma janela da Apple; peça pra ela clicar em Instalar e esperar terminar. Depois rode o instalador de novo. |
| "Permission denied" ou "Operation not permitted" na `.venv` da skill, ou "mlx-whisper não está instalado" | O ambiente da skill foi criado no modo protegido ou com outro dono | Com **Full access**, rode o instalador de novo. Se continuar, apague a pasta `.venv` de dentro da skill (`~/.claude/skills/editor-video/.venv` e `~/.codex/skills/editor-video/.venv`) e rode de novo. Nunca use sudo. |
| O render fica parado baixando o navegador, ou passa de 10 minutos sem andar | O download do navegador sem tela (uns 120 MB) travou | Rode `npx --yes hyperframes@0.8.231 browser ensure --force` (apaga o pedaço e baixa de novo) e renderize de novo. |
