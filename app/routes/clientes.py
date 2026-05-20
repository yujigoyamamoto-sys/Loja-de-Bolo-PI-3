from flask import Blueprint, request, jsonify
from app import db
from app.models.cliente import Cliente

clientes_bp = Blueprint('clientes', __name__)

@clientes_bp.route('/', methods=['GET'])
def listar():
    return jsonify([c.to_dict() for c in Cliente.query.all()])

@clientes_bp.route('/<int:id>', methods=['GET'])
def detalhar(id):
    return jsonify(Cliente.query.get_or_404(id).to_dict())

@clientes_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    c = Cliente(
        nome=dados['nome'],
        email=dados['email'],
        telefone=dados.get('telefone', ''),
        endereco=dados.get('endereco', '')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201
