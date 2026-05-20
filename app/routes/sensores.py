from flask import Blueprint, request, jsonify
from app import db
from app.models.sensor import Sensor, SensorEstoque, Alerta

sensores_bp = Blueprint('sensores', __name__)

@sensores_bp.route('/', methods=['GET'])
def listar():
    return jsonify([s.to_dict() for s in Sensor.query.filter_by(ativo=True).all()])

@sensores_bp.route('/<int:id>/leitura', methods=['POST'])
def receber_leitura(id):
    """Endpoint chamado pelo simulador IoT para enviar uma leitura."""
    sensor = Sensor.query.get_or_404(id)
    dados = request.get_json()
    leitura = sensor.registrar_leitura(dados['valor'])
    db.session.commit()
    return jsonify(leitura.to_dict()), 201

@sensores_bp.route('/alertas', methods=['GET'])
def listar_alertas():
    """Lista todos os alertas não resolvidos."""
    alertas = Alerta.query.filter_by(resolvido=False).order_by(Alerta.data_criacao.desc()).all()
    return jsonify([a.to_dict() for a in alertas])

@sensores_bp.route('/alertas/<int:id>/resolver', methods=['PATCH'])
def resolver_alerta(id):
    alerta = Alerta.query.get_or_404(id)
    alerta.resolver()
    db.session.commit()
    return jsonify(alerta.to_dict())
