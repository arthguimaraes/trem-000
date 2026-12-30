# Progresso

**Etapa atual:** 0, ambiente. Critérios da seção 1.8 atendidos.

**Pronto:**
- O conector do Blender lê a cena e cria o cubo com chanfro. O script sem interface gera o mesmo arquivo, byte a byte.
- A Godot mostra o cubo: `capturas/etapa0/cubo.png`.
- Comandos de verificar, capturar e gerar modelos, anotados em `CLAUDE.md`.
- O hook `Stop` devolve o trabalho quando a verificação falha. Testado em uma sessão real do Claude Code.

**Falta decidir (Arthur):**
- A `ESPECIFICACAO.md` da pasta `trem-000/trem-000/` tem trechos que faltam na da raiz: alvo visual (6.1), texturas escaneadas (6.4 e 7.5), revisão da engine (8.1) e critério da etapa 2 (9). O `PROMPTS.md` conta com esses trechos. O resto da pasta é cópia igual.
- O computador tem uma RTX 5060, e a especificação cita a RTX 4060 Ti.

**Próximo passo:** resolver a especificação e seguir a mensagem da etapa 1 em `PROMPTS.md`. A pasta `arte/aprovados/` nasce com `ferramentas/aprovar.py`, na etapa 1.
