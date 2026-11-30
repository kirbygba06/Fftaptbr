# Notas da Fase 2 (v3)

O que muda do patch v2 (Fase 0) para o v3. Gerado por `tools/fase2_notes.py` a partir das duas ROMs e de `balance/fase2_design.py`.

## Afinidades elementais (novo)

Cada classe teme um elemento (dano x1,5) e resiste a outro (dano x0,5). Valores medidos no emulador.
Unidades que você já tem recebem a afinidade quando mudam de classe; recrutas novos já vêm com ela.

| Classe | Teme (x1,5) | Resiste (x0,5) |
|---|---|---|
| Soldado Humano | Água | Raio |
| Paladino Humano | Trevas | Sagrado |
| Lutador Humano | Gelo | Fogo |
| Ladrão Humano | Vento | Gelo |
| Ninja Humano | Raio | Água |
| Mago Branco Humano | Trevas | Sagrado |
| Mago Negro Humano | Sagrado | Trevas |
| Mago Azul Humano | Gelo | Água |
| Arqueiro Humano | Fogo | Vento |
| Caçador Humano | Gelo | Terra |
| Guerreiro Bangaa | Gelo | Fogo |
| Dragoon Bangaa | Raio | Fogo |
| Defensor Bangaa | Vento | Terra |
| Gladiador Bangaa | Água | Fogo |
| Monge Branco Bangaa | Raio | Terra |
| Bispo Bangaa | Trevas | Sagrado |
| Templário Bangaa | Gelo | Raio |
| Mago Branco Nu Mou | Trevas | Sagrado |
| Mago Negro Nu Mou | Sagrado | Trevas |
| Mago Temporal Nu Mou | Raio | Gelo |
| Alquimista Nu Mou | Fogo | Água |
| Domador Nu Mou | Vento | Terra |
| Metamorfo Nu Mou | Vento | Trevas |
| Sábio Nu Mou | Vento | Raio |
| Esgrimista Viera | Vento | Fogo |
| Elementalista Viera | Raio | Terra |
| Mago Vermelho Viera | Gelo | Fogo |
| Invocador Viera | Raio | Sagrado |
| Assassino Viera | Sagrado | Trevas |
| Atirador Viera | Água | Fogo |
| Animista Moogle | Água | Terra |
| Cavaleiro Mog Moogle | Raio | Gelo |
| Artilheiro Moogle | Água | Fogo |
| Ladrão Moogle | Vento | Gelo |
| Malabarista Moogle | Vento | Terra |
| Engenhoqueiro Moogle | Água | Raio |
| Mago Negro Moogle | Sagrado | Trevas |

O Ilusionista (Humano e Nu Mou), o Mago Temporal Moogle, a Maga Branca Viera e a Arqueira Viera ficam sem afinidade: viram classes novas na Fase 3.

## Habilidades novas

Cada uma tem ID, nome e descrição próprios. Ela ocupa o lugar de uma habilidade fraca só na classe indicada: o mesmo item ensina, com o mesmo custo de AP. As outras classes que usavam a habilidade antiga continuam com ela.

| Habilidade | Classe | No lugar de | Efeito | MP |
|---|---|---|---|---|
| Quebra-Guarda | Soldado Humano | Quebra Poder | golpe com a arma + dissipa bônus | 0 |
| Grito de Guerra | Soldado Humano | Quebra Mente | Reforço nos aliados ao redor | 12 |
| Golpe Sujo | Ladrão Humano, Ladrão Moogle | Roubar: EXP | golpe com metade do dano + Cegueira | 0 |
| Desafio | Defensor Bangaa | Derretimento | Fúria nas unidades ao redor (cuidado com aliados) | 8 |
| Flecha Lenta | Arqueiro Humano | Mirar: Pernas | flecha com dano + Lento | 0 |

## Habilidades alteradas

| Habilidade | Classe | Mudança |
|---|---|---|
| Tiro Cegante | Artilheiro | área raio 1 (como Proteção) |
| Espada de Gelo | Gladiador | + Lento (como o Gelo do Mago Negro) |
| Espada Raio | Gladiador | + atraso de turno (como o Trovão) |
| Espada de Fogo | Gladiador | poder x1,10 (como o Fogo) |

## Classes

| Classe | Mudança |
|---|---|
| Ladrão Humano | Movimento 4 → 5 |
| Ladrão Moogle | Movimento 4 → 5 |
| Bispo Bangaa | Movimento 3 → 4 |
| Paladino Humano | crescimento de ATK 9,4 → 9,8; crescimento de DEF 11,0 → 11,4 |
| Paladino Humano | requisito: 1 habilidade(s) de Soldado |
| Defensor Bangaa | requisito: 1 habilidade(s) de Guerreiro |

## Itens

| Item | Grupo | Mudança | Loja | Preço |
|---|---|---|---|---|
| Braçal Estrela | contra-jogo | Nulo Pare e Lento; atributos reduzidos | estágio 2+3 | 6000 |
| Diadema | contra-jogo | Nulo Petrificar | estágio 2+3 | 1800 |
| Anel da Sorte | contra-jogo | Nulo Sono e Destino, mais cedo e mais barato | estágio 2+3 | 6000 |
| Grampo Ouro | contra-jogo | Nulo Silêncio | estágio 2+3 | 4000 |
| Bastão Chama | bastão elemental | Realça Fogo | estágio 3 | 6000 |
| Bastão Thor | bastão elemental | Realça Raio | estágio 3 | 6000 |
| Bastão Frio | bastão elemental | Realça Gelo | estágio 3 | 6000 |
| Espada Rubra | vampírica | Absorve HP (já tinha), agora à venda | estágio 3 | 4000 |
| Florete Prata | vampírica | Absorve HP | estágio 3 | 6000 |
| Tabarise | vampírica | Absorve HP (só em missão/saque) | não vende | — |
| Cajado Bênção | cajado de cura | O golpe cura o alvo | estágio 2+3 | 4000 |
| Manto Chama | afinidade | Absorve Fogo, fraco a Gelo | estágio 3 | 5000 |
| Manto Rajada | afinidade | Absorve Gelo, fraco a Fogo | estágio 3 | 5000 |
| Manto Trovão | afinidade | Absorve Raio, fraco a Água | estágio 3 | 5000 |
| Sapatos Galmia | mobilidade | Velocidade +2, agora à venda | estágio 3 | 8000 |
| Germinas | mobilidade | Salto +2, agora à venda | estágio 3 | 5000 |

Estágios da loja: 1 = desde o começo; 2 e 3 = liberados com o avanço da história.
