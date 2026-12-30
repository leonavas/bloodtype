# Nome e marca

- Nome: **Bloodtype** (2026-12-30; antes, Bloody Chat). Tipo sanguíneo, e *type* também é digitar. Na marca, em minúsculas.
- Marca: meio círculo (WhatsApp) e meio quadrado (Slack) em papel recortado (`papel/metades.png`).
- Cor: vermelho sangue, `#D31113` (claro `#F52A2C`, escuro `#6C0306`, creme `#FFF3EC`). Parte do `#DC1F3A` do Blood, sem o rosa.
- Fonte do nome: Unbounded, peso 600 (`fontes/unbounded.ttf`, licença OFL em `fontes/unbounded-OFL.txt`).
- Logo com o nome: `logo.svg` (fundo claro) e `logo-escuro.svg` (fundo escuro).
- Capa: `../readme/capa.webp` (README) e `../readme/social.jpg` (1280x640, para o cartão de link do GitHub). `gerar.py` escreve a frase sobre `papel/capa.webp`, a arte sem ela.
- As pastas de dados e o keyring continuam `bloody-chat`, para não perder as contas.

## Ícone

`gerar.py` grava `icone/`, `assets/bloodtype.svg` (a arte, para o lançador e as notificações), `plugin/assets/color.svg` e `plugin/assets/mono.svg` (a barra).
- `assets/bloodtype.svg.tpl`: o ícone nas cores do tema do Omarchy (conjunto `papercraft`). `tools/install.sh` copia e redesenha. No conjunto `original` aparece a arte vermelha.
- 48 px ou mais: a arte. 16, 24 e 32 px: formas chapadas (`icone/icone-pequeno.svg`).
- O leitor de SVG do Qt ignora `clipPath`. Por isso as folhas saem já recortadas.
