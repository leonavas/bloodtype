# Direção de design (proposta v1)

## Tese
**A forma é a rede.** Círculo é WhatsApp, quadrado arredondado é Slack, em todo portrait do app: lista, mensagem, rodapé, perfil, notificação. A cor continua livre para o tema e para o estado.

## Estrutura
| Zona | Conteúdo |
|---|---|
| Rail | Inbox no topo; depois cada conta com sua forma e badge; destinos da conta ativa; adicionar conta; configurações |
| Lista | Inbox unificado, ou a casa nativa da conta selecionada (seções e canais no Slack; filtros, arquivadas e favoritas no WhatsApp) |
| Rodapé da lista | Identidade da conta dona da conversa aberta: portrait, nome, status, presença; clique abre o menu da conta |
| Conversa | Cabeçalho, mensagens, composer. Mesmo esqueleto, conteúdo por capacidade da rede |
| Painel direito | Perfil, thread, detalhes, busca, mídia |

- Filtros do inbox: Tudo, Não lidas, Menções, Diretas, Grupos e canais, por rede.
- Linha do inbox: portrait na forma da rede, selo pequeno da rede, nome, prévia, hora, badge. Com mais de uma conta da mesma rede, o nome da conta aparece discreto.
- WhatsApp mantém balões e papel de parede; Slack mantém linhas planas, threads e hover actions. Cabeçalho, composer, menus, painel, reações e estados são os mesmos componentes.

## Cor
Tudo derivado do tema: fundo, segunda camada neutra (rail e lista), texto, texto suave, borda, acento. Acento só para seleção, ação primária e não lidas. Texto normal com contraste mínimo de 4.5:1, corrigido em runtime quando o tema não chega.

## Tipografia
Fonte do Omarchy, uma família, escala fixa com razão próxima de 1.15. Números tabulares em hora e badge.

## Movimento
| Momento | Comportamento |
|---|---|
| Autoral: troca de rede | O portrait do rodapé muda de círculo para quadrado (raio em spring) enquanto nome e status trocam |
| Mensagem nova | A linha sobe para o topo do inbox em spring; as outras cedem espaço |
| Envio | A mensagem sai do composer e assenta na conversa; o estado muda no lugar |
| Portrait para perfil | O mesmo portrait cresce até o painel (elemento compartilhado) |
| Reação | Pop curto só na reação nova |
| Rotina | 100 a 200 ms, saída mais rápida que entrada, sem bounce |

Regras: input nunca espera animação; toda animação é interrompível; loops param com a janela oculta; movimento reduzido troca deslocamento por fade.

## Delight
Só onde há significado: inbox zerado, primeira conta conectada, reconexão, upload concluído, reação recebida (flutua do ícone na barra, como no omaslack).

## Validação por funcionalidade
Cada fatia só fecha quando a resposta é sim para tudo:
1. Todas as linhas do inventário daquela fatia existem e funcionam no modo demo.
2. A rede é reconhecível em 1 segundo, sem ler.
3. Hover, foco, pressionado, desabilitado, carregando, vazio e erro existem.
4. Funciona só com teclado.
5. Contraste ok em um tema escuro e em um claro.
6. A animação explica algo; sem ela, algo se perde.
7. Quadro dentro de 8 ms com 10 mil mensagens.
8. Textos em pt-BR e en, sem corte.
Se falhar, a fatia volta para iteração e o motivo fica no PLAN.md.
