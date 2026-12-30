# Decisões

Decisões do Arthur que mudam ou completam a especificação. A mais nova vale sobre a mais antiga.

## 2026-12-30: a etapa 2 tem duas entregas

- **2A, imagem:** F10 a F18 e F60.
- **2B, física e som:** os outros itens da etapa 2.
- Nenhum item sai da etapa. A primeira parte da 2A é antisserrilhado, protótipo do reflexo planar e emenda da luminária. Luz, névoa, raios, piso molhado e bloom esperam a resposta do Arthur a essa parte.

## 2026-12-30: licenças dos sons

- Sons CC BY são aceitos, com o crédito em `docs/licencas.md`.
- Sons CC BY-NC só entram na versão pessoal e ficam marcados para troca. O `.exe` para divulgação não leva nenhum.
- Isso vale sobre a seção 14.2 da especificação, que só aceitava CC0 do Freesound e proibia a restrição não comercial.

## 2026-12-30: a F67 é conferida com as músicas existentes

- A F67, "Música em camadas", será conferida na etapa 7 com as faixas existentes da versão pessoal, e não com o tema próprio da seção 14.6.

## 2026-12-30: a placa de referência é a RTX 4060 Ti do PC de casa

- O trabalho continua por enquanto no PC com a RX 7600, que substituiu a RTX 3060 Ti. As metas das seções 7.9 e 11.10 não mudam, e a medição é repetida depois na RTX 4060 Ti.
- Desempenho e otimização não são o foco agora. Ficam para depois.

## 2026-12-30: fechamento da etapa 1

- O Arthur aprovou o estilo e, depois, congelou pessoalmente as doze peças, com a poltrona na versão final.
- Ele pediu três agentes no fechamento: `artista-tecnico`, `revisor` e `produtor`. O `diretor-de-arte` já tinha avaliado as peças durante a etapa. O defeito que ele barrou na poltrona foi corrigido, e quem aprovou a versão final foi o Arthur.

## 2026-12-30: música, com a especificação nova

- A decisão "a versão pessoal usa músicas existentes", abaixo, continua valendo sobre a seção 14.6.

## 2026-12-30: a poltrona pode ter até 15 mil triângulos

- Exceção ao limite de 8 mil do objeto comum, para eliminar as facetas. Vale só para ela.

## 2026-12-30: a companhia se chama Gray Coast Railway

- O nome substitui Companhia Férrea Meridional em todo o jogo.
- Os textos impressos da companhia, como a placa esmaltada, são em inglês.
- A `ESPECIFICACAO.md` nova já traz o nome.

## 2026-12-30: a versão pessoal usa músicas existentes

**Implementar na etapa 7.** Por enquanto é só registro: não há código nem `musicas.json`.

- Na versão pessoal, faixas existentes entram no lugar da composição própria da seção 14.6 da especificação.
- As escolhas ficam em `musicas/musicas.txt`. Os áudios ficam na mesma pasta, fora do Git.
- O jogo lê as faixas de `jogo/dados/musicas.json`, que liga cada momento a um arquivo. O Arthur troca uma faixa sem mexer no código.
- Se um arquivo faltar, o jogo segue sem música.
- O `.exe` para divulgação usa só faixas livres.

**A resolver na etapa 7:** `musicas/` fica fora de `jogo/`, e a Godot só empacota o que está em `jogo/`. O `.exe` precisa achar os áudios de outro jeito, como uma pasta ao lado dele.
