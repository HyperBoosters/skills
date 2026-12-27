---
name: prompt-de-video
description: Escreve ou confere a descrição de um vídeo em planos, com ação visível, duração e ligação entre cortes. Serve para Kling e ferramentas semelhantes.
---

# Prompt de vídeo

1. Confirme a duração, o formato, a ferramenta e as referências que a pessoa pode usar. Para explorar uma ideia, comece com poucas frases. Quando o vídeo precisar encaixar em uma edição, use planos numerados.
2. Em cada plano, escreva o intervalo em segundos, o enquadramento e uma ação que a câmera consiga mostrar. Diga o que muda e em que momento cortar. Abra o próximo plano no estado em que o anterior terminou.
3. Comece no segundo zero e termine na duração combinada. Use o ponto nos decimais. Separe o texto a colar dos ajustes que a pessoa marca na ferramenta.
4. Para usar referências numeradas no conferidor, coloque junto ao texto imagens permitidas como `1_objeto.png` e cite `<<<image_1>>>`. Confirme a ordem na tela da ferramenta. Se ela usar outro formato de referência, adapte só depois da conferência local.
5. Em planos numerados, rode o script ao lado desta skill com o texto a conferir e a duração desejada.

**Entrada:** "Em três segundos, mostre uma laranja caindo da bancada e acertando um sino."

**Saída:** "De 0 a 1,5 s, plano fechado na laranja até ela sair da bancada. De 1,5 a 3 s, plano baixo no sino tocando após o impacto."

Para conferir o texto completo, entre na pasta desta skill e rode o comando.

```sh
python3 conferir_prompt_kling.py exemplo.txt --segundos 3
```

Resultado: `PASSA: 2 planos, 0 referências numeradas.`

**Fora do escopo:** geração do vídeo, envio de imagens, orçamento e avaliação de um vídeo que ainda não foi visto.
