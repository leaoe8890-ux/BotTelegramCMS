# 🤖 Bot Telegram com Painel CMS

Um bot Telegram completo com painel de administração web desenvolvido em Python usando Flask e pyTelegramBotAPI.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)
![Telegram](https://img.shields.io/badge/Telegram-Bot%20API-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Características

### 🤖 Bot Telegram
- **Menu Interativo**: Botões inline personalizáveis
- **Comandos Básicos**: `/start`, `/help`, `/admin`
- **Funcionalidades Completas**:
  - 🏠 Alugar para o seu Grupo
  - 🔧 Funções
  - ⭐ Novidades
  - 🟣 Painel Web
  - 💬 Atendimento
  - 👤 Individual

### 🌐 Painel de Administração
- **Dashboard Completo**: Estatísticas em tempo real
- **Gerenciamento de Usuários**: Visualizar e controlar usuários
- **Gerenciamento de Grupos**: Controle de grupos e canais
- **Mensagens Personalizáveis**: Editor de mensagens do bot
- **Botões Customizáveis**: Criar e editar botões do menu
- **Configurações Avançadas**: Personalização completa
- **Estatísticas Detalhadas**: Gráficos e relatórios

### 💾 Banco de Dados
- **SQLite**: Banco de dados leve e eficiente
- **SQLAlchemy ORM**: Mapeamento objeto-relacional
- **Modelos Completos**: Usuários, grupos, mensagens, configurações
- **Backup Automático**: Sistema de backup integrado

## 🚀 Instalação

### Pré-requisitos
- Python 3.11 ou superior
- Token do Bot Telegram (obtido via [@BotFather](https://t.me/botfather))

### 1. Clone o Repositório
```bash
git clone https://github.com/seu-usuario/bot-telegram-cms.git
cd bot-telegram-cms
```

### 2. Instale as Dependências
```bash
pip install -r requirements.txt
```

### 3. Configure o Bot
1. Copie o arquivo `.env.example` para `.env`:
```bash
cp .env.example .env
```

2. Edite o arquivo `.env` e configure suas variáveis:
```env
# Bot Configuration
BOT_TOKEN=seu_token_do_bot_aqui

# Flask Configuration
SECRET_KEY=sua_chave_secreta_aqui
DATABASE_URL=sqlite:///bot_telegram.db

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=sua_senha_admin_aqui
```

### 4. Execute o Bot
```bash
python main.py
```

## 🎯 Uso

### Acessando o Painel Web
1. Inicie o bot com `python main.py`
2. Acesse: http://localhost:5000/admin
3. Use as credenciais configuradas no `.env`

### Comandos do Bot
- `/start` - Inicia o bot e mostra o menu principal
- `/help` - Exibe informações de ajuda
- `/admin` - Mostra informações do painel administrativo

## 📁 Estrutura do Projeto

```
bot-telegram-cms/
├── bot_telegram/
│   └── app/
│       ├── bot.py              # Lógica principal do bot
│       ├── models.py           # Modelos do banco de dados
│       └── web_panel.py        # Aplicação Flask
├── templates/                  # Templates HTML
│   ├── base.html              # Template base
│   ├── login.html             # Página de login
│   ├── dashboard.html         # Dashboard principal
│   ├── users.html             # Gerenciamento de usuários
│   ├── groups.html            # Gerenciamento de grupos
│   ├── messages.html          # Gerenciamento de mensagens
│   ├── buttons.html           # Gerenciamento de botões
│   ├── settings.html          # Configurações
│   └── stats.html             # Estatísticas
├── static/
│   ├── css/
│   │   └── admin.css          # Estilos do painel
│   └── js/
│       └── admin.js           # Scripts do painel
├── config.py                  # Configurações da aplicação
├── main.py                    # Arquivo principal
├── requirements.txt           # Dependências Python
├── .env                       # Variáveis de ambiente
└── README.md                  # Este arquivo
```

## ⚙️ Configuração Avançada

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|---------|
| `BOT_TOKEN` | Token do bot Telegram | - |
| `SECRET_KEY` | Chave secreta do Flask | - |
| `DATABASE_URL` | URL do banco de dados | `sqlite:///bot_telegram.db` |
| `ADMIN_USERNAME` | Usuário admin do painel | `admin` |
| `ADMIN_PASSWORD` | Senha admin do painel | `admin123` |

### Personalização de Mensagens

Todas as mensagens do bot podem ser personalizadas através do painel web:

1. Acesse **Mensagens** no painel
2. Edite as mensagens existentes ou crie novas
3. Use formatação HTML para estilizar as mensagens

### Criação de Botões Personalizados

1. Acesse **Botões** no painel
2. Clique em **Novo Botão**
3. Configure:
   - Texto do botão
   - Emoji (opcional)
   - Callback data
   - Posição na ordem

## 📊 Funcionalidades do Painel

### Dashboard
- Estatísticas em tempo real
- Gráficos de crescimento
- Usuários e grupos recentes
- Ações rápidas

### Gerenciamento de Usuários
- Lista completa de usuários
- Filtros e busca
- Ativação/desativação
- Exportação de dados

### Gerenciamento de Grupos
- Lista de grupos e canais
- Informações detalhadas
- Controle de status
- Estatísticas por grupo

### Mensagens Personalizáveis
- Editor de mensagens
- Preview em tempo real
- Formatação HTML
- Chaves especiais (welcome, help, etc.)

### Botões Customizáveis
- Criação de botões
- Reordenação por drag & drop
- Preview do menu
- Callbacks personalizados

### Configurações
- Configurações do bot
- Informações de contato
- Preços dos planos
- Configurações avançadas

### Estatísticas
- Gráficos interativos
- Relatórios detalhados
- Exportação de dados
- Métricas de engajamento

## 🔧 Desenvolvimento

### Adicionando Novas Funcionalidades

1. **Novo Comando do Bot**:
```python
@self.bot.message_handler(commands=['novo_comando'])
def handle_novo_comando(message):
    # Sua lógica aqui
    pass
```

2. **Nova Rota do Painel**:
```python
@app.route('/admin/nova_funcionalidade')
@login_required
def nova_funcionalidade():
    return render_template('nova_funcionalidade.html')
```

3. **Novo Modelo de Dados**:
```python
class NovoModelo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # Seus campos aqui
```

### Estrutura de Callbacks

Os callbacks dos botões seguem o padrão:
- `alugar_grupo` - Informações sobre aluguel
- `funcoes` - Lista de funcionalidades
- `novidades` - Últimas atualizações
- `painel_web` - Link para o painel
- `atendimento` - Contato para suporte
- `individual` - Plano individual
- `voltar_menu` - Voltar ao menu principal

## 🐛 Solução de Problemas

### Bot não responde
1. Verifique se o token está correto no `.env`
2. Confirme se o bot está iniciado
3. Verifique os logs em `bot.log`

### Painel não carrega
1. Verifique se a porta 5000 está livre
2. Confirme as credenciais de admin
3. Verifique se o Flask está rodando

### Erro de banco de dados
1. Delete o arquivo `bot_telegram.db`
2. Reinicie o bot para recriar as tabelas
3. Verifique as permissões de escrita

## 📝 Logs

O sistema gera logs automáticos em:
- `bot.log` - Logs gerais do sistema
- Console - Logs em tempo real

## 🔒 Segurança

### Recomendações
1. **Altere as credenciais padrão** após a instalação
2. **Use HTTPS** em produção
3. **Configure firewall** para proteger a porta 5000
4. **Faça backups regulares** do banco de dados
5. **Mantenha as dependências atualizadas**

### Configurações de Produção
```env
SECRET_KEY=chave_muito_segura_e_aleatoria
ADMIN_PASSWORD=senha_forte_e_unica
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🆘 Suporte

- **Documentação**: Este README
- **Issues**: [GitHub Issues](https://github.com/seu-usuario/bot-telegram-cms/issues)
- **Telegram**: @seu_usuario_telegram
- **Email**: seu_email@exemplo.com

## 🎉 Agradecimentos

- [pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI) - Biblioteca para Bot API
- [Flask](https://flask.palletsprojects.com/) - Framework web
- [Bootstrap](https://getbootstrap.com/) - Framework CSS
- [Chart.js](https://www.chartjs.org/) - Biblioteca de gráficos
- [Font Awesome](https://fontawesome.com/) - Ícones

---

⭐ **Se este projeto foi útil para você, considere dar uma estrela no GitHub!**