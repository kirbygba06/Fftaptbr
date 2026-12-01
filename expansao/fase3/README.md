# Fase 3: classes novas (v4)

> **Substituída pela v5 (`../fase4/README.md`).** Na v5 nenhuma classe sai do jogo: as classes novas ganham IDs próprios.

`../FFTA_ptBR_v4_32MB.bps` é o v3 (Fase 2) com 4 classes novas: Cavaleiro Negro, Sacerdote Mog, Mago Verde e Lâmina Arcana. Aplica na mesma ROM limpa (EU, 16 MB, CRC32 `BB37C277`); o resultado tem CRC32 `7533AD9F`.

`../FFTA_ptBR_v4_32MB_com_erudito.bps` traz também o Erudito (Nu Mou), com resultado de CRC32 `B682C710`. Ele ocupa a vaga do Ilusionista Nu Mou, e então o Ilusionista sai do jogo. O plano aprovado na Fase 1 dizia que o Ilusionista continuaria no Nu Mou, mas o mesmo plano pôs o Erudito nessa vaga, uma contradição minha. Por isso o padrão é sem o Erudito, e a escolha é sua.

- Para o jogador: `NOTAS_FASE3.md` (ou `NOTAS_FASE3_com_erudito.md`).
- Mudanças byte a byte: `mudancas.csv` e `mudancas_com_erudito.csv`.
- Simulador: `simulador.md`.

## Como uma classe nova entra (plano B, só dados)

Cada classe ocupa o slot de uma classe repetida entre raças e herda dele três coisas:

- o ID;
- a faixa de habilidades na lista da raça;
- o custo de AP de cada posição.

Recebe:

| O quê | Onde |
|---|---|
| Nome | tabela de nomes, índices livres 91, 81, 82 e 123 (o 17 com o Erudito), via tradução (`FFTA_F3`) |
| Descrição de classe | banco `0x540368`, índice = nome − 1, via tradução |
| Atributos | copiados da classe base (Paladino, Esgrimista; os demais mantêm os do slot), com ajustes |
| Sprite, retrato e paleta | sprite e retrato copiados da classe base (+0x07 a +0x0F); paleta própria |
| Equipamento | índice (+0x2D) da classe base |
| Afinidade | regra da Fase 2 |
| Requisito | entrada nova na tabela de requisitos movida |
| Conjunto de comando | entrada nova (tabela movida) com nome e descrição |
| Habilidades | 8 ou 9 de ação, com IDs novos, nomes e descrições próprios |

Os itens que ensinavam o slot antigo passam a ensinar as habilidades novas sozinhos, porque apontam para (classe, posição). As reações, os suportes e o combo do slot continuam os mesmos.

## O que esta fase descobriu e resolveu

- **Tabela de conjuntos de comando.**
  - Está em `0x6E6DBC`: 74 entradas de 4 B (nome, 0, id da descrição u16), com 11 ponteiros. Foi movida para `0x1044000`, com capacidade para 256.
  - O nome do conjunto é lido como 1 byte. O índice 0x304 aparecia como a entrada 4, "Opções". Por isso nomes novos precisam de índice de menu abaixo de 256.
  - Foram liberados o 191 (Mirar: Pernas, que nenhuma classe usa mais) e os índices 179, 180 e 181. Os nomes de habilidade que estavam neles foram movidos para os índices 1500–1502, porque nas listas de raça o nome é de 16 bits.
- **O conjunto principal e a afinidade ficam gravados na unidade** e são recalculados na troca de classe. Testado com a Jeanne: ela era Arqueira e virou Lâmina Arcana com o comando "Mirar"; trocou para Esgrimista e voltou, e passou a ter "Arte Arcana".
- **Paleta:**
  - Vale só o índice baixo do byte.
  - A cor da unidade é a paleta da classe mais a variação da unidade: 0 a 2 nos recrutas, 3 nos personagens da história (o Marche).
  - Paletas válidas por sprite: Paladino 0–6; Sábio, Animista e Maga Branca Viera 0–5; Esgrimista 0–2. As demais aparecem como fantasma.
  - Escolhas:
    - Cav. Negro: base 3, com as variações cinza, roxa e oliva; o Marche fica vermelho.
    - Sacerdote Mog, Mago Verde e Erudito: base 2.
    - Lâmina Arcana: paleta do Esgrimista.
- **Banco de descrições de classe:** a última entrada (122) era lida até o banco seguinte. A correção vale só para esse banco, e a tradução sem a Fase 3 continua idêntica byte a byte.

## Como foi verificado no mGBA (save do jogador)

Usei uma ROM só de teste, sem os requisitos das classes novas. Nela a Barong ensina as habilidades do Cav. Negro.

1. **Mudar Classe:**
    - o Marche vê "Cav. Negro";
    - o Montblanc vê "Sacerdote Mog";
    - a Jeanne vê "Mago Verde" e virou "Lâmina Arcana";
    - no padrão, o Sigmund continua vendo "Ilusionista"; na versão com Erudito, vê "Erudito".
    - Cada classe aparece com sprite e paleta próprios na prévia.
2. **Troca de classe:**
    - o Marche virou Cav. Negro e a armadura ficou vermelha (variação 3 sobre a base 3);
    - a Espada Curta saiu do equipamento;
    - ele equipou a Barong (ATK 143);
    - a lista "Trevas" mostrou as 8 habilidades, com AP e descrições.
3. **Batalha (Planície Giza):**
    - o menu Ação mostra "Trevas", com a ajuda "Técnicas sombrias do Cavaleiro Negro.";
    - o Pacto Sombrio mostrou o banner, as duas animações (Reforço e o segundo efeito) e o ícone de status.
    - O sprite de batalha do Marche não muda com a classe, e isso também acontece com classes originais (Ladrão), porque ele é personagem da história.
4. **Bateria de regressão (v3 contra v4):**
    - menus de 0 a 172 px: o ícone da Jeanne no Grupo mudou e o cursor pisca;
    - batalha com 712 px no 75º percentil.
    - Aprovada.

## Simulador

Base v3 contra v3 + Fase 3 (padrão, sem o Erudito), nos níveis 10, 25 e 45:

| Métrica | v3 | v4 |
|---|---|---|
| Desvio entre classes, pp (10/25/45) | 8,1 / 7,4 / 6,8 | 8,6 / 7,1 / 6,7 |
| Classes dentro de ±5 pp em 2 de 3 níveis | 20 de 42 | 20 de 42 |

| Classe nova | Efeito no time (pp), níveis 10 / 25 / 45 |
|---|---|
| Cav. Negro | +6,4 / +2,5 / −7,4 |
| Sacerdote Mog | −2,8 / +1,6 / +7,6 |
| Mago Verde | −10,3 / +0,1 / −3,1 |
| Lâmina Arcana | (não aparece no 10) / −3,6 / +7,2 |
| Erudito (opcional, rodada separada) | (não aparece no 10) / +3,9 / +0,9 |

Ajustes feitos depois das rodadas:

- **Mago Verde** (estava entre −12 e −19):
  - ganhou Cura Verde, Pressa e Reviver no lugar de Blindar, Anular e Peçonha;
  - Fortalecer e Debilitar passaram a valer na área;
  - a cura foi para a posição mais barata;
  - passou a temer Vento em vez de Fogo.
- **Cav. Negro:** Devorar Mana (nunca usada) virou Golpe Brutal; Aura Negra subiu de poder 22 para 28; crescimento de ATK +0,8.
- **Sacerdote Mog:** perdeu o bônus de HP.

Limitações do simulador:

- Não modela o recuo do Sacrifício nem a recuperação de MP do Restaurar.
- Valoriza pouco buffs e debuffs de um alvo.
- O Assassino subiu (−6,4 → +4,6 no nível 25) porque a Atiradora, que é requisito dele, passou a exigir o Esgrimista. O simulador conta o caminho de requisitos, então o efeito é de progressão, não de poder.

## O que falta
- **Etiqueta de classe** ao lado das habilidades (ex.: "ILU"): é gráfico ligado ao slot e precisa de edição de gráfico.
- **Trapaceiro (Bangaa):** precisa de ID novo, ou seja, ASM na Fase 4. O Erudito também iria para a Fase 4, com ID novo, se você quiser ter Erudito e Ilusionista ao mesmo tempo.
- **Itens próprios das classes novas:** fora desta fase. As classes usam os itens que ensinavam o slot antigo.
- **Cav. Negro no nível 45** e **Lâmina Arcana no 45** estão no limite da faixa. Pedem confirmação no jogo.

## Como gerar de novo
```
python3 tools/make_fase3.py ROM_LIMPA.gba --rom saida_v4.gba [--com-erudito]
python3 tools/fase3_notes.py saida_v4.gba [--com-erudito] > expansao/fase3/NOTAS_FASE3.md
cd balance && python3 exp14_fase3.py base && python3 exp14_fase3.py f3 && python3 rep_fase3.py exp3_team_f3_base.json exp3_team_f3_f3.json
python3 tools/emu/battery.py ROM_V3.gba saida_v4.gba
```
