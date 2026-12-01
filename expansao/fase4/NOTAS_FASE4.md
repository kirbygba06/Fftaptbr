# Notas da Fase 4 (v5): classes novas sem tirar nenhuma

A v5 corrige a Fase 3: nenhuma classe sai do jogo. O Ilusionista (Humano e Nu Mou), a Maga Branca e a Arqueira da Viera e o
Mago Temporal do Moogle voltam a ser como no original, e a Atiradora volta a exigir habilidades de Arqueira. As classes novas
ganham IDs próprios, com ganchos em código (ASM). O Bangaa também ganha a sua classe, o Trapaceiro.
Gerado por `tools/fase4_notes.py` a partir da ROM e de `balance/fase4_design.py`.

| Classe | Raça | Papel | Requisito | Visual |
|---|---|---|---|---|
| **Cav. Negro** | Humano | Dano com risco (6 habilidades: é o espaço que o save do Humano tem) | Soldado x2 + Mago Negro x2 | sprite de Paladino |
| **Erudito** | Nu Mou | Suporte de grupo: tempo, MP e controle em área | Mago Branco x3 + Mago Negro x3 | sprite de Sábio |
| **Sacerdote Mog** | Moogle | Cura (o Moogle não tinha curandeiro) | Animista x2 | sprite de Animista |
| **Mago Verde** | Viera | Buffs, debuffs e apoio (cura leve e reviver); classe inicial Viera | nenhum (classe inicial) | sprite de Maga Branca Viera |
| **Lâmina Arcana** | Viera | Golpes com status (a Arqueira continua na Viera) | Esgrimista x2 | sprite de Esgrimista |
| **Trapaceiro** | Bangaa | Controle e sujeira (o Bangaa não tinha) | Guerreiro x2 | sprite de Guerreiro |

## Cav. Negro (Humano)

Cavaleiro que troca a própria vida por poder. Comando: **Trevas**. Teme Sagrado (x1,5) e resiste a Trevas (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Golpe Sombrio | Golpe de trevas que recupera HP. | 0 | 100 | Barong |
| Sacrifício | Golpe com dano dobrado. Perde 1/4 do dano. | 0 | 100 | Espada Antiga |
| Aura Negra | Trevas em área que cegam os alvos. | 12 | 200 | Apocalipse |
| Lâmina Maldita | Golpe que condena o alvo (Destino). | 8 | 200 | Ragnarok |
| Pacto Sombrio | Reforça o próximo ataque, mas fica lento. | 0 | 200 | Defensor |
| Muralha Negra | Dá Proteção e Barreira a si mesmo. | 10 | 300 | Lohengrin |

## Erudito (Nu Mou)

Sábio dos tomos: apoia o grupo inteiro. Comando: **Tomos**. Teme Fogo (x1,5) e resiste a Água (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Tomo da Pressa | Dá Pressa às unidades da área. MP alto. | 30 | 100 | Maça de Energia |
| Tomo do Ocaso | Deixa lentas as unidades da área. | 14 | 100 | Maça de Guerra |
| Tomo Arcano | Dano mágico em área que reduz a magia. | 12 | 200 | Báculo Sábio |
| Restaurar | Recupera 80 MP de um aliado. | 0 | 200 | Maça Druida |
| Tomo da Égide | Dá Proteção e Barreira a um aliado. | 10 | 200 | Báculo Sábio |
| Purificar | Remove status ruins na área. | 12 | 300 | Maça de Guerra |
| Tomo do Sono | Faz as unidades da área dormirem. | 12 | 300 | Maça Druida |
| Tomo do Silêncio | Silencia as unidades da área. | 10 | 300 | Maça de Energia |
| Auto-Regen | reação | - | 300 | Maça Druida |
| Concentrar | suporte | - | 300 | Báculo Sábio |

## Sacerdote Mog (Moogle)

O curandeiro dos moogles, kupo! Comando: **Prece Mog**. Teme Trevas (x1,5) e resiste a Sagrado (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Mog Cura | Cura HP na área, kupo! | 6 | 100 | Bastão Ígneo |
| Mog Curaga | Cura muito HP na área, kupo! | 10 | 100 | Bastão Trovão |
| Mog Purifica | Remove status ruins na área. | 18 | 200 | Bastão Granizo |
| Mog Regen | Dá Regen a um aliado. | 10 | 200 | Bastão Terra |
| Mog Reerguer | Revive um aliado com um quarto do HP. | 10 | 200 | Bastão Força |
| Mog Égide | Dá Proteção e Barreira a um aliado. | 10 | 300 | Bastão Chama |
| Mog Reflexo | Dá Reflexo a um aliado. | 8 | 300 | Bastão Thor |
| Prece | Dá Regen às unidades da área. | 16 | 300 | Bastão Frio |
| Absorver MP | reação | - | 300 | Bastão Frio |
| Meio MP | suporte | - | 300 | Bastão Thor |

## Mago Verde (Viera)

Magia que fortalece aliados e enfraquece. Comando: **Magia Verde**. Teme Vento (x1,5) e resiste a Terra (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Cura Verde | Cura o HP na área. | 10 | 100 | Cajado Branco |
| Bênção | Dá Regen às unidades da área. | 14 | 100 | Cajado Guarda |
| Pressa | Dá Pressa a um aliado. | 20 | 200 | Cajado Juiz |
| Sono | Faz as unidades da área dormirem. | 10 | 200 | Cajado Puro |
| Fortalecer | Aumenta ATK, DEF, PM e RM na área. | 18 | 200 | Cajado Bênção |
| Debilitar | Reduz o ATK e a magia na área. | 12 | 300 | Cajado Cura |
| Calar | Silencia as unidades da área. | 8 | 300 | Cajado Garnet |
| Reviver | Revive um aliado com um quarto do HP. | 10 | 300 | Cajado Cura |
| Proteger | Dá Proteção às unidades da área. | 6 | 300 | Cajado Garnet |
| Apressar Final | reação | - | 300 | Cajado Bênção |
| Imunidade | suporte | - | 300 | Cajado Puro |

## Lâmina Arcana (Viera)

Espada encantada que fere e enfraquece. Comando: **Arte Arcana**. Teme Gelo (x1,5) e resiste a Raio (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Lâmina Muda | Golpe que silencia o alvo. | 0 | 100 | Ferrão |
| Lâmina Lenta | Golpe que deixa o alvo lento. | 0 | 100 | Fleuret |
| Lâmina Cega | Golpe que cega o alvo. | 0 | 200 | Escarlate |
| Lâmina Tóxica | Golpe que envenena o alvo. | 0 | 200 | Estoc |
| Corte Atordoa | Golpe que atrasa o turno do alvo. | 0 | 200 | Florete de Prata |
| Lâmina Inerte | Golpe que impede o alvo de agir. | 6 | 300 | Esmaga Mago |
| Lâmina Confusa | Golpe que confunde o alvo. | 6 | 300 | Flamberge |
| Lâmina Rúnica | Golpe que dissipa os bônus do alvo. | 0 | 300 | Flamberge |
| Contra Ataque | reação | - | 300 | Esmaga Mago |
| Mão Dupla | suporte | - | 300 | Florete de Prata |

## Trapaceiro (Bangaa)

Lutador sujo que engana e atrapalha. Comando: **Trapaças**. Teme Água (x1,5) e resiste a Trevas (x0,5).

| Habilidade | O que faz | MP | AP | Item que ensina |
|---|---|---|---|---|
| Areia nos Olhos | Joga areia: cega as unidades da área. | 8 | 100 | Espada Curta |
| Rasteira | Golpe que derruba e imobiliza o alvo. | 0 | 100 | Espada de Prata |
| Gás Fétido | Envenena as unidades da área. | 8 | 200 | Falchion |
| Berro | Deixa lentas as unidades da área. | 12 | 200 | Espada Buster |
| Golpe Baixo | Golpe que impede o alvo de agir. | 6 | 200 | Espada Ladra |
| Saque | Golpe que rouba gil do alvo. | 0 | 300 | Espada Rubra |
| Truque Sujo | Golpe que confunde o alvo. | 6 | 300 | Striborg |
| Provocação | Enfurece o alvo (Fúria). | 0 | 300 | Predador |
| Pegar | reação | - | 300 | Espada Sansão |
| Concentrar | suporte | - | 300 | Predador |

## Mudanças de motor

- **Encanto dura 2 turnos** (antes 3).
- **Dragonheart (Coração de Dragão) vale uma vez por batalha.** Depois de dar Auto-Vida uma vez, não dispara de novo até a próxima batalha (ao retomar uma batalha suspensa, volta a valer).
- **Combo:** o multiplicador do golpe final passa de (10 + 4×JP)/10 para (10 + 2×JP)/10. Com 10 de JP, cai de 5× para 3×.

## O que você precisa saber

- Requisitos: a classe aparece no Mudar Classe quando a unidade da raça certa tem as habilidades de ação exigidas.
- Cada classe nova, menos o Cavaleiro Negro, ensina uma reação e um suporte que já existem em outra raça, mas não na dela.
- O Cavaleiro Negro tem 6 habilidades (Terror e Golpe Brutal ficaram de fora). O save guarda o AP de no máximo 144 posições por
  unidade, e o Humano já usava 142. As habilidades 3 a 6 do Cavaleiro Negro guardam o AP em posições que nenhuma classe de clã usa.
- Saves antigos funcionam. Na Fase 3, quem estava numa classe trocada volta à classe original (Ilusionista, Arqueira etc.).
- A etiqueta de classe ao lado das habilidades novas (no Info da loja) mostra "EXPERT": é um gráfico e fica para depois.
