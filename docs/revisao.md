# Revisão final

Fonte: revisores que não escreveram o código. PNGs em `/work/bloody-wt/.out/review/p/`, roteiros em `/work/bloody-wt/.out/review/s/`.

## Navegação e telas (build de 17:15)

| # | Problema | Decisão | Dono | Estado |
|---|---|---|---|---|
| N1 | Later e Starred vazios com a lista fina (`app/pages/pages.blood:341`); DMs finas sem botão de abrir | `thin_head` em toda página de coluna, portraits de autor | paginas | feito |
| N2 | Filtro Menções não traz WhatsApp ("Projeto Casa Lume") | achar a causa em `Store.mentions` / pkg/wa | palette | feito |
| N3 | Home fina do Slack é uma coluna de `#` iguais | quadrado tingido com 1 ou 2 letras, badge no canto | inbox | feito |
| N4 | Foco de teclado igual ao hover | anel de 2 px no acento, com afastamento | base | aberto |
| N5 | Abrir perfil em 1280 colapsa a lista | painel encolhe até 340 antes de colapsar | base | aberto |
| N6 | O portrait não cresce até o perfil; primeira troca do rodapé pisca iniciais | nó compartilhado no perfil; decodificar o portrait de cada conta no início | paginas | feito |
| N7 | Botão primário desligado 1,43:1; "Adicionar canais" 1,89:1 | chapa neutra com `t.soft`; `t.soft` no texto | base, inbox | inbox feito, base aberto |
| N8 | Ctrl+K: `in:general latency` vazio; Enter abre não lida; ações cortadas em 760 | aceitar o modificador no espaço; Enter volta à conversa anterior, como no DESIGN; em 760 só o portrait da conta | palette | feito |
| N9 | Mesma conta com nomes diferentes; rodapé repete o nome | `bloody.base.label` em tudo; 2ª linha só telefone ou status | paginas, dialogos | feito |
| N10 | Shift+Esc no inbox marca tudo como lido sem volta | toast com Desfazer, comando sai só depois | inbox | feito |
| N11 | Pequenos: cartão de hover, ponto de silenciada na lista fina | medir em 3 linhas e pôr a conta; mostrar o ponto | inbox | feito |
| N12 | Pequenos: cartões de Pessoas, seletor de hora, corte das listas, "Counts for the whole app", busca dupla no perfil | conforme a revisão | dialogos, paginas | feito |

## Conversa e mídia (build a171882)

PNGs e roteiros em `/work/bloody-wt/.out/review2/`.

| # | Problema | Decisão | Dono | Estado |
|---|---|---|---|---|
| C1 | Clique em lugar vazio leva ao fim da conversa (`app/chat/chat.blood:327`, `499`) | a caminhada por teclas só começa com foco vindo do teclado | conversa | feito |
| C2 | Texto digitado se perde depois de Esc no menu ou na barra de reações | o foco volta ao composer | conversa | feito, também ao sair da seleção |
| C3 | Toast cobre a mensagem que falhou; centrado na janela | sem toast quando a linha já mostra a falha; senão, centrado na conversa e fora da última linha | conversa, base | feito na conversa: a linha mostra o motivo, Tentar de novo, Editar e Descartar; falta a posição do toast (base) |
| C4 | Telefone "+55 20 9 000 0-0 102" (`app/base/lang.blood:188`) | `phone()` usa só os dígitos; não repetir o número | conversa | feito |
| C5 | Prévia de PDF cortada (`app/content/files.blood:176`) | proporção da miniatura, alinhada ao topo | conteudo | feito |
| C6 | Vídeo redondo perde o círculo nas bordas | recortar pelo retângulo original e depois pela área visível | conteudo | feito (`patches/ui-round-clip.patch`; vale para toda imagem em moldura redonda) |
| C7 | Figurinha que falha é uma caixa vazia (`app/content/media.blood:136`) | mesma marca de repetir do vídeo | conteudo | feito (baixar, e repetir depois da falha) |
| C8 | Balões: faixa de não lidas encosta no balão; legenda mais larga que a foto; tiques azuis sobre foto no tema claro | 8 px; limitar à largura da foto; tiques claros e sombra recortada | conversa | feito; tiques claros sobre foto própria sem legenda não vistos na tela |

Falta ver: larguras 2150, 1280 e 760, página Arquivos, lista fina, movimento reduzido, envio e cancelamento de anexos, voz, figurinhas, progresso de download, seleção, seletores de data dos apps, teclado nas mensagens.

Visto por conteudo depois da revisão: página Arquivos em 2150 e 760, envio de anexo com progresso, cancelamento e falha, download com progresso, cancelamento e falha, falha no visualizador, seletores de data, hora e lista dos apps, estrela e encaminhar no visualizador, abertura do visualizador com `--reduced`.
