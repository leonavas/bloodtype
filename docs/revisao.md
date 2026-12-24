# Revisão final

Fonte: revisores que não escreveram o código. PNGs em `/work/bloody-wt/.out/review/p/`, roteiros em `/work/bloody-wt/.out/review/s/`.

## Navegação e telas (build de 17:15)

| # | Problema | Decisão | Dono | Estado |
|---|---|---|---|---|
| N1 | Later e Starred vazios com a lista fina (`app/pages/pages.blood:341`); DMs finas sem botão de abrir | `thin_head` em toda página de coluna, portraits de autor | paginas | feito |
| N2 | Filtro Menções não traz WhatsApp ("Projeto Casa Lume") | achar a causa em `Store.mentions` / pkg/wa | palette | aberto |
| N3 | Home fina do Slack é uma coluna de `#` iguais | quadrado tingido com 1 ou 2 letras, badge no canto | inbox | aberto |
| N4 | Foco de teclado igual ao hover | anel de 2 px no acento, com afastamento | base | aberto |
| N5 | Abrir perfil em 1280 colapsa a lista | painel encolhe até 340 antes de colapsar | base | aberto |
| N6 | O portrait não cresce até o perfil; primeira troca do rodapé pisca iniciais | nó compartilhado no perfil; decodificar o portrait de cada conta no início | paginas | feito |
| N7 | Botão primário desligado 1,43:1; "Adicionar canais" 1,89:1 | chapa neutra com `t.soft`; `t.soft` no texto | base, inbox | aberto |
| N8 | Ctrl+K: `in:general latency` vazio; Enter abre não lida; ações cortadas em 760 | aceitar o modificador no espaço; Enter volta à conversa anterior, como no DESIGN; em 760 só o portrait da conta | palette | aberto |
| N9 | Mesma conta com nomes diferentes; rodapé repete o nome | `bloody.base.label` em tudo; 2ª linha só telefone ou status | paginas, dialogos | feito em profile e footer; falta dialogos |
| N10 | Shift+Esc no inbox marca tudo como lido sem volta | toast com Desfazer, comando sai só depois | inbox | aberto |
| N11 | Pequenos: cartão de hover, ponto de silenciada na lista fina | medir em 3 linhas e pôr a conta; mostrar o ponto | inbox | aberto |
| N12 | Pequenos: cartões de Pessoas, seletor de hora, corte das listas, "Counts for the whole app", busca dupla no perfil | conforme a revisão | dialogos, paginas | busca dupla feita; resto em dialogos |
