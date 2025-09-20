import telebot
from telebot import types
import threading
import time
from datetime import datetime, date
from config import Config
from bot_telegram.app.models import db, BotUser, BotGroup, BotMessage, BotButton, BotStats, BotConfig

class TelegramBot:
    def __init__(self, app=None):
        self.bot = telebot.TeleBot(Config.BOT_TOKEN)
        self.app = app
        self.setup_handlers()
        
    def setup_handlers(self):
        """Configura todos os handlers do bot"""
        
        @self.bot.message_handler(commands=['start'])
        def handle_start(message):
            self.handle_start_command(message)
            
        @self.bot.message_handler(commands=['help'])
        def handle_help(message):
            self.handle_help_command(message)
            
        @self.bot.message_handler(commands=['admin'])
        def handle_admin(message):
            self.handle_admin_command(message)
            
        @self.bot.callback_query_handler(func=lambda call: True)
        def handle_callback(call):
            self.handle_callback_query(call)
            
        @self.bot.message_handler(func=lambda message: True)
        def handle_all_messages(message):
            self.handle_general_message(message)
    
    def register_user(self, message):
        """Registra ou atualiza usuário no banco de dados"""
        if not self.app:
            return
            
        with self.app.app_context():
            user = BotUser.query.filter_by(telegram_id=message.from_user.id).first()
            
            if not user:
                user = BotUser(
                    telegram_id=message.from_user.id,
                    username=message.from_user.username,
                    first_name=message.from_user.first_name,
                    last_name=message.from_user.last_name
                )
                db.session.add(user)
            else:
                user.username = message.from_user.username
                user.first_name = message.from_user.first_name
                user.last_name = message.from_user.last_name
                user.last_interaction = datetime.utcnow()
            
            db.session.commit()
    
    def register_group(self, message):
        """Registra grupo no banco de dados"""
        if not self.app or message.chat.type == 'private':
            return
            
        with self.app.app_context():
            group = BotGroup.query.filter_by(telegram_id=message.chat.id).first()
            
            if not group:
                group = BotGroup(
                    telegram_id=message.chat.id,
                    title=message.chat.title,
                    type=message.chat.type
                )
                db.session.add(group)
                db.session.commit()
    
    def create_main_menu(self):
        """Cria o menu principal com botões inline"""
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        # Botões baseados na imagem
        btn_alugar = types.InlineKeyboardButton("🏠 Alugar para o seu Grupo", callback_data="alugar_grupo")
        btn_funcoes = types.InlineKeyboardButton("🔧 Funções", callback_data="funcoes")
        btn_novidades = types.InlineKeyboardButton("⭐ Novidades", callback_data="novidades")
        btn_painel = types.InlineKeyboardButton("🟣 PAINEL WEB", callback_data="painel_web")
        btn_atendimento = types.InlineKeyboardButton("💬 Atendimento", callback_data="atendimento")
        btn_individual = types.InlineKeyboardButton("👤 Individual", callback_data="individual")
        
        markup.add(btn_alugar, btn_funcoes)
        markup.add(btn_novidades, btn_painel)
        markup.add(btn_atendimento, btn_individual)
        
        return markup
    
    def handle_start_command(self, message):
        """Handler para comando /start"""
        self.register_user(message)
        self.register_group(message)
        
        welcome_text = self.get_message_content('welcome', Config.WELCOME_MESSAGE)
        markup = self.create_main_menu()
        
        self.bot.send_message(
            message.chat.id,
            welcome_text,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_help_command(self, message):
        """Handler para comando /help"""
        help_text = self.get_message_content('help', Config.HELP_MESSAGE)
        markup = self.create_main_menu()
        
        self.bot.send_message(
            message.chat.id,
            help_text,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_admin_command(self, message):
        """Handler para comando /admin"""
        admin_text = f"""
🔐 <b>Painel de Administração</b>

Para acessar o painel web de administração, clique no botão abaixo:

🌐 <b>URL:</b> http://localhost:5000/admin

👤 <b>Usuário:</b> {Config.ADMIN_USERNAME}
🔑 <b>Senha:</b> {Config.ADMIN_PASSWORD}
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_painel = types.InlineKeyboardButton("🟣 Acessar Painel Web", callback_data="painel_web")
        markup.add(btn_painel)
        
        self.bot.send_message(
            message.chat.id,
            admin_text,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_callback_query(self, call):
        """Handler para callbacks dos botões inline"""
        try:
            if call.data == "alugar_grupo":
                self.handle_alugar_grupo(call)
            elif call.data == "funcoes":
                self.handle_funcoes(call)
            elif call.data == "novidades":
                self.handle_novidades(call)
            elif call.data == "painel_web":
                self.handle_painel_web(call)
            elif call.data == "atendimento":
                self.handle_atendimento(call)
            elif call.data == "individual":
                self.handle_individual(call)
            elif call.data == "voltar_menu":
                self.handle_voltar_menu(call)
            
            # Responde ao callback para remover o loading
            self.bot.answer_callback_query(call.id)
            
        except Exception as e:
            print(f"Erro no callback: {e}")
            self.bot.answer_callback_query(call.id, "Erro interno. Tente novamente.")
    
    def handle_alugar_grupo(self, call):
        """Handler para opção Alugar para o seu Grupo"""
        text = """
🏠 <b>Alugar para o seu Grupo</b>

📋 <b>Funcionalidades disponíveis:</b>
• Moderação automática
• Sistema anti-spam
• Boas-vindas personalizadas
• Comandos administrativos
• Relatórios de atividade

💰 <b>Planos disponíveis:</b>
• Básico: R$ 15/mês
• Premium: R$ 25/mês
• Enterprise: R$ 50/mês

📞 Entre em contato para mais informações!
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_contato = types.InlineKeyboardButton("📞 Entrar em Contato", callback_data="atendimento")
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_contato)
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_funcoes(self, call):
        """Handler para opção Funções"""
        text = """
🔧 <b>Funções Disponíveis</b>

🤖 <b>Comandos do Bot:</b>
• /start - Iniciar o bot
• /help - Ajuda e informações
• /admin - Painel administrativo

⚙️ <b>Funcionalidades:</b>
• Sistema de moderação
• Anti-spam inteligente
• Boas-vindas automáticas
• Estatísticas em tempo real
• Backup de configurações

🎯 <b>Recursos Premium:</b>
• Comandos personalizados
• Integração com APIs
• Relatórios avançados
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_novidades(self, call):
        """Handler para opção Novidades"""
        text = """
⭐ <b>Novidades e Atualizações</b>

🆕 <b>Última atualização:</b> 03/08/2025

✨ <b>Novos recursos:</b>
• Painel web de administração
• Sistema de estatísticas avançado
• Novos comandos de moderação
• Interface melhorada
• Suporte a múltiplos idiomas

🔄 <b>Melhorias:</b>
• Performance otimizada
• Correção de bugs
• Segurança aprimorada
• Backup automático

📅 <b>Próximas atualizações:</b>
• Sistema de plugins
• API para desenvolvedores
• Integração com redes sociais
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_painel_web(self, call):
        """Handler para opção Painel Web"""
        text = """
🟣 <b>PAINEL WEB</b>

🌐 <b>Acesse o painel de administração:</b>

📍 <b>URL:</b> http://localhost:5000/admin

👤 <b>Credenciais padrão:</b>
• Usuário: admin
• Senha: admin123

⚙️ <b>Funcionalidades do painel:</b>
• Gerenciar usuários e grupos
• Configurar mensagens personalizadas
• Visualizar estatísticas
• Configurações avançadas
• Backup e restauração

🔒 <b>Segurança:</b>
Altere as credenciais padrão após o primeiro acesso!
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_atendimento(self, call):
        """Handler para opção Atendimento"""
        text = """
💬 <b>Atendimento ao Cliente</b>

📞 <b>Canais de suporte:</b>

🔹 <b>Telegram:</b> @suporte_bot
🔹 <b>Email:</b> suporte@botcms.com
🔹 <b>WhatsApp:</b> +55 11 99999-9999

⏰ <b>Horário de atendimento:</b>
Segunda a Sexta: 9h às 18h
Sábado: 9h às 14h

🎯 <b>Tipos de suporte:</b>
• Dúvidas técnicas
• Configuração do bot
• Problemas de funcionamento
• Solicitação de recursos
• Suporte comercial

💡 <b>Dica:</b> Para suporte mais rápido, tenha em mãos o ID do seu bot e descrição detalhada do problema.
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_individual(self, call):
        """Handler para opção Individual"""
        text = """
👤 <b>Plano Individual</b>

🎯 <b>Ideal para uso pessoal!</b>

✅ <b>Incluso no plano:</b>
• Bot personalizado
• Até 100 usuários
• Suporte básico
• Atualizações automáticas
• Painel de controle

💰 <b>Preço:</b> R$ 10/mês

🎁 <b>Promoção:</b>
• 7 dias grátis para teste
• 20% de desconto no primeiro mês
• Sem taxa de setup

📋 <b>Recursos adicionais:</b>
• Comandos personalizados: +R$ 5/mês
• Integração com APIs: +R$ 10/mês
• Suporte prioritário: +R$ 15/mês
        """
        
        markup = types.InlineKeyboardMarkup()
        btn_contratar = types.InlineKeyboardButton("💳 Contratar Agora", callback_data="atendimento")
        btn_voltar = types.InlineKeyboardButton("🔙 Voltar ao Menu", callback_data="voltar_menu")
        markup.add(btn_contratar)
        markup.add(btn_voltar)
        
        self.bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_voltar_menu(self, call):
        """Handler para voltar ao menu principal"""
        welcome_text = self.get_message_content('welcome', Config.WELCOME_MESSAGE)
        markup = self.create_main_menu()
        
        self.bot.edit_message_text(
            welcome_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
            parse_mode='HTML'
        )
    
    def handle_general_message(self, message):
        """Handler para mensagens gerais"""
        self.register_user(message)
        self.register_group(message)
        
        # Resposta automática para mensagens não reconhecidas
        response = """
🤖 Olá! Não entendi sua mensagem.

Use os botões do menu abaixo para navegar pelas opções disponíveis, ou digite /help para mais informações.
        """
        
        markup = self.create_main_menu()
        self.bot.send_message(
            message.chat.id,
            response,
            reply_markup=markup
        )
    
    def get_message_content(self, key, default):
        """Busca conteúdo de mensagem personalizada no banco"""
        if not self.app:
            return default
            
        try:
            with self.app.app_context():
                message = BotMessage.query.filter_by(key=key, is_active=True).first()
                return message.content if message else default
        except:
            return default
    
    def start_polling(self):
        """Inicia o bot em modo polling"""
        print("🤖 Bot iniciado em modo polling...")
        self.bot.infinity_polling(timeout=10, long_polling_timeout=5)
    
    def start_webhook(self, webhook_url, port=5000):
        """Inicia o bot em modo webhook"""
        self.bot.remove_webhook()
        self.bot.set_webhook(url=webhook_url)
        print(f"🤖 Bot iniciado em modo webhook: {webhook_url}")