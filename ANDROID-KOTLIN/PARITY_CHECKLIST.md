# Checklist de paridade: Kotlin × Flet (v1.7.5)

Teste no celular, com a versão Flet ao lado quando der. Marque `[x]` o que está igual; anote o que não está.

## Home
- [ ] Fade-in só na primeira abertura; ícones 📊 e ⚙ abrem Progress e Settings
- [ ] Card do desafio: número e data, sequência, Jogar (antes) / resultado + contagem + Ver resultado (depois)
- [ ] Cards dos modos com o maior recorde; afundam ao tocar (Classic e Modern)
- [ ] "Treinar erros (n)" só com erros salvos; sem erros, o texto no lugar

## Setup (Bandeiras, Capitais, Caça Bandeiras)
- [ ] Clássico / Contra o tempo; 30/60/90 s
- [ ] Continentes com 2 bandeiras e contagem; card com menos de 4 países desabilitado
- [ ] Dificuldades combináveis (nunca zero), vidas 3/5/7 ou Sem limite, 10/20/50/Todas
- [ ] Troféu com o recorde da combinação; "Jogar N bandeiras"
- [ ] Clássico/Rush e a duração ficam guardados enquanto o app está aberto

## Jogo clássico
- [ ] +10 / −5 (nunca abaixo de 0) / −1 vida; verde e vermelho pelo tempo da velocidade escolhida
- [ ] Sem países repetidos; nunca duas opções com o mesmo texto
- [ ] Lista A–D e grade 2×2 (Settings › Aparência); marcas no modo daltônico
- [ ] Capitais mostra o nome do país; Caça Bandeiras mostra 4 bandeiras
- [ ] ✕ e voltar perguntam; sair conta o placar daquele momento
- [ ] Perder a última vida na última bandeira é derrota

## Time Rush
- [ ] Erro tira 3 s e mostra a etiqueta; vermelho a partir de 10 s
- [ ] Termina em 0:00 mesmo no meio do feedback
- [ ] Sair do app pausa e pergunta na volta; ✕ também pausa
- [ ] Recorde separado por duração; o card da home mostra o maior

## Fim de jogo e revisão
- [ ] Placar, grade de resultados, recorde novo; voltar e home
- [ ] Jogar de novo com as mesmas configurações
- [ ] Revisão dos erros com a resposta certa e a errada riscada

## Treinar erros
- [ ] Cada erro no seu modo; acerto remove, erro adiciona; sem vidas e sem recorde

## Desafio diário
- [ ] Busca com acento ou sem acento, apelidos, negrito no trecho digitado; países já tentados somem
- [ ] Dicas: continente, fronteira, língua, distância + seta; card verde ao acertar
- [ ] Pontos 1000…50; tela final 1 s depois; não dá para jogar de novo
- [ ] Sequência, melhor, jogos e barras; Compartilhar sem o nome do país
- [ ] Virada da meia-noite: card e jogo terminado mudam para o dia novo

## Progress e Settings
- [ ] Abas por modo, anel do mundo, barras por continente
- [ ] Idioma (troca tudo na hora), volume (toca amostra), daltônico, velocidade
- [ ] Apagar recordes: recordes, progresso, erros e estatísticas do desafio (não o jogo de hoje)
- [ ] Temas Classic/Modern × claro/escuro; ícones da barra de status certos

## Sons
- [ ] Clique nos botões e no voltar do sistema; "select" nas dificuldades; "bong" em Jogar e Treinar erros
- [ ] Acerto, erro, vitória, game over; volume 0 deixa tudo mudo
- [ ] Música de outro app continua tocando junto

## Android
- [ ] Ícone adaptativo e ícone temático (Android 13+)
- [ ] Pedido de avaliação: só testável numa faixa de teste da Play
- [ ] Rotacionar a tela ou trocar de app no meio do jogo não perde o estado
