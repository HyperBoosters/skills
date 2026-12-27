# 24 comandos pouco conhecidos do Claude Code, do Codex e do Gemini CLI

Conferidos um a um na documentação oficial em 27/12/2026. A última coluna é o que costuma pegar as pessoas de surpresa.

## Claude Code

| Para quê | Como | Cuidado |
|---|---|---|
| Voltar o código, a conversa ou os dois | `Esc` duas vezes com o campo vazio, ou `/rewind` | O que só um comando de terminal mudou não volta. Para isso, use Git |
| Fazer uma pergunta de lado, sem parar o trabalho | `/btw sua pergunta` | Responde só com o que já está na conversa. Não abre arquivo |
| Guardar o que você estava escrevendo | `Ctrl+S` | Só devolve o texto se o campo estiver vazio |
| Recuperar um rascunho apagado | seta para cima | Guarda os dez últimos da sessão e perde tudo ao sair |
| Rodar um comando direto | `! git status` | Repetir com `!!` não funciona, porque a expansão de histórico vem desligada |
| Deixar um recado só para gente no `CLAUDE.md` | `<!-- recado -->` | O recado some antes de chegar ao modelo. Se ele abrir o arquivo para ler, enxerga |
| Regra que só vale numa pasta | arquivo em `.claude/rules/` com `paths:` no topo | Erro de escrita no topo faz a regra valer para o projeto inteiro |
| Escrever a resposta no seu editor | `Ctrl+G` | Usa o editor padrão do terminal |

Fontes: [checkpoints](https://code.claude.com/docs/en/checkpointing), [modo interativo](https://code.claude.com/docs/en/interactive-mode), [memória](https://code.claude.com/docs/en/memory).

## Codex

| Para quê | Como | Cuidado |
|---|---|---|
| Trocar as regras por um tempo | `AGENTS.override.md` | Esquecido numa pasta de cima, continua mandando |
| Usar um guia que já existe com outro nome | `project_doc_fallback_filenames` no `config.toml` | Só um arquivo de instruções entra por pasta |
| Caber mais instrução | `project_doc_max_bytes` | O padrão é 32 KiB, e o que passa fica de fora |
| Saber que regras ele leu | `codex --ask-for-approval never "Show which instruction files are active."` | Se `CODEX_HOME` apontar para outra pasta, as regras são de lá |
| Chamar uma skill | `$nome-da-skill` | Desde a 0.176.0 a lista inicial não mostra a descrição. Dê nomes claros |
| Desligar uma skill sem apagar | `[[skills.config]]` com `enabled = false` | Pelo nome, desliga todas as que têm aquele nome |
| Impedir que uma skill entre sozinha | `allow_implicit_invocation: false` em `agents/openai.yaml` | Ela passa a rodar só quando você chama |
| Mandar um print na primeira mensagem | `codex --image erro.png "o que é isso?"` | Confira se o print não mostra senha |

Fontes: [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [skills](https://learn.chatgpt.com/docs/build-skills), [linha de comando](https://learn.chatgpt.com/docs/codex/cli).

## Gemini CLI

| Para quê | Como | Cuidado |
|---|---|---|
| Ter um ponto de volta | `"checkpointing": {"enabled": true}` dentro de `general` no `settings.json`, depois `/restore` | Vem desligado. A opção `--checkpointing` saiu na 0.11.0 |
| Voltar na conversa | `/rewind` ou `Esc` duas vezes | Não desfaz o que você mudou à mão nem com `!` |
| Mexer no plano antes de aprovar | `Ctrl+X` no modo de plano | Abre no editor que você configurou |
| Planejar num script | `gemini --approval-mode plan -p "pedido"` | Ao sair do plano para executar, ele passa a agir sem pedir confirmação |
| Ver as instruções que ele recebeu | `/memory show` | Depois de editar um arquivo, rode `/memory reload` |
| Dividir um `GEMINI.md` grande | uma linha com `@./pasta/arquivo.md` | O caminho é relativo ao arquivo que importa |
| Fazer ele ler o `AGENTS.md` | `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` | A lista troca o nome padrão. Inclua todos que você usa |
| Usar a mesma skill em várias ferramentas | pasta `.agents/skills/` e `/skills reload` | No mesmo nível, ela ganha de `.gemini/skills/` |

Fontes: [checkpoints](https://geminicli.com/docs/cli/checkpointing/), [voltar](https://geminicli.com/docs/cli/rewind/), [modo de plano](https://geminicli.com/docs/cli/plan-mode/), [GEMINI.md](https://geminicli.com/docs/cli/gemini-md/), [skills](https://geminicli.com/docs/cli/skills/).

Achou algo que mudou? Abra uma proposta com o link da documentação.
