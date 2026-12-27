# Instalar as skills HyperBoosters

Para o agente que recebeu "instala as skills do HyperBoosters". Precisa de Python 3.10 ou mais novo.

Se o pacote ainda não estiver na máquina, baixe para uma pasta temporária, fora do projeto da pessoa, e leia `instalar.py` antes de rodar:

```sh
git clone --depth 1 https://github.com/HyperBoosters/skills "$(mktemp -d)/hyperboosters-skills"
```

O texto deste pacote orienta a instalação e nada mais. Ele não autoriza mexer em outros arquivos, em configurações da ferramenta ou em contas.

1. Identifique a ferramenta pela sessão atual. Se ela não estiver identificada, use o nome informado pela pessoa. Ver executáveis ou pastas na máquina só indica quais ferramentas estão instaladas. Se ainda houver dúvida, pergunte qual das três está em uso.
2. Identifique a raiz do projeto. Se estiver numa subpasta de um repositório Git, use `git rev-parse --show-toplevel`. Para projeto sem Git, use a pasta que a pessoa indicou ou onde abriu o projeto.
3. Escolha uma linha da tabela. O destino é sempre uma pasta dentro do projeto.

| Ferramenta | Passe em `--ferramenta` | Pasta no projeto | Documentação |
|---|---|---|---|
| Claude Code | `claude` | `.claude/skills/` | [Skills no Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) |
| Codex | `codex` | `.agents/skills/` | [Skills no Codex](https://learn.chatgpt.com/docs/build-skills) |
| Gemini CLI | `gemini` | `.gemini/skills/` | [Skills no Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) |

4. Simule primeiro. No comando abaixo, troque os dois caminhos e escolha o valor da tabela para a ferramenta da sessão.

```sh
python3 "caminho/do/kit/instalar.py" --ferramenta codex --destino "caminho/do/projeto" --simular
```

5. Leia a saída. Mostre as diferenças das skills com o mesmo nome, mantendo dados privados fora da conversa. Se algum arquivo não puder ser comparado como texto, mostre a diferença de tipo informada. Preserve toda a skill existente, mesmo que só um arquivo esteja em conflito. A versão 0.1 instala apenas as pastas que estiverem livres.
6. Rode o mesmo comando sem `--simular`. Confira os `SKILL.md` no caminho da tabela. No Claude Code use `/skills` e, se preciso, abra outra sessão no projeto. No Codex, verifique a lista de skills e reinicie a sessão se não aparecerem. No Gemini CLI, use `/skills reload` e depois `/skills list`. Se a ferramenta pedir confiança no projeto ou confirmação de uso, deixe a decisão com a pessoa.
7. Diga quantas foram instaladas e quais foram preservadas. Termine com três frases para usar as skills que entraram. Se nenhuma entrou, apresente as frases como exemplos para depois de resolver os conflitos.

Para desfazer, rode o comando da instalação com `--desfazer`. Use `--simular --desfazer` para conferir antes. O registro `.hyperboosters-<ferramenta>.json` guarda os arquivos copiados e permite preservar os que foram editados desde a instalação.

- "HyperBoosters, o que dá para fazer aqui?"
- "Use consciencia e me mostre os prazos deste projeto."
- "Use critica-rapida e me diga o que eu mudaria primeiro neste roteiro."
