from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timedelta
import os
from config import Config
from bot_telegram.app.models import db, Admin, BotUser, BotGroup, BotMessage, BotButton, BotStats, BotConfig

def create_app():
    app = Flask(__name__, 
                template_folder='../../templates',
                static_folder='../../static')
    app.config.from_object(Config)
    
    # Inicializar extensões
    db.init_app(app)
    
    # Configurar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))
    
    # Criar tabelas e dados iniciais
    with app.app_context():
        db.create_all()
        init_default_data()
    
    # Rotas de autenticação
    @app.route('/admin/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            
            admin = Admin.query.filter_by(username=username).first()
            
            if admin and check_password_hash(admin.password, password):
                login_user(admin)
                return redirect(url_for('dashboard'))
            else:
                flash('Usuário ou senha incorretos!', 'error')
        
        return render_template('login.html')
    
    @app.route('/admin/logout')
    @login_required
    def logout():
        logout_user()
        flash('Logout realizado com sucesso!', 'success')
        return redirect(url_for('login'))
    
    # Rota principal - redireciona para admin
    @app.route('/')
    def index():
        return redirect(url_for('dashboard'))
    
    # Dashboard principal
    @app.route('/admin')
    @app.route('/admin/dashboard')
    @login_required
    def dashboard():
        # Estatísticas gerais
        total_users = BotUser.query.count()
        active_users = BotUser.query.filter(
            BotUser.last_interaction >= datetime.utcnow() - timedelta(days=7)
        ).count()
        total_groups = BotGroup.query.count()
        
        # Usuários recentes
        recent_users = BotUser.query.order_by(BotUser.created_at.desc()).limit(5).all()
        
        # Grupos recentes
        recent_groups = BotGroup.query.order_by(BotGroup.created_at.desc()).limit(5).all()
        
        return render_template('dashboard.html',
                             total_users=total_users,
                             active_users=active_users,
                             total_groups=total_groups,
                             recent_users=recent_users,
                             recent_groups=recent_groups)
    
    # Gerenciamento de usuários
    @app.route('/admin/users')
    @login_required
    def users():
        page = request.args.get('page', 1, type=int)
        users = BotUser.query.paginate(
            page=page, per_page=20, error_out=False
        )
        return render_template('users.html', users=users)
    
    @app.route('/admin/users/<int:user_id>/toggle')
    @login_required
    def toggle_user(user_id):
        user = BotUser.query.get_or_404(user_id)
        user.is_active = not user.is_active
        db.session.commit()
        
        status = "ativado" if user.is_active else "desativado"
        flash(f'Usuário {user.first_name} foi {status}!', 'success')
        return redirect(url_for('users'))
    
    # Gerenciamento de grupos
    @app.route('/admin/groups')
    @login_required
    def groups():
        page = request.args.get('page', 1, type=int)
        groups = BotGroup.query.paginate(
            page=page, per_page=20, error_out=False
        )
        return render_template('groups.html', groups=groups)
    
    @app.route('/admin/groups/<int:group_id>/toggle')
    @login_required
    def toggle_group(group_id):
        group = BotGroup.query.get_or_404(group_id)
        group.is_active = not group.is_active
        db.session.commit()
        
        status = "ativado" if group.is_active else "desativado"
        flash(f'Grupo {group.title} foi {status}!', 'success')
        return redirect(url_for('groups'))
    
    # Gerenciamento de mensagens
    @app.route('/admin/messages')
    @login_required
    def messages():
        messages = BotMessage.query.all()
        return render_template('messages.html', messages=messages)
    
    @app.route('/admin/messages/new', methods=['GET', 'POST'])
    @login_required
    def new_message():
        if request.method == 'POST':
            message = BotMessage(
                key=request.form['key'],
                title=request.form['title'],
                content=request.form['content'],
                is_active=bool(request.form.get('is_active'))
            )
            db.session.add(message)
            db.session.commit()
            flash('Mensagem criada com sucesso!', 'success')
            return redirect(url_for('messages'))
        
        return render_template('message_form.html')
    
    @app.route('/admin/messages/<int:message_id>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_message(message_id):
        message = BotMessage.query.get_or_404(message_id)
        
        if request.method == 'POST':
            message.key = request.form['key']
            message.title = request.form['title']
            message.content = request.form['content']
            message.is_active = bool(request.form.get('is_active'))
            message.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Mensagem atualizada com sucesso!', 'success')
            return redirect(url_for('messages'))
        
        return render_template('message_form.html', message=message)
    
    @app.route('/admin/messages/<int:message_id>/delete', methods=['POST'])
    @login_required
    def delete_message(message_id):
        message = BotMessage.query.get_or_404(message_id)
        db.session.delete(message)
        db.session.commit()
        flash('Mensagem excluída com sucesso!', 'success')
        return redirect(url_for('messages'))
    
    # Gerenciamento de botões
    @app.route('/admin/buttons')
    @login_required
    def buttons():
        buttons = BotButton.query.order_by(BotButton.order_position).all()
        return render_template('buttons.html', buttons=buttons)
    
    @app.route('/admin/buttons/new', methods=['GET', 'POST'])
    @login_required
    def new_button():
        if request.method == 'POST':
            button = BotButton(
                text=request.form['text'],
                emoji=request.form['emoji'],
                callback_data=request.form['callback_data'],
                order_position=int(request.form['order_position']),
                is_active=bool(request.form.get('is_active'))
            )
            db.session.add(button)
            db.session.commit()
            flash('Botão criado com sucesso!', 'success')
            return redirect(url_for('buttons'))
        
        return render_template('button_form.html')
    
    @app.route('/admin/buttons/<int:button_id>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_button(button_id):
        button = BotButton.query.get_or_404(button_id)
        
        if request.method == 'POST':
            button.text = request.form['text']
            button.emoji = request.form['emoji']
            button.callback_data = request.form['callback_data']
            button.order_position = int(request.form['order_position'])
            button.is_active = bool(request.form.get('is_active'))
            db.session.commit()
            flash('Botão atualizado com sucesso!', 'success')
            return redirect(url_for('buttons'))
        
        return render_template('button_form.html', button=button)
    
    @app.route('/admin/buttons/<int:button_id>/delete', methods=['POST'])
    @login_required
    def delete_button(button_id):
        button = BotButton.query.get_or_404(button_id)
        db.session.delete(button)
        db.session.commit()
        flash('Botão excluído com sucesso!', 'success')
        return redirect(url_for('buttons'))
    
    # Configurações
    @app.route('/admin/settings')
    @login_required
    def settings():
        configs = BotConfig.query.all()
        return render_template('settings.html', configs=configs)
    
    @app.route('/admin/settings/update', methods=['POST'])
    @login_required
    def update_settings():
        for key, value in request.form.items():
            if key.startswith('config_'):
                config_key = key.replace('config_', '')
                config = BotConfig.query.filter_by(key=config_key).first()
                
                if config:
                    config.set_value(value)
                    config.updated_at = datetime.utcnow()
                else:
                    config = BotConfig(key=config_key, value=value)
                    db.session.add(config)
        
        db.session.commit()
        flash('Configurações atualizadas com sucesso!', 'success')
        return redirect(url_for('settings'))
    
    # Estatísticas
    @app.route('/admin/stats')
    @login_required
    def stats():
        # Estatísticas dos últimos 30 dias
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        daily_stats = db.session.query(BotStats).filter(
            BotStats.date >= thirty_days_ago.date()
        ).order_by(BotStats.date.desc()).all()
        
        return render_template('stats.html', daily_stats=daily_stats)
    
    # API endpoints
    @app.route('/api/stats/users')
    @login_required
    def api_user_stats():
        # Dados para gráfico de usuários por dia
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        stats = db.session.query(BotStats).filter(
            BotStats.date >= thirty_days_ago.date()
        ).order_by(BotStats.date).all()
        
        data = {
            'dates': [stat.date.strftime('%d/%m') for stat in stats],
            'total_users': [stat.total_users for stat in stats],
            'active_users': [stat.active_users for stat in stats],
            'new_users': [stat.new_users for stat in stats]
        }
        
        return jsonify(data)
    
    return app

def init_default_data():
    """Inicializa dados padrão no banco"""
    # Criar admin padrão
    admin = Admin.query.filter_by(username=Config.ADMIN_USERNAME).first()
    if not admin:
        admin = Admin(
            username=Config.ADMIN_USERNAME,
            password=generate_password_hash(Config.ADMIN_PASSWORD)
        )
        db.session.add(admin)
    
    # Criar mensagens padrão
    default_messages = [
        {
            'key': 'welcome',
            'title': 'Mensagem de Boas-vindas',
            'content': Config.WELCOME_MESSAGE
        },
        {
            'key': 'help',
            'title': 'Mensagem de Ajuda',
            'content': Config.HELP_MESSAGE
        }
    ]
    
    for msg_data in default_messages:
        message = BotMessage.query.filter_by(key=msg_data['key']).first()
        if not message:
            message = BotMessage(**msg_data)
            db.session.add(message)
    
    # Criar configurações padrão
    default_configs = [
        {
            'key': 'bot_name',
            'value': Config.BOT_NAME,
            'description': 'Nome do bot'
        },
        {
            'key': 'bot_description',
            'value': Config.BOT_DESCRIPTION,
            'description': 'Descrição do bot'
        },
        {
            'key': 'maintenance_mode',
            'value': 'false',
            'description': 'Modo de manutenção'
        }
    ]
    
    for config_data in default_configs:
        config = BotConfig.query.filter_by(key=config_data['key']).first()
        if not config:
            config = BotConfig(**config_data)
            db.session.add(config)
    
    db.session.commit()