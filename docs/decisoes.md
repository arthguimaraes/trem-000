# Decisões

Decisões do Arthur que mudam ou completam a especificação. A mais nova vale sobre a mais antiga.

## 2026-12-30: a companhia se chama Gray Coast Railway

- O nome substitui Companhia Férrea Meridional em todo o jogo.
- Os textos impressos da companhia, como a placa esmaltada, são em inglês.
- A `ESPECIFICACAO.md` ainda traz o nome antigo. O Arthur vai trocar o arquivo.

## 2026-12-30: a versão pessoal usa músicas existentes

**Implementar na etapa 7.** Por enquanto é só registro: não há código nem `musicas.json`.

- Na versão pessoal, faixas existentes entram no lugar da composição própria da seção 14.6. Essa seção é da especificação nova, que ainda não está no projeto.
- As escolhas ficam em `musicas/musicas.txt`. Os áudios ficam na mesma pasta, fora do Git.
- O jogo lê as faixas de `jogo/dados/musicas.json`, que liga cada momento a um arquivo. O Arthur troca uma faixa sem mexer no código.
- Se um arquivo faltar, o jogo segue sem música.
- O `.exe` para divulgação usa só faixas livres.

**A resolver na etapa 7:** `musicas/` fica fora de `jogo/`, e a Godot só empacota o que está em `jogo/`. O `.exe` precisa achar os áudios de outro jeito, como uma pasta ao lado dele.
