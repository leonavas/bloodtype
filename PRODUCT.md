# Bloodtype

Fonte: pedido do dono (2026-12-24). Itens marcados (suposição) não foram confirmados por ele.

## Produto
Cliente desktop nativo que junta vários Slacks e vários WhatsApps em um único inbox. Sucede `../omaslack` e `../omawhats` e precisa ter todas as funcionalidades dos dois, sem exceção.

## Usuário
Pessoa técnica que usa Omarchy o dia todo, com teclado, em pt-BR ou inglês, com trabalho no Slack e vida pessoal no WhatsApp. (suposição) O app fica aberto o dia inteiro, em tile ou no scratchpad.

## Trabalho principal
Ver o que chegou, de qualquer rede, e responder sem trocar de app. Modo: Operate.

## Requisitos fixos
- Inbox único por recência. A rede de cada conversa é reconhecível sem leitura.
- Portrait redondo = WhatsApp. Portrait quadrado de canto arredondado = Slack. Um ícone pequeno da rede reforça.
- Clicar no portrait abre o perfil, como nos apps de origem.
- O rodapé esquerdo mostra o perfil da conta dona da conversa aberta e troca com ela.
- Configurações das duas redes no mesmo lugar.
- N contas de cada rede ao mesmo tempo.
- Tema, fonte e cores vêm do tema atual do Omarchy e mudam ao vivo.
- Ctrl+K excelente: é um dos pontos centrais do app.
- A lista lateral colapsa até sobrar só a coluna de portraits.
- Refinado, animado e rápido.

## Stack
Linguagem Blood (`pkg/ui`, GPU nativo). Processos auxiliares só para a rede: [rustzap](https://github.com/leonavas/rustzap), em Rust, MPL-2.0 (WhatsApp), e transport Python (Slack).

## Plataforma
Linux, Omarchy (Hyprland, Wayland).

## Anti-objetivos
- Dois apps lado a lado dentro de uma janela.
- Menor denominador comum: nenhuma rede perde função porque a outra não a tem.
- Paleta própria que ignora o tema.
