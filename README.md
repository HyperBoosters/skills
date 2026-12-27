# Skills do HyperBoosters

Seu agente esquece o que você decidiu ontem, repete o mesmo erro e escreve prompt de vídeo que não fecha a conta dos segundos. Aqui estão seis skills em português para resolver isso no **Claude Code**, no **Codex** e no **Gemini CLI**, mais um guia de 24 comandos que quase ninguém usa.

## Instalar com uma frase

Abra o seu projeto e diga ao agente:

> Instala as skills do HyperBoosters: https://github.com/HyperBoosters/skills

Ele baixa o pacote, segue o [INSTALAR.md](INSTALAR.md), mostra o que vai copiar e só então copia. Nada do seu projeto é sobrescrito, e dá para desfazer com um comando. Precisa de Python 3.10 ou mais novo.

## O que vem

| Skill | O que ela faz por você |
|---|---|
| [consciencia](skills/consciencia/SKILL.md) | O agente começa sabendo o que já foi decidido, os prazos, os saldos e em que pé está cada projeto |
| [evoluir](skills/evoluir/SKILL.md) | Um erro que voltou é corrigido na origem e ganha uma checagem |
| [prompt-de-video](skills/prompt-de-video/SKILL.md) | Divide a ideia em planos e confere se os segundos fecham, antes de você gastar crédito |
| [pausa-comica](skills/pausa-comica/SKILL.md) | Diz onde segurar a piada, por quanto tempo e como voltar |
| [critica-rapida](skills/critica-rapida/SKILL.md) | Aponta a primeira mudança que vale a pena no seu roteiro ou corte |
| [hyperboosters](skills/hyperboosters/SKILL.md) | O menu. Pergunte "o que dá para fazer aqui?" |

E o guia: [24 comandos pouco conhecidos do Claude Code, do Codex e do Gemini CLI](guias/24-comandos-pouco-conhecidos.md), cada um com o tropeço que costuma pegar as pessoas.

## Um antes e depois de verdade

Você pede: "Em três segundos, uma laranja cai da bancada e acerta um sino." O conferidor barra, porque não há planos.

Depois da skill, o [texto](skills/prompt-de-video/exemplo.txt) diz o que acontece de 0 a 1,5 s e de 1,5 a 3 s, e um plano começa onde o outro termina:

```sh
python3 skills/prompt-de-video/conferir_prompt_kling.py skills/prompt-de-video/exemplo.txt --segundos 3
```

```text
PASSA: 2 planos, 0 referências numeradas.
```

## Três frases para começar

- "HyperBoosters, o que dá para fazer aqui?"
- "Use consciencia e me mostre os prazos deste projeto."
- "Use critica-rapida e me diga o que eu mudaria primeiro neste roteiro."

## Segurança, licença e contribuição

O instalador é um arquivo só, sem rede e sem coleta de dados. Leia antes de rodar, como qualquer código que você baixa. Problemas de segurança: [SEGURANCA.md](SEGURANCA.md).

Licença [MIT](LICENSE). Para contribuir, abra uma proposta com o pedido, um exemplo seu e o resultado que você viu. Se mexer nos scripts, rode `python3 -B -m unittest discover -s tests -v`.

Feito pela [HyperBoosters](https://hyperboosters.com). A gente mostra os bastidores em [@hyperboostersbr](https://www.instagram.com/hyperboostersbr/).

## English

Six Brazilian Portuguese skills for Claude Code, Codex and Gemini CLI: project memory, fixing recurring mistakes at the source, video prompts with a timing checker, comedy timing and quick creative reviews. Plus a guide to 24 lesser-known commands, checked against the official docs. Tell your agent: "Install the HyperBoosters skills: https://github.com/HyperBoosters/skills". The installer is a single offline Python file that never overwrites your files. MIT licensed.
