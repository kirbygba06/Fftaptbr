# Simulador: Fase 4 (v5)

Base: v3 (v2 + Fase 2). Teste: v3 + as 6 classes novas como jobs extras (nenhuma classe sai). Níveis 10, 25 e 45; 4.000, 12.000 e 6.000 times; semente 101. Efeito de cada classe na vitória do time, em pontos percentuais.

Resumo:

- O desvio entre classes no nível 25 ficou em 7,2 pp (base 7,4). As classes originais quase não mudaram.
- Uma segunda rodada com outra semente (202) confirma os números das classes novas, com diferença de até 4 pp:

| Classe nova | 10 (s101 / s202) | 25 | 45 |
|---|---|---|---|
| Cav. Negro | +20,2 / +18,6 | −0,7 / −0,3 | −10,5 / −5,5 |
| Erudito | — | −2,0 / −1,7 | −1,1 / +2,9 |
| Sacerdote Mog | +1,0 / +6,7 | +8,4 / +8,8 | +9,0 / +8,0 |
| Mago Verde | −6,9 / −10,8 | −12,3 / −13,8 | −4,8 / −2,8 |
| Lâmina Arcana | — | −2,8 / −0,9 | −6,4 / −10,0 |
| Trapaceiro | +6,5 / +6,2 | +0,9 / +0,1 | +3,1 / −0,2 |

Como ler:

- **Mago Verde (−12 a −14 no nível 25)** é o ponto mais fraco. Na Fase 3 ficava em +0,1, porque ocupava a vaga da Maga Branca Viera e herdava a reação e o suporte dela. Na Fase 4 a Maga Branca volta (+5,1) e o Mago Verde não tem reação nem suporte próprios. O simulador também valoriza pouco buffs e debuffs.
- **Cav. Negro no nível 10 (+19 a +20):** quase todo esse valor vem do Sacrifício (75% de uso). O simulador não modela o recuo de 1/4 do dano, então superestima o golpe.
- **Sacerdote Mog (+8 a +9 no 25 e no 45)** acompanha os outros curandeiros, que o simulador valoriza (as Magas Brancas ficam entre +10 e +18 no 45).
- Trapaceiro, Erudito e Lâmina Arcana ficam perto de zero no nível 25.

Nenhum ajuste foi feito por causa destes números. Pela regra do projeto, não se balanceia só pela taxa de vitória, e as duas distorções maiores têm causa conhecida.

Proposta para a próxima rodada: dar reação e suporte às classes novas fora do Humano, com entradas novas na faixa de cada uma (as outras raças têm posições sobrando). Falta conferir no jogo se a mesma reação pode pertencer a duas classes. Isso atacaria o caso do Mago Verde sem mexer nos números das magias.

## Tabela completa (semente 101)

| Classe | Raça | 10 base | 10 F4 | 25 base | 25 F4 | 45 base | 45 F4 |
|---|---|---|---|---|---|---|---|
| Thief | Humano | -8.8 | -8.5 | -11.9 | -11.8 | -14.5 | -12.5 |
| **Cav. Negro** (nova) | Humano | — | +20.2 | — | -0.7 | — | -10.5 |
| Soldier | Humano | +3.9 | +5.6 | +2.2 | +0.4 | -12.8 | -10.3 |
| Paladin | Humano | -9.2 | -13.8 | -2.5 | -4.8 | -7.7 | -10.0 |
| Fighter | Humano | +0.2 | +0.3 | +10.2 | +8.1 | -9.1 | -8.3 |
| Juggler | Moogle | +12.3 | +16.1 | +0.5 | -1.1 | -7.0 | -6.6 |
| **Lâmina Arcana** (nova) | Viera | — | — | — | -2.8 | — | -6.4 |
| Defender | Bangaa | -16.0 | -17.0 | +4.4 | +6.3 | -4.4 | -6.1 |
| Sniper | Viera | +8.8 | +8.1 | -5.3 | -4.1 | -4.7 | -5.2 |
| Bishop | Bangaa | +1.0 | +1.2 | +0.1 | +1.8 | -7.3 | -5.0 |
| **Mago Verde** (nova) | Viera | — | -6.9 | — | -12.3 | — | -4.8 |
| Dragoon | Bangaa | +5.2 | +3.2 | +2.2 | +1.8 | -2.5 | -4.6 |
| Beastmaster | Nu Mou | -11.4 | -10.6 | -17.2 | -17.1 | -4.8 | -4.5 |
| Templar | Bangaa | +19.6 | +14.5 | +2.3 | +2.8 | -4.3 | -4.3 |
| Fencer | Viera | -4.6 | -4.3 | -5.9 | -2.8 | -5.8 | -4.2 |
| Illusionist | Nu Mou | — | — | +2.0 | +6.1 | +0.6 | -2.9 |
| Ninja | Humano | -6.5 | -2.7 | +0.1 | +2.5 | -5.7 | -2.4 |
| White Monk | Bangaa | +7.4 | +7.6 | +7.3 | +7.4 | -3.8 | -1.9 |
| Animist | Moogle | -2.8 | -0.2 | +5.9 | +4.8 | -6.4 | -1.9 |
| Black Mage | Moogle | +8.4 | +9.6 | +9.8 | +9.5 | -2.1 | -1.4 |
| Black Mage | Nu Mou | +6.4 | +5.2 | +5.9 | +4.9 | -1.2 | -1.2 |
| **Erudito** (nova) | Nu Mou | — | — | — | -2.0 | — | -1.1 |
| Black Mage | Humano | +5.6 | +3.5 | +6.4 | +7.9 | -0.0 | -0.8 |
| Time Mage | Moogle | — | — | +1.6 | -1.2 | +2.9 | -0.7 |
| Gadgeteer | Moogle | -12.4 | -14.7 | -18.2 | -14.5 | +4.4 | -0.3 |
| Illusionist | Humano | — | — | +4.1 | +5.7 | +0.5 | -0.2 |
| Thief | Moogle | -16.0 | -12.7 | -4.9 | -3.7 | -0.9 | -0.2 |
| Mog Knight | Moogle | +8.9 | +6.9 | -1.5 | -0.1 | -2.6 | +0.1 |
| Gunner | Moogle | -2.3 | -5.2 | -4.2 | -2.1 | -0.6 | +0.5 |
| Red Mage | Viera | +0.3 | -0.7 | +1.9 | -0.7 | +2.9 | +0.9 |
| Gladiator | Bangaa | -0.2 | -1.1 | +6.2 | +7.7 | +3.2 | +1.2 |
| Morpher | Nu Mou | — | — | -22.2 | -23.1 | +2.1 | +1.5 |
| Summoner | Viera | — | — | +4.5 | +2.8 | +1.7 | +1.5 |
| Time Mage | Nu Mou | — | — | +2.3 | +2.2 | +0.1 | +1.7 |
| Alchemist | Nu Mou | — | — | +4.2 | +4.7 | -0.6 | +1.9 |
| Sage | Nu Mou | — | — | +4.4 | +5.3 | +1.5 | +2.5 |
| **Trapaceiro** (nova) | Bangaa | — | +6.5 | — | +0.9 | — | +3.1 |
| Assassin | Viera | — | — | -6.4 | -5.7 | +3.3 | +4.0 |
| Archer | Viera | +5.3 | +3.7 | -7.6 | -7.7 | +4.1 | +5.5 |
| Blue Mage | Humano | +7.9 | +6.4 | +11.3 | +10.1 | +8.6 | +5.7 |
| Archer | Humano | +1.0 | +0.8 | -7.3 | -6.3 | +1.6 | +5.8 |
| Elementalist | Viera | +1.3 | -2.3 | +6.0 | +6.1 | +10.6 | +8.7 |
| **Sacerdote Mog** (nova) | Moogle | — | +1.0 | — | +8.4 | — | +9.0 |
| Warrior | Bangaa | -2.5 | -4.5 | +2.2 | +3.1 | +7.9 | +9.2 |
| Hunter | Humano | +2.5 | +1.1 | -6.7 | -8.3 | +8.7 | +10.3 |
| White Mage | Viera | -7.9 | -7.6 | +3.9 | +5.1 | +9.6 | +10.9 |
| White Mage | Humano | -1.1 | -2.3 | +6.1 | +4.4 | +18.2 | +16.7 |
| White Mage | Nu Mou | -4.4 | -6.5 | +3.7 | +2.4 | +16.3 | +17.8 |

Dentro de ±5 pp em 2 de 3 níveis: base 20 de 42 classes; Fase 4 21 de 48.
Desvio entre classes (pp), 10/25/45: base 8.1/7.4/6.8; Fase 4 8.4/7.2/6.5.

Uso das habilidades das classes novas (% das vezes em que estava disponível e foi a escolhida):

| Habilidade | Classe | 10 | 25 | 45 |
|---|---|---|---|---|
| Golpe Sombrio | Cav. Negro | — | 2.1% | 1.9% |
| Sacrifício | Cav. Negro | 75.3% | 12.4% | 12.9% |
| Aura Negra | Cav. Negro | — | 8.3% | 2.8% |
| Lâmina Maldita | Cav. Negro | — | 61.0% | 35.9% |
| Pacto Sombrio | Cav. Negro | — | 16.8% | 1.6% |
| Muralha Negra | Cav. Negro | — | 4.5% | 4.7% |
| Tomo da Pressa | Erudito | — | 83.5% | 57.7% |
| Tomo do Ocaso | Erudito | — | 0.4% | 0.0% |
| Tomo Arcano | Erudito | — | 2.2% | 0.4% |
| Restaurar | Erudito | — | 0.0% | 0.0% |
| Tomo da Égide | Erudito | — | 4.8% | 0.8% |
| Purificar | Erudito | — | — | 6.3% |
| Tomo do Sono | Erudito | — | — | 0.6% |
| Tomo do Silêncio | Erudito | — | — | 0.4% |
| Mog Cura | Sacerdote Mog | 3.9% | 3.7% | 0.3% |
| Mog Curaga | Sacerdote Mog | 6.9% | 11.7% | 4.8% |
| Mog Purifica | Sacerdote Mog | — | 18.5% | 6.0% |
| Mog Regen | Sacerdote Mog | — | 7.0% | 0.0% |
| Mog Reerguer | Sacerdote Mog | 27.3% | 30.6% | 18.1% |
| Mog Égide | Sacerdote Mog | — | 1.2% | 1.1% |
| Mog Reflexo | Sacerdote Mog | — | 0.0% | 0.0% |
| Prece | Sacerdote Mog | — | — | 5.2% |
| Cura Verde | Mago Verde | 1.3% | 2.2% | 0.1% |
| Bênção | Mago Verde | — | 3.3% | 0.1% |
| Pressa | Mago Verde | — | 64.5% | 49.4% |
| Sono | Mago Verde | 20.8% | 11.7% | 2.0% |
| Fortalecer | Mago Verde | 82.0% | 13.8% | 8.5% |
| Debilitar | Mago Verde | — | 0.1% | 0.0% |
| Calar | Mago Verde | — | 5.6% | 1.2% |
| Reviver | Mago Verde | — | — | 37.3% |
| Proteger | Mago Verde | — | — | 0.1% |
| Lâmina Muda | Lâmina Arcana | — | 23.3% | 11.1% |
| Lâmina Lenta | Lâmina Arcana | — | 6.0% | 1.8% |
| Lâmina Cega | Lâmina Arcana | — | 4.9% | 1.4% |
| Lâmina Tóxica | Lâmina Arcana | — | 22.7% | 4.5% |
| Corte Atordoa | Lâmina Arcana | — | 0.8% | 0.1% |
| Lâmina Inerte | Lâmina Arcana | — | 31.6% | 14.0% |
| Lâmina Confusa | Lâmina Arcana | — | — | 49.0% |
| Lâmina Rúnica | Lâmina Arcana | — | — | 0.0% |
| Areia nos Olhos | Trapaceiro | 17.2% | 0.5% | 0.1% |
| Rasteira | Trapaceiro | 74.2% | 18.9% | 1.7% |
| Gás Fétido | Trapaceiro | — | 11.5% | 0.4% |
| Berro | Trapaceiro | — | 0.6% | 0.1% |
| Golpe Baixo | Trapaceiro | — | 58.8% | 11.4% |
| Saque | Trapaceiro | — | 7.4% | 0.7% |
| Truque Sujo | Trapaceiro | — | — | 36.2% |
| Provocação | Trapaceiro | — | — | 0.1% |
