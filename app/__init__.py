from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///loja.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'loja-bolos-2025'

    db.init_app(app)

    # Registra os blueprints (rotas)
    from app.routes.produtos import produtos_bp
    from app.routes.pedidos  import pedidos_bp
    from app.routes.clientes import clientes_bp
    from app.routes.sensores import sensores_bp
    from app.routes.iot      import iot_bp
    from app.routes.admin    import admin_bp

    app.register_blueprint(produtos_bp, url_prefix='/api/produtos')
    app.register_blueprint(pedidos_bp,  url_prefix='/api/pedidos')
    app.register_blueprint(clientes_bp, url_prefix='/api/clientes')
    app.register_blueprint(sensores_bp, url_prefix='/api/sensores')
    app.register_blueprint(iot_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        db.create_all()

    # Inicia o módulo IoT em thread background
    from iot.gerenciador import iniciar_iot
    iniciar_iot()

    return app
