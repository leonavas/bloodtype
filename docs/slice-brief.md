# Briefing de fatia

Projeto: chat nativo em Blood que junta Slack e WhatsApp (N contas de cada) em um inbox. Sucede ../omaslack e ../omawhats (em /home/leonavas/projects/personal, só leitura) e precisa de todas as funcionalidades dos dois.

Leia: ARCHITECTURE.md, DESIGN.md, docs/views.md, docs/blood/cookbook.md, pkg/kit, e a parte pública de pkg/store e pkg/model que usar. Veja também as telas dos apps de origem em docs/screenshots deles.

**Trabalho**
- Worktree e branch próprios; commits pequenos; nunca na main. Para atualizar, junte `main`.
- Escreva só nas pastas da fatia, mais docs/shots/<fatia>.
- Suas linhas: `python3 tools/matrix.py list <Fxx>`; o texto da linha é a especificação, e o código de origem tira dúvida. Marque com `set done IDS`; `na` só com motivo na nota.
- Decida por `caps`, não pela rede. Não copie defeitos listados em PLAN.md, whatsapp.md e slack-core.md seção 9.
- Quem responde: kit, encaixe e shell: acdadb681a42c4db1. pkg/model, pkg/store, pkg/wa e Ctrl+K: aa53f45a0e22ba1aa. pkg/slack e contas: a6200c01664154bd2. pkg/slacktext e composer: ab7b73aeb06c7c78d. pkg/native, notificações e barra: adf05c09321d60af5. Peça mudanças pequenas e compatíveis, e siga com o resto enquanto espera.

**Qualidade**
- Leia ~/.claude/skills/impeccable/SKILL.md e, em reference/, operate, craft-floor, animate, delight, polish.
- Olhe seu trabalho: PNG com `--demo --script`, em um tema escuro e um claro (cópias via BLOODY_THEME_DIR), em 1280x800 e estreito, com quadros no meio das animações. Compare com "Validação por funcionalidade" do DESIGN.md e repita até ficar bom. PNGs finais em docs/shots/<fatia>/, menos de 2 MB.
- Todos os estados: vazio, carregando, erro, desabilitado, foco por teclado, texto longo. pt-BR e en.
- Rolagem e digitação abaixo de um quadro de 100 Hz com o modo de volume do demo.

**Máquina** (dividida por todos)
- `/tmp` é RAM. Bancos do compilador vão em `/work/bloody-wt/.db/<fatia>` (`blood --db`), um por fatia; saídas de build e PNG de rascunho em `/work/bloody-wt/.out/<fatia>`.
- No máximo dois builds por agente ao mesmo tempo. Apague o que não usa mais.

**Limites**
- Só contas demo. Nada de contas, config, cache, keyring ou tema reais, nem rede. Janela só headless ou em tools/nested.sh. Pare só os processos que você abriu.
- Rode também um `build`, não só `check`. Checagens de cerca de um minuto, as independentes em paralelo. Testes só para função pura difícil.
- Sem comentário no código, salvo motivo que o código não mostra.

**Resposta final**, até 30 linhas: o que o usuário já consegue fazer, linhas não feitas e o motivo, lista de PNGs, tempos, o que ainda não agrada.
