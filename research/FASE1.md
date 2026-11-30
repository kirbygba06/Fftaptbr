# Fase 1 — Pesquisa (concluída)

Cada estrutura que as classes e os itens novos precisam foi mapeada e testada no emulador (ROM de 32 MB da Fase 0, save do jogador). Endereços da ROM EU "AFXP"; "índice" = posição na tabela de classes a partir de `base − 0x34` (ID + 1).

## Resultados
| Pergunta | Resposta | Como foi provado |
|---|---|---|
| Como o menu Mudar Classe monta a lista? | Percorre os índices 43 → 2 (`movs r1,#0x2B` em `0x080CC3CC`) e mostra as classes cuja raça (+0x04) é a da unidade e cujo requisito está cumprido. Lista dinâmica, em ordem de ID | Guerreiro (Bangaa) com raça trocada para Humano apareceu na lista do Marche; uma classe nova com ID 116 não apareceu; watchpoint de leitura no byte de raça parou em `0x080CBFE0`, chamado do laço em `0x080CC3CC` |
| Uma classe nova pode ter ID próprio (plano A)? | Sim, mas exige ASM: o limite 43 aparece em 4 laços (`0x0642BC`, `0x0CC3CC`, `0x0CCA26`, `0x0D0E38`). Há laços sobre as 115/116 classes (`0x0CC9DA`, `0x0D0DDE`) e um bloco de 0x74 = 116 bytes (`0x088C4E`), provavelmente 1 byte por classe na RAM ou no save | Desmontagem dos chamadores de `0x080CBEC8` (leitor de campo de classe) |
| Que campo é o sprite? | +0x07 (u16), índice global de sprite. Catálogo: `catalogo_sprites.png` (00–0A Humano, 0B–11 Bangaa, 12–19 Nu Mou, 1A–21 Viera, 22–29 Moogle, 2A monstro, 2B+ personagens da história) | Cada índice desenhado na prévia de Mudar Classe; mudar +0x09 ou +0x0D/+0x0F não altera a prévia |
| Dá para recolorir? | Sim: o nibble baixo de +0x0B escolhe a paleta (0 ciano, 1 rosa, 2 bege no sprite testado) | 6 valores testados na prévia |
| Tabela de equipamento | `0x6E0B44`: u32 por índice (+0x2D da classe), 35 entradas; bit *b* = tipo de item *b*+1 (1 espada … 19 arma de fogo, 20 escudo … 29 acessório). 3 ponteiros no código (`0xCE688`, `0xCEED0`, `0xCF024`) | Busca por base que acerta a arma-assinatura de 19/19 classes; decodificação confere com o jogo (Paladino: espada de cavaleiro + espadão) |
| Como itens ensinam habilidades | +0x1D do item = índice (1–224) em `0x6E3AD0`: 20 B por entrada = contagem, 0, e até 9 pares (índice da classe, posição na lista de habilidades da raça). 12 ponteiros | Espada Curta = (Soldado, 1) + (Guerreiro, 1) = Socorro para os dois |
| O que põe um item à venda e quando | +0x0C do item = máscara dos estágios da loja: 0x10 estágio 1, 0x20 estágio 2, 0x40 estágio 3 (0x80 consumíveis); nibble baixo = categoria. Precisa de preço (+0x04) | Brinco de Rubi (nunca vendido) com máscara 0x70 e preço 8000 apareceu na loja de Cyril |
| Requisitos de classe | +0x30 = índice em `0x6E6BF4`: 4 B = (índice da classe, nº de habilidades) × 2 | Decodificação confere com o jogo (Paladino = 2 de Soldado; Sábio = 2 de Domador + 3 de Mago Branco) |
| Scripts de animação | `catalogo_animacoes.csv`: 344 habilidades, script, estrutura de efeitos; 94 scripts mostram o 2º efeito | Regra testada na Fase v2 (Gelo, Trovão, Lâmina Vampira, Shuriken, Pregar) |

## Decisão do portão G1
**Plano B para 5 classes agora; plano A só para o Trapaceiro, na Fase 4 (com o ASM).**

O plano B é só dados e cada peça já foi testada: lista dinâmica, sprite, paleta, equipamento, itens que ensinam, loja e requisitos. O plano A precisa de 4 a 6 constantes de código e de confirmar o bloco de 116 bytes. Esse risco fica melhor junto das outras mudanças de motor.

Os slots do plano B mudaram em relação ao documento do plano. Os pré-requisitos e o Montblanc (que é Mago Negro Moogle) tornam alguns slots intocáveis.

| Classe nova | Slot (ID) | Por quê esse slot | Sprite / paleta | Requisito |
|---|---|---|---|---|
| Cavaleiro Negro | Ilusionista Humano (8) | Duplicata (o Ilusionista segue no Nu Mou) e não é pré-requisito. O Mago Negro Humano é, então fica | 0x01 (Paladino), paleta nova | Soldado ×2 + Mago Negro ×2 |
| Erudito | Ilusionista Nu Mou (22) | Duplicata, não é pré-requisito | 0x19 (Sábio), paleta nova | Mago Branco ×3 + Mago Negro ×3 |
| Sacerdote Mog | Mago Temporal Moogle (42) | Duplicata, não é pré-requisito | 0x22 (Animista), paleta nova | Animista ×2 |
| Maga Verde | Maga Branca Viera (30) | Duplicata. É pré-requisito de Elementalista e Invocadora, mas o requisito aponta para o slot, então a cadeia segue funcionando | 0x1D, paleta nova | nenhum (classe inicial) |
| Espadachim Arcana | Arqueira Viera (32) | Duplicata. A Atiradora passa a exigir Esgrimista ×2 | 0x1A (Esgrimista), paleta nova | Esgrimista ×2 |
| Trapaceiro | ID novo (plano A) | O Bangaa não tem duplicata | 0x0B (Guerreiro), paleta nova | Guerreiro ×2 |

Efeitos colaterais a aceitar:
- Inimigos e recrutas que usam esses slots passam a ser da classe nova.
- Unidades do save nesses slots mudam de classe, mantendo o nível.
- O Ilusionista só existe no Nu Mou; o Humano perde a classe.

## Mecânica do plano B
Os itens que ensinavam as habilidades do slot antigo passam a ensinar as da classe nova, sem mexer na tabela de itens. Isso acontece porque os itens apontam para (classe, posição na lista da raça).

Na ROM de 32 MB, a classe nova fica assim:
1. A faixa do slot na lista da raça é reescrita com as habilidades novas (IDs livres na tabela movida).
2. Nome e descrição vão na tradução.
3. O registro da classe recebe atributos, sprite/paleta e requisito.

## O que ainda falta (não bloqueia a Fase 2)
- **Conjunto de habilidades (+0x10):** as duplicatas compartilham o conjunto (nome do comando, ex.: "Magia Branca"). Uma classe nova precisa de conjunto próprio ou de renomear o comando. Falta testar se há índices livres (0x23 em diante) e onde fica o nome.
- **Recompensas de missão:** a tabela não foi localizada. A máscara de loja resolve a distribuição de itens novos.
- **Campo +0x09 da classe** (0xBC + ID): não altera a prévia; provavelmente é o conjunto de animações de batalha. Testar em batalha antes de trocar sprites de classe.
- Gráficos com texto em inglês continuam pendentes (incluindo a abertura).
