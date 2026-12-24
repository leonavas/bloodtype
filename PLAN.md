# Plano e estado

Retomada: leia PRODUCT.md, DESIGN.md, ARCHITECTURE.md, este arquivo e depois só os docs da fatia atual.

## Onda 0: reconhecimento (em andamento)
- [x] docs/features/whatsapp.md (690 linhas) e whatsapp-bridge.md (42 comandos)
- [x] helpers/whatsapp: bridge copiado do omawhats 0.3.9
- [x] helpers/demo: bridge e transport falsos. No demo, o nome do app é `bloody-chat-demo` (BLOODY_CHAT_APP)
- [x] docs/features/slack.md (1112 linhas)
- [x] docs/features/slack-core.md (101 métodos, 55 eventos)
- [x] docs/blood/cookbook.md e capabilities.md; workspace Blood na raiz, spike/ com exemplos
- [x] PRODUCT.md e DESIGN.md v1

- [x] helpers/slack: transport e login próprios, testados offline

## Matriz
`docs/features/status.tsv` liga cada linha dos inventários a uma fatia. `tools/matrix.py report|list|set`. Uma fatia fecha quando não sobra `todo` nem `done`, só `ok` (validado no demo) ou `na` com nota.

## Onda 1: base (em andamento)
- [x] pkg/model e pkg/store (23 testes; busca em 10 mil itens 0,18 ms; 1 evento em 10 mil passa de 0,2 ms)
- [x] pkg/wa: 42 comandos, 38 eventos, só contra o demo; falta testar com o bridge real
- [x] F07 Ctrl+K na main: busca mediana 0,5 ms por tecla com 10 mil pessoas. Falta refazer PNGs e medir de novo depois da junção
- [ ] pkg/native: limite de tamanho por linha em Child.lines
- [x] pkg/slacktext: textos das duas redes, núcleo do composer, emoji (30 testes, 4.720 vetores)
- [x] pkg/slack: 101 métodos, 55 eventos, só contra o demo; falta testar com o transport e o login reais
- [ ] Slack não tem player de áudio: usar mpv no app (F09)
- [x] F05 composer em pkg/composer: na main, 145 de 152 linhas done
- [ ] montar o composer em app/write, conversa e thread (agente texto)
- [x] pkg/kit, shell, i18n, lista colapsável, rodapé, com dados inventados (74 linhas done)
- [x] app lê o store com os adapters reais no demo; conversa virtualizada (p99 2,1 ms com 10 mil mensagens). `./preview.sh` abre a prévia, `tools/preview.sh` a recompila
- [ ] resto da F00, janela ao vivo e testes da conversa (agente kit)
- [ ] digitar acentos na janela real (fcitx não testado) e tocar o touchpad: precisa do dono

- [x] F01 contas: na main, 71 linhas done; roteiro em docs/teste-real.md
- [x] F01 resto na main. A mudança no bridge passou em go vet, mas nunca foi compilada em binário nem rodou
- [ ] Desempenho: com a máquina carregada, p99 13 ms e pior quadro 62 ms com 10 mil mensagens; medir com a máquina livre (agente kit)
- [x] F12, F13, F14 na main. Instalar: `tools/install.sh --bar` (só o dono roda). Nunca rodou uma atualização nem o build do install
- [x] F02 inbox, rail e contas na main; faltam 7 linhas

## Onda 2: fatias em paralelo (em andamento)
Briefing comum: docs/slice-brief.md. Worktrees em /work/bloody-wt, branch slice/<nome>.

| Branch | Fatias |
|---|---|
| base | F00, encaixe das views, conversa virtualizada |
| palette | F07 Ctrl+K |
| composer | F05 |
| contas | F01 |
| sistema | F12, F13, F14 |
| inbox | F02 |
| conversa | F03 |
| conteudo | F04, F09 |
| paginas | F06, F08 |
| dialogos | F10, F11 |

## Onda 3: juntar e validar
Em clone novo, registrar os drivers de merge (`tools/merge.py`, ver .gitattributes): `git config merge.matrix.driver "python3 $PWD/tools/merge.py matrix %O %A %B"` e o mesmo para `workspace`.

Juntar um branch por vez na main, build e PNG a cada junção; revisão independente por fatia (critérios do DESIGN.md) e devolução ao agente até passar; teste com contas reais junto com o dono; status.tsv junta pelo melhor estado de cada linha.

## Decisões
- Mudança própria no bridge Go: eventos de relógio errado, cliente desatualizado e banimento temporário. Registrar em helpers/whatsapp/README.md.
- Defeitos do omaslack que corrigimos: aba Arquivadas do Later vazia, "Convidar pessoas" que ignora o workspace escolhido, menção a grupo que mostra o id cru.
- Barra: plugin QML mínimo que conversa com o app, porque a barra do Omarchy é Quickshell.
- WhatsApp: compilar o bridge uma vez e rodar o binário direto, um processo por conta, com trava por diretório. Chave de tudo: (conta, conversa, mensagem). Ao tocar áudio em uma conta, parar as outras.
- Defeitos do omawhats que corrigimos em vez de copiar: busca sem teclado, clique na waveform que não busca a posição, favoritas do painel sem filtro por conversa, atalhos fora da lista de atalhos. O resto de "Behaviors to decide on" fica igual ao original.
- helpers/slack: cópia do transport.py e Login.qml com nome próprio (não divide keyring nem cache com o omaslack). Um processo por workspace, mais um para keyring e login.
- Não portar como está (ver slack-core.md): merge de histórico (usar lista de spans por conversa), retry automático em escrita (duplica envio; usar uma fila por conversa ou thread), esquemas de link sem filtro, renovação de workspace expirado.
- Ctrl+K e lista colapsável são fatias próprias, com meta de desempenho medida (pedido do dono).
- Helpers de rede ficam em Go e Python: o TLS do Blood é pré-alfa sem auditoria, e o protocolo do WhatsApp depende do whatsmeow.
- Desenvolvimento e verificação visual só com dados demo. Nenhum agente usa contas reais.
- Sessões dos apps atuais não são tocadas; o login no app novo é separado.

## Queda vista pelo dono (24/12)
- Configurações > Idioma: menu com largura mínima acima de 420 (`Fit.size` em pkg/kit/menu.blood). Corrigida em 2981e81. Reproduzida no binário antigo em 2150x870.
- `tools/fuzz.py SEED W H FILE` gera um roteiro aleatório para `--script`. Rodar com `xdg-open` e `omarchy-launch-browser` falsos no PATH. Não achou essa queda: na revisão final, abrir também cada menu e diálogo em 2150x870 e em janela estreita.

## Ponto em 24/12, 6a15594
- Na main: contas, Ctrl+K, inbox, sistema, diálogos, conversa, mídia (parte), páginas e perfil. Matriz: 1.563 done, 13 na, 265 todo.
- Ainda com agentes: slice/conteudo (F04 e F09; a maior parte já está na main, as linhas da matriz não), slice/composer (final do F05), slice/base (quadros lentos, regra de cantos), slice/conversa (teclas de mensagem, preferências, W-198).
- Depois: revisão final pelos 8 pontos do DESIGN.md (claro, escuro, largo, estreito, menus e diálogos todos), tempos com a máquina livre, decidir F15, teste real com o dono (docs/teste-real.md).

## Segurança dos testes (24/12)
- Um roteiro do composer gravou cerca de 2 s do microfone do dono (descartado). As rodadas do `tools/fuzz.py` das 17:00 provavelmente também o abriram; ficou um arquivo de 0 byte em `$XDG_RUNTIME_DIR/bloody-chat-composer`.
- Desde 2329964, com `--script` o app usa um tom gerado, e não lê a área de transferência nem abre seletor, navegador ou mpv. Não remover essa trava.
- slice/base, slice/composer e slice/contas estão na main. Faltam slice/conteudo e os últimos commits de slice/conversa.
- d1c6292: slice/conversa e slice/palette na main. Só slice/conteudo falta. Revisão final começou (navegação e telas; depois conversa e mídia).
- `resize` em roteiro sem janela não chega ao layout: usar `--size`.

## Ponto em 24/12, a7b825c: pronto para o teste real
- Todos os branches na main. Matriz: 1.822 done, 19 na, 0 todo. docs/revisao.md sem linha aberta. Prévia em a7b825c.
- Testes: store 28 (29 com o último), slack 24 (25), wa 8, composer 9, slacktext 71; demo check 0 problemas.
- Tempos (carga 6): rolar 10.000 mensagens mediana 1,2 ms, p99 2,7, máx 7,8. Passeio por telas mediana 1,3 a 1,4, p99 3,3, máx 14,5 a 17,4 (primeira abertura de uma tela). Digitar mediana 1,4, p99 3,2, máx 13,6. Ctrl+K com 10.000 pessoas: busca 0,5 a 0,7 ms, máx 2,0; tecla até o quadro máx 3,2.
- Aberto: primeiro quadro de cada tela acima de 10 ms; etiqueta flutuante do dia cobre aviso de grupo; cancelar download do WhatsApp não para a transferência (falta comando na bridge); "ler tudo" pela barra sem teste em janela real.
- Só o dono testa: fcitx, touchpad, pinça, soltar arquivo, microfone, contas reais (docs/teste-real.md), instalação.
