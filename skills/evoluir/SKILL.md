---
name: evoluir
description: Corrige na origem um erro recorrente, uma regra contraditória ou um caminho desatualizado e repete o caso para conferir.
---

# Evoluir

1. Reproduza o caso com o menor exemplo que mostre o erro. Entregue primeiro o que a pessoa pediu.
2. Descubra onde nasceu o erro. Leia a regra, o guia ou o trecho de código que realmente decide o comportamento.
3. Corrija esse ponto. Regra geral fica nas instruções do projeto. Passo de uma tarefa fica na skill. Quando a mesma falha já voltou, prefira uma checagem simples junto do código que a causa.
4. Se uma regra nova substitui outra, retire a antiga após conferir quem ainda depende dela.
5. Repita o caso que falhou e um caso que já funcionava. Diga onde mudou e qual foi a saída.

**Entrada:** "Pela segunda vez, o relatório ordenou os prazos por texto."

**Saída:** "O relatório comparava datas já formatadas. O ajuste fica no trecho que ordena por data antes de formatar. Confira que 30/01 vem antes de 02/02 e que datas iguais mantêm a ordem original."

**Fora do escopo:** mudança de preferência sem pedido, regra permanente por uma oscilação passageira e alterações em outros projetos.
