# Primeiro teste com contas reais

Só com o dono presente. Abrir com `./abrir.sh` (o binário que `tools/preview.sh` compila, sem `--demo`).

Contas do Slack que já estão no omaslack: `tools/import_omaslack.py`, com o app fechado. O omaslack não muda, e os dois usam a mesma sessão.

1. Precisa de mise ou Go, qt6-webengine e keyring desbloqueado. A tela de boas-vindas aparece.
2. WhatsApp: esperar a compilação (log em `~/.local/share/bloody-chat/bin/build.log`; baixa cerca de 700 MB), ler o QR, conferir nome, foto, sincronização e o aparelho listado no celular.
3. Slack: entrar pela janela. `~/.config/bloody-chat/accounts.json` deve ter `"vault":"keyring"`, nenhum token e modo 600.
4. Reiniciar: as contas voltam sem login. Adicionar a segunda conta de cada rede.
5. Desligar e ligar a rede: aviso e recuperação. Remover o aparelho no celular: só aquela conta pede login.
6. Remover uma conta com "manter" e trazer de volta. Por fim, "apagar" uma: some do keyring e do disco, e no WhatsApp o aparelho some do celular.
