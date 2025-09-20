#!/usr/bin/env python3
"""
Bot Telegram com Painel CMS
Arquivo principal de execução
"""

import os
import sys
import threading
import time
from datetime import datetime, date
import signal
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Importar módulos do projeto
try:
    from config import Config
    from bot_telegram.app.models import db, BotUser, BotGroup, BotStats
    from bot_telegram.app.bot import TelegramBot
    from bot_telegram.app.web_panel import create_app
except ImportError as e:
    logger.error(f"Erro ao importar módulos: {e}")
    logger.error("Certifique-se de que todas as dependências estão instaladas: pip install -r requirements.txt")
    sys.exit(1)

class BotManager:
    """Gerenciador principal do bot e painel web"""
    
    def __init__(self):
        self.bot = None
        self.app = None
        self.bot_thread = None
        self.web_thread = None
        self.running = False
        
    def create_flask_app(self):
        """Cria a aplicação Flask"""
        try:
            self.app = create_app()
            logger.info("✅ Aplicação Flask criada com sucesso")
            return self.app
        except Exception as e:
            logger.error(f"❌ Erro ao criar aplicação Flask: {e}")
            raise
    
    def create_telegram_bot(self):
        """Cria o bot do Telegram"""
        try:
            if not Config.BOT_TOKEN or Config.BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
                raise ValueError("Token do bot não configurado. Configure BOT_TOKEN no arquivo .env")
            
            self.bot = TelegramBot(self.app)
            logger.info("✅ Bot Telegram criado com sucesso")
            return self.bot
        except Exception as e:
            logger.error(f"❌ Erro ao criar bot Telegram: {e}")
            raise
    
    def update_daily_stats(self):
        """Atualiza estatísticas diárias"""
        try:
            with self.app.app_context():
                today = date.today()
                
                # Verificar se já existe estatística para hoje
                stat = BotStats.query.filter_by(date=today).first()
                
                if not stat:
                    stat = BotStats(date=today)
                    db.session.add(stat)
                
                # Atualizar estatísticas
                stat.total_users = BotUser.query.count()
                stat.active_users = BotUser.query.filter(
                    BotUser.last_interaction >= datetime.utcnow() - timedelta(days=7)
                ).count()
                stat.new_users = BotUser.query.filter(
                    BotUser.created_at >= datetime.combine(today, datetime.min.time())
                ).count()
                stat.total_groups = BotGroup.query.count()
                
                db.session.commit()
                logger.info(f"📊 Estatísticas atualizadas para {today}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao atualizar estatísticas: {e}")
    
    def stats_updater(self):
        """Thread para atualizar estatísticas periodicamente"""
        while self.running:
            try:
                self.update_daily_stats()
                # Atualizar a cada hora
                time.sleep(3600)
            except Exception as e:
                logger.error(f"❌ Erro no atualizador de estatísticas: {e}")
                time.sleep(60)  # Tentar novamente em 1 minuto
    
    def run_bot(self):
        """Executa o bot em thread separada"""
        try:
            logger.info("🤖 Iniciando bot Telegram...")
            self.bot.start_polling()
        except Exception as e:
            logger.error(f"❌ Erro ao executar bot: {e}")
            self.running = False
    
    def run_web(self):
        """Executa o painel web em thread separada"""
        try:
            logger.info("🌐 Iniciando painel web...")
            self.app.run(
                host='0.0.0.0',
                port=5000,
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            logger.error(f"❌ Erro ao executar painel web: {e}")
            self.running = False
    
    def start(self):
        """Inicia o bot e o painel web"""
        try:
            logger.info("🚀 Iniciando Bot Telegram CMS...")
            
            # Verificar configurações
            self.check_config()
            
            # Criar aplicação Flask
            self.create_flask_app()
            
            # Criar bot Telegram
            self.create_telegram_bot()
            
            # Marcar como executando
            self.running = True
            
            # Iniciar thread do bot
            self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
            self.bot_thread.start()
            logger.info("✅ Thread do bot iniciada")
            
            # Iniciar thread de estatísticas
            stats_thread = threading.Thread(target=self.stats_updater, daemon=True)
            stats_thread.start()
            logger.info("✅ Thread de estatísticas iniciada")
            
            # Iniciar painel web (thread principal)
            logger.info("🌐 Painel web disponível em: http://localhost:5000/admin")
            logger.info("👤 Usuário padrão: admin")
            logger.info("🔑 Senha padrão: admin123")
            logger.info("=" * 50)
            
            self.run_web()
            
        except KeyboardInterrupt:
            logger.info("⏹️ Interrompido pelo usuário")
            self.stop()
        except Exception as e:
            logger.error(f"❌ Erro fatal: {e}")
            self.stop()
            sys.exit(1)
    
    def stop(self):
        """Para o bot e o painel web"""
        logger.info("⏹️ Parando Bot Telegram CMS...")
        self.running = False
        
        if self.bot:
            try:
                self.bot.bot.stop_polling()
                logger.info("✅ Bot parado")
            except:
                pass
        
        logger.info("👋 Bot Telegram CMS finalizado")
    
    def check_config(self):
        """Verifica configurações essenciais"""
        errors = []
        
        if not Config.BOT_TOKEN or Config.BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
            errors.append("❌ BOT_TOKEN não configurado")
        
        if not Config.SECRET_KEY or Config.SECRET_KEY == 'your-secret-key-here':
            errors.append("⚠️ SECRET_KEY usando valor padrão (altere em produção)")
        
        if errors:
            logger.error("Problemas de configuração encontrados:")
            for error in errors:
                logger.error(error)
            
            if any("❌" in error for error in errors):
                logger.error("Configure o arquivo .env antes de continuar")
                sys.exit(1)

def signal_handler(signum, frame):
    """Handler para sinais do sistema"""
    logger.info(f"Recebido sinal {signum}")
    if 'bot_manager' in globals():
        bot_manager.stop()
    sys.exit(0)

def main():
    """Função principal"""
    global bot_manager
    
    # Configurar handlers de sinal
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Mostrar informações iniciais
    print("=" * 50)
    print("🤖 BOT TELEGRAM COM PAINEL CMS")
    print("=" * 50)
    print(f"📅 Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"🐍 Python: {sys.version.split()[0]}")
    print(f"📁 Diretório: {os.getcwd()}")
    print("=" * 50)
    
    # Verificar se o arquivo .env existe
    if not os.path.exists('.env'):
        logger.warning("⚠️ Arquivo .env não encontrado")
        logger.info("📝 Criando arquivo .env com configurações padrão...")
        
        env_content = """# Bot Configuration
BOT_TOKEN=YOUR_BOT_TOKEN_HERE

# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
DATABASE_URL=sqlite:///bot_telegram.db

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        logger.info("✅ Arquivo .env criado")
        logger.info("🔧 Configure o BOT_TOKEN no arquivo .env antes de continuar")
        return
    
    # Criar e iniciar o gerenciador
    bot_manager = BotManager()
    bot_manager.start()

if __name__ == "__main__":
    main()