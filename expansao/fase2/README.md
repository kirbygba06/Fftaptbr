# Fase 2: conteúdo por dados (v3)

`../FFTA_ptBR_v3_32MB.bps` é o v2 de 32 MB da Fase 0 mais a Fase 2. Aplica na mesma ROM limpa (EU, 16 MB, CRC32 `BB37C277`). O resultado tem CRC32 `FC625D1B`.

- O que muda para quem joga: `NOTAS_FASE2.md`.
- Todas as mudanças byte a byte: `mudancas.csv`.
- Simulador: `simulador.md`.

## O que entrou

| Módulo | O que faz |
|---|---|
| Afinidades (D1) | 37 classes temem um elemento (dano x1,5) e resistem a outro (x0,5) |
| Requisitos (D4) | Paladino pede 1 habilidade de Soldado (eram 2); Defensor, 1 de Guerreiro (eram 2) |
| Habilidades novas | 5 com ID, nome e descrição próprios: Quebra-Guarda e Grito de Guerra (Soldado), Golpe Sujo (Ladrão Humano e Moogle), Desafio (Defensor), Flecha Lenta (Arqueiro Humano) |
| Habilidades alteradas | Tiro Cegante com área; Espada de Gelo + Lento; Espada Raio + atraso; Espada de Fogo com poder x1,10 (o trio do Mago Negro, agora no Gladiador) |
| Classes | Ladrão (Humano e Moogle) com Movimento 5; Bispo com Movimento 4; crescimento de ATK e DEF do Paladino +0,4 por nível |
| Itens (D2, D3) | 16 itens refeitos ou postos à venda: contra-jogo (Pare/Lento, Petrificar, Sono/Destino, Silêncio) no estágio 2 da loja; Bastões de Chama, Thor e Frio; armas vampíricas; Cajado Bênção que cura; mantos de afinidade; mobilidade |

## Infraestrutura nova (serve para a Fase 3)

- **Nomes de habilidade novos.** A tabela de menus (`0x720D40`, 767 entradas) foi movida para `0x1030000`, com capacidade para 2048. Ela tem 7 ponteiros: 2 no código, 4 em estruturas de janela e 1 na tabela de idiomas `0x397DBC`. Uma habilidade nova usa nome de índice 767 em diante.
- **Descrições novas.**
  - O jogo acha cada texto por uma tabela de faixas (`0x37140C`): cada entrada liga um intervalo de ids a um banco. O laço em `0x0801ABC0` percorre 11 entradas, e só 10 estavam em uso.
  - Na 11ª entrada liguei os ids 1616+ ao banco 17 (descrições de habilidade), a partir do índice 373.
  - O banco 17 foi recopiado para `0x1033000` com as entradas novas no fim. Usa 34 KB de 64.
  - Nenhuma instrução do jogo foi alterada.
- **Requisitos.** A tabela (`0x6E6BF4`, 20 entradas, 2 ponteiros) foi movida para `0x1032000`, com capacidade para 256. Requisitos novos não mexem nos que outras classes compartilham.
- **Habilidades com ID novo.** Começam em 347, na tabela movida na Fase 0. Cada uma entra na lista da raça na posição de uma habilidade fraca da classe. Assim, o item que ensinava a antiga passa a ensinar a nova, com o mesmo AP. A antiga continua existindo para as outras classes: por exemplo, o Guerreiro segue com Quebra Poder e Quebra Mente.

## Como foi verificado

### No emulador (mGBA, save do jogador)

1. **Valores de afinidade.** Escrevi os bytes de afinidade do alvo direto na RAM e lancei o Gelo do Montblanc (12 de dano no normal):

    | Valor | Efeito | Medido |
    |---|---|---|
    | 0 | fraco | 19 de dano (x1,5) |
    | 1 | normal | 12 |
    | 2 | nulo | 0 |
    | 3 | absorve | cura |
    | 4 | metade | 6 |
    | 5–7 | agem como normal | — |

2. **Quando a afinidade vale.** Ela fica gravada na unidade (dados do save), e o jogo a recalcula quando a unidade muda de classe.
    - Testado: o Marche virou Ladrão e ficou com metade em Vento e fraco a Terra (e Movimento 5).
    - Numa batalha nova sem trocar de classe, ele continuou com afinidade normal.
    - Unidades antigas só ganham a afinidade ao trocar de classe; recrutas novos já vêm com ela.
3. **Nome novo.** Na loja de Cyril, o Info da Barong mostra "Quebra-Guarda" para o Soldado e AP 200.
4. **Descrição e uso em batalha**, numa ROM só de teste em que a Espada Curta ensina as duas habilidades novas do Soldado:
    - "Quebra-Guarda" e "Grito de Guerra" aparecem na lista de habilidades.
    - Com Select, a ajuda mostra as descrições novas.
    - Em batalha, o Grito de Guerra custou 12 MP, mostrou a animação e deu Reforço ao Marche e ao Montblanc.
5. **Bateria de regressão** (v2 de 32 MB contra v3): menus 0 px em todas as telas (40 px no cursor piscando); batalha 501 px no 75º percentil. Aprovada (limite 1.500).

### No simulador

Base v2 contra v2 + Fase 2, nos níveis 10, 25 e 45; 22.000 batalhas 5x5 por lado. O simulador agora modela elemento por habilidade e afinidade por classe.

| Métrica | v2 | Fase 2 |
|---|---|---|
| Desvio entre classes, pp (10/25/45) | 9,3 / 8,4 / 6,5 | 8,1 / 7,4 / 6,8 |
| Classes dentro de ±5 pp em 2 de 3 níveis | 21 de 42 | 20 de 42 (a diferença está dentro do erro de ~3 pp) |
| Paladino (10/25/45) | −19,6 / −15,0 / −6,8 | −9,2 / −2,5 / −7,7 |
| Gladiador | −2,0 / −0,6 / +2,9 | −0,2 / +6,2 / +3,2 |
| Dragoon (estava alto) | +10,7 / +7,8 / +1,9 | +5,2 / +2,2 / −2,5 |

Uso das novas (escolhida quando disponível, melhor nível):

| Habilidade | Uso |
|---|---|
| Flecha Lenta | 60% |
| Grito de Guerra | 46% |
| Espada de Gelo | 48% |
| Tiro Cegante | 39% |
| Golpe Sujo | 32% |
| Quebra-Guarda | 22% |
| Desafio | 0% |

O Desafio fica registrado como situacional: o simulador não modela a Fúria como provocação (a unidade enfurecida ataca o mais próximo, que é o Defensor).

Foram duas rodadas de ajuste das afinidades. Na primeira, temas sem regra derrubaram Soldado, Esgrimista, Atiradora e Metamorfo. A regra final: classes fracas temem elementos raros nos kits (Vento, Água) e resistem a comuns; classes do topo temem um comum.

## O que ainda não está bom
- **Soldado no nível 45** (−12,8): as habilidades novas ajudam até o 25. No 45, a IA prefere Roubar Gil e Quebra Velocidade. Pede mais uma ferramenta de fim de jogo.
- **Ladrão Humano** continua em −14. O simulador não modela roubos, então o julgamento final é no jogo.
- **Curandeiros no nível 45** (+15): afinidade não mexe nisso. A força deles vem de Curaga e Vida.
- **Gadgets do Engenhoqueiro.** Seguem por sorteio. Trocar o alvo "Gadget" por "Default" com área infinita afetaria os dois lados, então isso fica para o ASM.
- **Itens com ID novo:** nenhum nesta fase. Os 16 itens são existentes, refeitos ou postos à venda. Itens novos exigem mover a tabela de itens e a de nomes, o que entra na Fase 3 com as classes novas.
- **Estágios 2 e 3 da loja:** não deu para ver no emulador, porque o save está no começo do jogo. A máscara já foi validada na Fase 1 (Brinco de Rubi).

## Como gerar de novo
```
python3 tools/make_fase2.py ROM_LIMPA.gba --rom saida_v3.gba          # BPS, mudancas.csv, verificacao.json
python3 tools/make_fase2.py ROM_LIMPA.gba --sem afinidades            # reversão por módulo (gera um BPS separado)
python3 tools/fase2_notes.py ROM_V2_32MB.gba saida_v3.gba > expansao/fase2/NOTAS_FASE2.md
cd balance && python3 exp13_fase2.py base && python3 exp13_fase2.py f2 && python3 rep_fase2.py exp3_team_f2_base.json exp3_team_f2_f2.json
python3 tools/emu/battery.py ROM_V2_32MB.gba saida_v3.gba
```
