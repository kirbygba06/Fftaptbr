# Testes de emulador da Fase 2

Roteiros usados para validar a Fase 2 no mGBA (GDB em :2345 com `-g`, teclas por xtest). Os caminhos do mGBA e dos estados salvos apontam para a pasta de trabalho local (`MGBA_DIR`); os estados `game.ss2`/`game.ss3` vêm do save do jogador e não vão para o git.

| Roteiro | O que testa |
|---|---|
| `elempoke.py` | escreve os bytes de afinidade do alvo na RAM (`0x020033F0`) e mede o HP depois do Gelo do Montblanc |
| `freshaff.py` | lê a afinidade das unidades no começo de uma batalha nova (Planície Giza) |
| `recalc.py` | lê a afinidade das unidades do clã antes e depois de um roteiro de menus (troca de classe) |
| `nav2.py` | roda um roteiro de teclas, salva estados (`SAVEn`) e monta uma folha de capturas |
| `waitmenu.py` | espera o menu do Marche aparecer na batalha (comparação de imagem) e salva um estado ali |
| `castburst.py` | carrega um estado, usa uma habilidade e captura a animação em sequência |
