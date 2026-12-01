# Fase 4: classes novas com ID próprio (v5)

`../FFTA_ptBR_v5_32MB.bps` é o v3 (Fase 2) com 6 classes novas, **sem tirar nenhuma classe do jogo**. Aplica direto na ROM europeia limpa (16 MB, CRC32 `BA5DE047`); o resultado tem CRC32 `50FAB54A`. As versões anteriores pediam a base `BB37C277`, que é a ROM limpa com o IPS antigo do slot italiano (`reference/`). Substitui a v4.

A v4 (Fase 3) punha cada classe nova no lugar de uma classe repetida entre raças, e algumas saíam do jogo. A v5 desfaz isso:

- o Ilusionista (Humano e Nu Mou), a Maga Branca e a Arqueira da Viera e o Mago Temporal do Moogle voltam como no original;
- a Atiradora volta a exigir habilidades de Arqueira;
- as classes novas ganham IDs próprios (índices 116 a 121 na tabela de classes), com ganchos em código (ASM).

Arquivos:
- Para o jogador: `NOTAS_FASE4.md`.
- Mudanças byte a byte: `mudancas.csv`.
- Simulador: `simulador.md`.

| Classe | Raça | Requisito | Habilidades |
|---|---|---|---|
| Cavaleiro Negro | Humano | Soldado x2 + Mago Negro x2 | 6 |
| Erudito | Nu Mou | Mago Branco x3 + Mago Negro x3 | 9 |
| Sacerdote Mog | Moogle | Animista x2 | 8 |
| Mago Verde | Viera | nenhum | 9 |
| Lâmina Arcana | Viera | Esgrimista x2 | 8 |
| Trapaceiro (novo) | Bangaa | Guerreiro x2 | 8 |

## Como uma classe nova entra

| O quê | Onde |
|---|---|
| Registro da classe | índice novo (116+) na tabela de classes movida (`0x1008000`): cópia da classe base, com nome, paleta, atributos, equipamento, afinidade, conjunto e requisito próprios |
| Habilidades | posições novas no fim da lista da raça, com IDs de habilidade novos |
| Itens que ensinam | um par (classe, posição) acrescentado na entrada de ensino de uma arma que a classe usa e que esteja à venda. As habilidades vão da arma mais barata à mais cara, e o mesmo item não se repete na classe |
| Conjunto de comando | entrada nova na tabela de conjuntos movida (Fase 3), com nome num índice de menu abaixo de 256 |
| Nome e descrição | tabela de nomes (91, 79, 81, 82, 123, 80) e banco `0x540368`, via tradução (`FFTA_F4`) |

## Reação e suporte (Fase 4.1)

Cada classe nova fora do Humano ensina uma reação e um suporte, em 2 posições logo depois do kit, com item próprio e 300 AP:

| Classe | Reação | Suporte |
|---|---|---|
| Erudito | Auto-Regen | Concentrar |
| Sacerdote Mog | Absorver MP | Meio MP |
| Mago Verde | Apressar Final | Imunidade |
| Lâmina Arcana | Contra Ataque | Mão Dupla |
| Trapaceiro | Pegar | Concentrar |

A entrada (nome, descrição, ID, tipo e AP) é copiada inteira de uma raça que já tem a habilidade e só vai para uma raça que ainda não a tem. O jogo reaproveita reação e suporte entre raças, mas nunca repete a mesma habilidade duas vezes na lista de uma raça, e o gerador recusa isso. O Cavaleiro Negro fica sem: o Humano não tem posição livre.

As posições das classes novas fora do Humano agora são calculadas: cada classe começa na primeira posição livre da raça.

## Mecânicas de motor (Fase 4.2, `tools/motor.py`)

São do plano de expansão (D1–D4 entraram na Fase 2; A1–A6 são de motor). Cada uma confere os bytes originais antes de gravar e pode ser desligada em `ATIVAS`.

| # | Mecânica | Como | Verificado |
|---|---|---|---|
| A1 | Duração de status por tabela. Por enquanto, só o Encanto: 3 → 2 turnos | Os 15 contadores de duração ficam em `unidade + 0xD8 + (status − 0x13)`. Cada status com duração tem um bloco na rotina que aplica status (`0x08135D60`–`0x08137390`), que grava o contador com `movs r1,#N`. A tabela `DURACAO` troca esse N | No mGBA, numa ROM de teste, com o Cupido posto no lugar do Golpe Sombrio: a aplicação do Encanto chamou `0x08135A4C` com status `0x1D`, e o setter do contador +0xE2 recebeu 2 |
| A3 | Dragonheart uma vez por batalha | O caso 12 do despachante de reações pergunta "o alvo já tem Auto-Vida?" (`0x08132606`). O gancho consulta uma tabela de unidades que já usaram, em EWRAM `0x0203FFC0`, área que fica zerada. Só anota a unidade quando o golpe é executado: a tela de previsão de acerto faz a mesma pergunta, e a diferença está no endereço de retorno salvo na pilha. A tabela é zerada na rotina que cria os inimigos da batalha (`0x081291F8`, gancho em `0x081291FA`), que roda uma vez por batalha. O reset de status (`0x0809A9B4`) não serve: ele roda no KO, e o Dragonheart voltaria a valer a cada morte | Lógica: `tools/emu/testes_fase4/a3_unicorn.py`, 10 casos, todos passam. No mGBA: lixo escrito na tabela, e a entrada na batalha a zerou (o gancho rodou 1 vez). Bateria v4 contra v5 aprovada (batalha com 284 px) |
| A6 | Combo: (10 + 4×JP)/10 → (10 + 2×JP)/10 | `0x08134122`: `lsls r0,r0,#2` → `#1` (1 halfword) | Desmontagem; o simulador não modela Combo |

O simulador com o Encanto mais curto (4 → 3 na escala dele) só mostrou diferenças do tamanho do ruído entre rodadas.

Ainda faltam:

- **A3 no jogo:** um teste com a mesma unidade levando dois golpes. A tabela fica só na RAM: ao retomar uma batalha suspensa, o Dragonheart volta a valer.
- **A4 (Doublecast custa o dobro de MP), A2 (precisão de status por habilidade) e A5 (ataque em pinça):** ainda não comecei.

## Ganchos em código (`tools/asm_hooks.py`)

O jogo fixa as classes por raça em faixas de índice (2–12, 13–19, 20–27, 28–35, 36–43). Os ganchos ensinam o jogo a enxergar os índices novos:

| Gancho | Onde | O que faz |
|---|---|---|
| H1 | entrada de `0x080CC37C` (lista do Mudar Classe) | roda a função original e acrescenta as classes novas da raça cujo requisito a unidade cumpre, com o bit `0x80` ("pode escolher") |
| H2 | `0x080CCA58` (conjunto → classe) | se o conjunto não está na faixa da raça, procura nas classes novas |
| P1 | `0x080CCE82` | a busca posição → classe vai até o índice `0x7F` (antes `0x73`) |
| P2 | `0x080CC8C4` e `0x080CC92E` | a lista de conjuntos secundários percorre as posições até 147. Antes parava no tamanho da lista da raça gravado na unidade quando ela entrou no clã |
| P3 | `0x080D0AA6` e `0x080D0B20` (função `0x080D0A0C`) | as listas de reação e suporte do "Escolher Habil." também percorrem até 147; tinham o mesmo limite do P2 |
| AP | 25 pontos do código | posições virtuais (abaixo) |

### Posições virtuais (o limite do save)

Cada unidade guarda 1 byte de AP por posição da lista da raça, em `+0x40..+0xCF` do registro (posições 0 a 143). De `+0xD0` em diante ficam outros campos:

- `+0xD0`: um campo de batalha;
- `+0xD8..+0xE6`: contadores de status, com leitura e gravação próprias no código;
- `+0xE8..+0xEF`: bits de status;
- `+0xF1..+0xF6`: estatísticas da unidade.

A lista do Humano já ocupa as posições 1 a 141, e não há byte livre no registro nem na parte da RAM que vai para o save. As posições 144 a 147 são, então, **virtuais**:

- a lista da raça tem as entradas, com custo de AP e habilidade;
- os itens ensinam a posição virtual;
- o AP fica guardado numa posição física que nenhuma classe de clã usa:

| Virtual | Física | Por que está livre |
|---|---|---|
| 144 | 0 | buraco de todas as listas (custo 0, nunca ganha AP) |
| 145 | 103 | entrada inativa na faixa do Mago Azul |
| 146 | 104 | entrada inativa na faixa do Mago Azul |
| 147 | 141 | classe 77 ("Oficial"), só de NPC; nenhum item ensina |

Todo ponto do código que monta o endereço `unidade + 0x40 + posição` (25 lugares, achados por varredura do código e confirmados no emulador) virou um `BL` para um stub. O stub troca a posição virtual pela física e repete as instruções originais. Detalhes:

- O `BL` do Thumb-1 só alcança ±4 MB e a área nova fica a 16 MB. Por isso os 25 pontos fazem `BL` para um veneer de 16 bytes em `0x370D68`, um trecho de 256 bytes de `0xFF` sem nenhuma referência. O veneer salta para um despachante, que acha o stub de cada ponto pelo endereço de retorno.
- O teste "tem AP em alguma posição da faixa" (`0x080801E8`) ignora as físicas 103, 104 e 141. Sem isso, um Mago Azul que já foi Cavaleiro Negro poderia ver o comando de Magia Azul aceso sem ter magia nenhuma.
- O par de ensino que dava AP à posição 103 (entrada 365, classe 11) saiu: era de uma entrada inativa.
- Ficaram de fora 2 pontos com posição fixa, sempre abaixo de 144: `0x080CDC86` e `0x080D1096`.

O Cavaleiro Negro tem 6 habilidades: 142 e 143 físicas e 144 a 147 virtuais. Terror e Golpe Brutal ficaram de fora. As outras raças têm de 51 a 69 posições livres e não precisam disso.

## Como foi verificado no mGBA

Usei uma ROM só de teste, com os requisitos das classes novas zerados, e o save do jogador.

1. **Mudar Classe:** as classes novas aparecem por raça, e as originais estão de volta (Ilusionista, Arqueira etc.). A troca para a classe nova funciona: o x só é aceito com o bit `0x80`.
2. **Loja:** o Info mostra as habilidades novas.
3. **Batalha, Cavaleiro Negro com a Barong:**
    - o menu Ação mostra "Trevas", com a ajuda certa;
    - a lista mostra só o Golpe Sombrio.
    - Antes da correção das posições virtuais, aparecia também a Aura Negra: a posição 144 caía no campo `+0xD0`, que vale 1000 em batalha.
4. **Posições virtuais:** gravei na RAM as físicas 0 e 141 como dominadas e a 103 com AP parcial.
    - A lista de batalha mostrou Golpe Sombrio, Aura Negra (144 → 0) e Muralha Negra (147 → 141).
    - A Lâmina Maldita (145 → 103), ainda sem o AP necessário, ficou de fora, como deve.
5. **Conjuntos secundários:** a lista do "Escolher Habil." continua certa com o laço até 147.
   As listas de reação e suporte também: com as posições do Sacerdote Mog marcadas como dominadas na RAM, o Montblanc equipou Absorver MP e Meio MP. As listas do Marche no save zerado saem iguais às da v4. Vigiando o byte +0x34 da unidade em menus, loja, Mudar Classe e batalha, não sobrou outro laço preso a ele.
6. **Requisito real (ROM do BPS, save do jogo zerado):** o Caines (Nu Mou, Mago Branco x7 e Mago Negro x5) vê o Erudito e também o Ilusionista. O Marche, sem nenhuma habilidade de Mago Negro, não vê o Cavaleiro Negro, como deve.
7. **Testes no unicorn** (a CPU executa o código da própria ROM):
    - `tools/emu/testes_fase4/stubs_unicorn.py` compara cada um dos 25 stubs com as instruções originais rodando com a posição já física, em 10 posições por ponto, de 1 a 150: 0 falhas. Os registros r4–r12 e o sp ficam intactos.
    - A função do jogo que marca uma habilidade como aprendida (`0x080D0F98`) gravou a 146 no byte 104 e a 147 no byte 141. A função que testa "aprendida" (`0x080D0FB4`) leu de volta as posições virtuais.
8. **Bateria de regressão (v4 contra v5):** aprovada.
   Na Fase 4.1, a primeira rodada reprovou só porque o último x da batalha não foi registrado (a v5 parou na confirmação "Executar"). A segunda rodada passou: menus de 0 a 414 px, batalha com 669 px.
    - Menus: 0 a 308 px.
    - Batalha: 567 px no 75º percentil.
    - As diferenças vêm das classes que a v4 trocava. Na v5 a Jeanne volta a ser Arqueira, por exemplo.

## Simulador

Veja `simulador.md`.

## O que falta

- **Ganho de AP no fim da batalha** para as posições virtuais: o stub desse ponto (`0x0804AF20`) passou no teste diferencial, mas ainda não terminei uma batalha com o Cavaleiro Negro para ver o AP subir no jogo.
- **Mago Verde fraco no simulador (nível 25):** a reação e o suporte não mudam o nível 25, porque custam 300 AP e o simulador não modela reações (veja `simulador.md`).
- **Saves com AP antigo na posição 103:** quem tinha AP nela (só pelo item da entrada de ensino 365, numa unidade da classe 11) começa a Lâmina Maldita do Cavaleiro Negro com esse AP.
- **Etiqueta de classe** ao lado das habilidades novas no Info da loja: mostra "EXPERT". É gráfico.
- **Mecânicas novas em ASM** (fila do plano A da Fase 4): começam depois desta correção.

## Como gerar de novo
```
python3 tools/make_fase4.py ROM_LIMPA.gba --rom saida_v5.gba      # ROM limpa BA5DE047 (o script aplica o IPS do slot italiano)
python3 tools/fase4_notes.py saida_v5.gba > expansao/fase4/NOTAS_FASE4.md
cd balance && python3 exp15_fase4.py base && python3 exp15_fase4.py f4 && python3 rep_fase4.py exp3_team_f4_base.json exp3_team_f4_f4.json ../expansao/fase4/simulador.md
python3 tools/emu/battery.py ROM_V4.gba saida_v5.gba
```
