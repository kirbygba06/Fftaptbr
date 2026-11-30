# Notas da Fase 3 (v4): classes novas

Cinco classes novas (o Bangaa ganha a sua, o Trapaceiro, na Fase 4). Cada uma ocupa o lugar de uma classe que se repetia entre raças:
quem era dessa classe passa a ser da nova, e as armas que ensinavam as habilidades antigas passam a ensinar as novas.
Gerado por `tools/fase3_notes.py` a partir da ROM e de `balance/fase3_design.py`.

| Classe | Raça | No lugar de | Papel | Requisito | Visual |
|---|---|---|---|---|---|
| **Cav. Negro** | Humano | Ilusionista Humano | Dano com risco: troca HP, defesa e tempo por dano | Soldado x2 + Mago Negro x2 | sprite de Paladino |
| **Erudito** | Nu Mou | Ilusionista Nu Mou | Suporte de grupo: tempo, MP e controle em área | Mago Branco x3 + Mago Negro x3 | sprite de Sábio |
| **Sacerdote Mog** | Moogle | Mago Temporal Moogle | Cura (o Moogle não tinha curandeiro) | Animista x2 | sprite de Animista |
| **Mago Verde** | Viera | Maga Branca Viera | Buffs, debuffs e apoio (cura leve e reviver); classe inicial Viera | nenhum (classe inicial) | sprite de Maga Branca Viera |
| **Lâmina Arcana** | Viera | Arqueira Viera | Golpes com status (substitui a Arqueira Viera) | Esgrimista x2 | sprite de Esgrimista |

A Atiradora (Viera) passa a exigir 2 habilidades de Esgrimista (antes: Arqueira).

## Cav. Negro (Humano)

Cavaleiro que troca a própria vida por poder. Comando: **Trevas**. Teme Sagrado (x1,5) e resiste a Trevas (x0,5).

| Habilidade | O que faz | MP | AP |
|---|---|---|---|
| Golpe Sombrio | Golpe de trevas que recupera HP. | 0 | 100 |
| Sacrifício | Golpe com dano dobrado. Perde 1/4 do dano. | 0 | 100 |
| Aura Negra | Trevas em área que cegam os alvos. | 12 | 100 |
| Lâmina Maldita | Golpe que condena o alvo (Destino). | 8 | 300 |
| Pacto Sombrio | Reforça o próximo ataque, mas fica lento. | 0 | 300 |
| Terror | Golpe que deixa o alvo confuso. | 6 | 200 |
| Golpe Brutal | Golpe sombrio com dano dobrado, erra mais. | 0 | 200 |
| Muralha Negra | Dá Proteção e Barreira a si mesmo. | 10 | 200 |

## Erudito (Nu Mou)

Sábio dos tomos: apoia o grupo inteiro. Comando: **Tomos**. Teme Fogo (x1,5) e resiste a Água (x0,5).

| Habilidade | O que faz | MP | AP |
|---|---|---|---|
| Tomo da Pressa | Dá Pressa às unidades da área. MP alto. | 30 | 100 |
| Tomo do Ocaso | Deixa lentas as unidades da área. | 14 | 100 |
| Tomo Arcano | Dano mágico em área que reduz a magia. | 12 | 100 |
| Restaurar | Recupera 80 MP de um aliado. | 0 | 300 |
| Tomo da Égide | Dá Proteção e Barreira a um aliado. | 10 | 300 |
| Purificar | Remove status ruins na área. | 12 | 200 |
| Tomo do Sono | Faz as unidades da área dormirem. | 12 | 200 |
| Tomo do Silêncio | Silencia as unidades da área. | 10 | 200 |

## Sacerdote Mog (Moogle)

O curandeiro dos moogles, kupo! Comando: **Prece Mog**. Teme Trevas (x1,5) e resiste a Sagrado (x0,5).

| Habilidade | O que faz | MP | AP |
|---|---|---|---|
| Mog Cura | Cura HP na área, kupo! | 6 | 200 |
| Mog Curaga | Cura muito HP na área, kupo! | 10 | 300 |
| Mog Purifica | Remove status ruins na área. | 18 | 200 |
| Mog Regen | Dá Regen a um aliado. | 10 | 300 |
| Mog Reerguer | Revive um aliado com um quarto do HP. | 10 | 300 |
| Mog Égide | Dá Proteção e Barreira a um aliado. | 10 | 200 |
| Mog Reflexo | Dá Reflexo a um aliado. | 8 | 200 |
| Prece | Dá Regen às unidades da área. | 16 | 300 |

## Mago Verde (Viera)

Magia que fortalece aliados e enfraquece. Comando: **Magia Verde**. Teme Vento (x1,5) e resiste a Terra (x0,5).

| Habilidade | O que faz | MP | AP |
|---|---|---|---|
| Cura Verde | Cura o HP na área. | 10 | 100 |
| Bênção | Dá Regen às unidades da área. | 14 | 200 |
| Pressa | Dá Pressa a um aliado. | 20 | 300 |
| Sono | Faz as unidades da área dormirem. | 10 | 200 |
| Fortalecer | Aumenta ATK, DEF, PM e RM na área. | 18 | 200 |
| Debilitar | Reduz o ATK e a magia na área. | 12 | 300 |
| Calar | Silencia as unidades da área. | 8 | 200 |
| Reviver | Revive um aliado com um quarto do HP. | 10 | 100 |
| Proteger | Dá Proteção às unidades da área. | 6 | 100 |

## Lâmina Arcana (Viera)

Espada encantada que fere e enfraquece. Comando: **Arte Arcana**. Teme Gelo (x1,5) e resiste a Raio (x0,5).

| Habilidade | O que faz | MP | AP |
|---|---|---|---|
| Lâmina Muda | Golpe que silencia o alvo. | 0 | 100 |
| Lâmina Lenta | Golpe que deixa o alvo lento. | 0 | 200 |
| Lâmina Cega | Golpe que cega o alvo. | 0 | 200 |
| Lâmina Tóxica | Golpe que envenena o alvo. | 0 | 200 |
| Corte Atordoa | Golpe que atrasa o turno do alvo. | 0 | 300 |
| Lâmina Inerte | Golpe que impede o alvo de agir. | 6 | 300 |
| Lâmina Confusa | Golpe que confunde o alvo. | 6 | 300 |
| Lâmina Rúnica | Golpe que dissipa os bônus do alvo. | 0 | 200 |

## O que você precisa saber

- Personagens do save que estavam numa dessas classes viram a classe nova. O comando e a afinidade da classe nova entram quando o personagem muda de classe (troque para outra e volte).
- Equipamento que a classe nova não usa sai na troca (ex.: a Arqueira que vira Lâmina Arcana perde o arco).
- Classes que saem de uma raça: o Humano perde o Ilusionista e o Nu Mou também (com o Erudito, o Ilusionista sai do jogo); o Moogle perde o Mago Temporal (segue no Nu Mou); a Viera perde a Maga Branca e a Arqueira (seguem no Humano e no Nu Mou).
- A etiqueta de classe ao lado das habilidades (ex.: "ILU") é um gráfico ligado à vaga e ainda mostra a classe antiga.
