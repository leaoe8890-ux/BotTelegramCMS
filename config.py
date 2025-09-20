import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Bot Configuration
    BOT_TOKEN = os.getenv('BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///bot_telegram.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Admin Configuration
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Bot Settings
    BOT_NAME = "Bot Telegram CMS"
    BOT_DESCRIPTION = "Bot com painel de administração"
    
    # Messages Configuration
    WELCOME_MESSAGE = "🤖 Olá! Bem-vindo ao nosso bot!\n\nEscolha uma das opções abaixo:"
    HELP_MESSAGE = "ℹ️ Este bot oferece várias funcionalidades.\n\nUse os botões do menu para navegar."