# NexusGuard

Bot de moderação completo para grupos do Telegram, inspirado em bots como GroupHelp.

## Funcionalidades

- **Moderação**: `/ban`, `/unban`, `/kick`, `/mute`, `/unmute`
- **Sistema de Warns**: `/warn`, `/unwarn`, `/warns` com limite configurável
- **Welcome**: Mensagem de boas-vindas personalizável
- **Anti-Flood**: Proteção automática contra flood
- **Regras**: `/rules` e `/setrules`
- **Configurações**: `/settings` com menu interativo
- **Extras**: `/info`, `/admins`, `/ping`, `/del`

## Instalação

1. Clone o repositório:
```bash
git clone https://github.com/maiconlocking-prog/NexusGuard.git
cd NexusGuard
```

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure o bot:
```bash
cp .env.example .env
```

Edite o `.env` e coloque:
- `BOT_TOKEN` → token do @BotFather
- `OWNER_ID` → seu ID do Telegram (pode pegar com @userinfobot)

5. Rode o bot:
```bash
python main.py
```

## Como usar

1. Adicione o bot no seu grupo
2. Torne-o **administrador** com permissões de:
   - Deletar mensagens
   - Banir usuários
   - Restringir membros
3. Use `/settings` para configurar
4. Use `/help` para ver todos os comandos

## Estrutura

```
NexusGuard/
├── main.py              # Entrada principal
├── config.py            # Configurações
├── requirements.txt
├── .env.example
├── database/
│   └── db.py            # Banco SQLite
├── handlers/
│   ├── start.py
│   ├── moderation.py
│   ├── welcome.py
│   ├── group.py
│   └── antiflood.py
└── utils/
    └── admin.py
```

## Comandos principais

| Comando       | Descrição                          |
|---------------|------------------------------------|
| `/ban`        | Bane o usuário                     |
| `/mute 30m`   | Silencia por 30 minutos            |
| `/warn`       | Dá um aviso                        |
| `/setwelcome` | Define mensagem de boas-vindas     |
| `/setrules`   | Define as regras do grupo          |
| `/settings`   | Abre o painel de configurações     |

## Licença

MIT — use e modifique livremente.
