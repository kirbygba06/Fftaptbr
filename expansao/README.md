# Expansão para 32 MB (Fase 0)

> **Versão mais nova: `FFTA_ptBR_v5_32MB.bps` (Fase 4: classes novas com ID próprio, sem tirar nenhuma classe).** Mesma ROM de origem, mesmo jeito de aplicar. Detalhes em `fase4/README.md`; para o jogador, `fase4/NOTAS_FASE4.md` (classes novas) e `fase2/NOTAS_FASE2.md` (afinidades, habilidades e itens). A v4 (Fase 3) fica no repositório só como histórico: nela algumas classes saíam do jogo.

`FFTA_ptBR_v2_32MB.bps` é um patch único com a tradução PT-BR, o rebalance v1 e o v2, numa ROM expandida para 32 MB. As tabelas que vão crescer já estão na área nova. O jogo é o mesmo do v2: a Fase 0 só prepara o terreno.

## Como aplicar
- Ferramenta: Floating IPS (Flips) ou Rom Patcher JS, ambos leem BPS.
- ROM de origem: a europeia **limpa** (`AFXP`, "Final Fantasy Tactics Advance (Europe) (En,Fr,De,Es,It)"), 16 MB, CRC32 `BA5DE047`. O BPS confere o CRC e recusa outra ROM. A americana (`AFXE`) não serve: é outra versão, com os dados em outros endereços.
- A v5 aplica direto na ROM limpa. Os patches antigos (v2, v3 e v4) foram gerados sobre a base `BB37C277`, que é a ROM limpa com o IPS antigo de menus e status no slot italiano. Para usar um deles, aplique antes `reference/FFTA_ptBR_v2_menus_status_slot_italiano.ips` na ROM limpa; o CRC32 passa a ser `BB37C277`.
- Se a sua ROM for diferente (outra versão ou outro patch aplicado), use o caminho por IPS (`balance/final_v2/FFTA_ptBR_rebalance_v2.ips`), que continua de 16 MB.
- O save (`.sav`) é compatível com o v2 de 16 MB. Estados salvos do emulador também carregaram nos testes.
- **Renomeie o save para o nome da ROM nova.** O emulador procura o save com o mesmo nome da ROM e só a extensão trocada: para `FFTA_ptBR_v5.gba`, use `FFTA_ptBR_v5.sav`, na mesma pasta ou na pasta de saves do emulador. No RetroArch a extensão é `.srm`, na pasta de saves dele. Se já houver um save com esse nome, faça backup ou apague antes, senão o emulador abre o arquivo vazio.

## O que mudou na ROM
| Tabela | Antes | Agora | Ponteiros trocados |
|---|---|---|---|
| Habilidades | `0x710E04`, 347 registros | `0x1000000`, capacidade 1024 | 17 no código |
| Classes | `0x6E5464` (base − 0x34), 116 registros | `0x1008000`, capacidade 256 | 8 no código |
| Listas de habilidade por raça | 24 listas em `0x6DF534`–`0x6E0B6C` | `0x100C000`, 512 registros por lista | 24 na tabela `0x6DF4D4` |
| Área livre | — | `0x1030000`–`0x1FFFFFF` (~16 MB) | — |

As tabelas antigas continuam na ROM, intactas, mas nada aponta mais para elas.

Correção ao plano: a tabela de habilidades tem **347** registros, não 453. Os registros "347–452" que eu contava eram outra estrutura, que começa em `0x7133F8`. Havia só 3 IDs vazios. Por isso mover a tabela para a área de 32 MB virou parte da Fase 0: agora há 677 IDs livres.

## Como foi verificado
1. **Validador estático** (`tools/expand32.py`):
    - cópias idênticas;
    - todos os ponteiros novos no lugar;
    - nenhum valor no ROM inteiro apontando para as tabelas antigas.
2. **ROM envenenada:** a mesma ROM com as tabelas antigas sobrescritas por `0xEE`. Se algum ponteiro tivesse ficado para trás, o jogo leria lixo.
3. **Bateria do emulador** (`tools/emu/battery.py`): roda o mesmo roteiro na ROM de 16 MB e na nova e compara as capturas.
    - Menus, a partir do mapa-múndi: Grupo, status, Mudar Classe com prévia de 3 classes, conjuntos de habilidade e Info.
    - Batalha: Gelo do Montblanc na missão "Colher Ervas".

| ROM testada | Menus (pixels diferentes por tela) | Batalha (75º percentil) | Resultado |
|---|---|---|---|
| 32 MB (a do BPS) | 0 em todas as 11 telas | 595 | aprovada |
| 32 MB envenenada | 0 a 172 (cursor piscando, sprite parado) | 708 | aprovada |
| Controle negativo: habilidades apontando para a tabela envenenada | 0 a 172 | 35.196 | reprovada, como esperado |

Limites: tela estática abaixo de 600 px, batalha abaixo de 1.500 px. O controle negativo mostra que uma quebra real fica muito acima.

## Como gerar de novo
```
python3 tools/make_bps.py ROM_LIMPA.gba --envenenar
python3 tools/emu/battery.py ROM_16MB.gba expansao/_teste_envenenada.gba
```
A bateria usa o mGBA 0.10 extraído do AppImage (variável `MGBA_DIR`), Xvfb e python-xlib. Os estados salvos `game.ss2` (turno do Montblanc) e `game.ss3` (mapa-múndi) foram feitos a partir do save do jogador e não vão para o repositório.

## O que a Fase 0 ainda não cobre
- **Estados nos níveis 10, 25 e 45:** o save disponível está no início do jogo (Marche nível 3). Por isso a bateria usa 2 estados, não 4. Quando houver saves mais avançados, é só adicionar estados novos.
- **Itens:** ficam no lugar (`0x6E0BD0`). Os itens novos da Fase 2 reaproveitam IDs órfãos. Se faltar ID, a tabela segue o mesmo procedimento.
- **Gráfico com texto em inglês achado no teste:** a abertura ("It was a day like any other...") também é gráfico. Entra na lista de gráficos a traduzir.
