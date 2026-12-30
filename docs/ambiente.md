# Ambiente

Conferido em 30 de dezembro de 2026.

| Item | Versão | Caminho |
|---|---|---|
| Windows | 11 Pro 10.0.26200 | |
| Placa de vídeo | Radeon RX 7600, 8 GB, Adrenalin 26.12.1 (driver 32.0.32031.5009) | |
| Godot, sem .NET | 4.8.stable.official.6b1d9928d | `%LOCALAPPDATA%\Microsoft\WinGet\Links\godot.exe` |
| Blender | 5.3.1 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` |
| Conector do Blender Lab, servidor | 1.0.2 | `%USERPROFILE%\.local\bin\blender-mcp.exe` |
| Conector do Blender Lab, add-on | 1.0.3 | `%APPDATA%\Blender Foundation\Blender\5.3\extensions\lab_blender_org\mcp`, porta 9876 |
| uv | 0.14.0 | `%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe` |
| Python usado pelo `uv run` | 3.13.17 | gerenciado pelo uv |
| Git | 2.56.1 | `C:\Program Files\Git\cmd\git.exe` |
| Claude Code | 2.1.357 | `%USERPROFILE%\.local\bin\claude.exe` |

- A tabela descreve o PC em uso, com processador Ryzen 5 3500X, 24 GB de memória e tela de 1920 × 1080 a 60 Hz. A RX 7600 entrou em 30/12/2026, no lugar da RTX 3060 Ti. A Godot a usa com Vulkan 1.4.367.
- A placa de referência continua a RTX 4060 Ti, do PC de casa do Arthur. As metas são as mesmas nas duas. O desempenho é medido aqui e depois repetido lá: veja `docs/desempenho.md`.
- Ao mudar de PC, confira a placa, as versões e os caminhos desta tabela.
- A verificação falha se a Godot não for a 4.8 estável.
- O caminho do Blender está em `ferramentas/programas.py`. Se o Blender for atualizado, mude ali e aqui.
- O `.glb` gerado muda de uma versão do Blender para outra. Depois de atualizar, rode `gerar_modelos.py` e confira os modelos.

## Hook Stop

Fica em `.claude/settings.json` e roda `ferramentas/verificar.py --hook` quando o Claude Code vai encerrar. Se algo falha, ou se a própria verificação quebra, o erro volta para ele corrigir. Se continuar falhando na parada seguinte, ele pode parar, e o Arthur recebe o aviso.
