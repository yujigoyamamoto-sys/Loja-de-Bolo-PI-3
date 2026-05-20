from flask import Blueprint, request, jsonify
from app import db
from app.models.pedido  import Pedido, ItemPedido
from app.models.cliente import Cliente
from app.models.produto import Produto

pedidos_bp = Blueprint('pedidos', __name__)

@pedidos_bp.route('/', methods=['GET'])
def listar():
    pedidos = Pedido.query.order_by(Pedido.data_pedido.desc()).all()
    return jsonify([p.to_dict() for p in pedidos])

@pedidos_bp.route('/<int:id>', methods=['GET'])
def detalhar(id):
    return jsonify(Pedido.query.get_or_404(id).to_dict())

@pedidos_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    cliente = Cliente.query.get_or_404(dados['cliente_id'])

    itens = []
    for item in dados['itens']:
        produto = Produto.query.get_or_404(item['produto_id'])
        itens.append({'produto': produto, 'quantidade': item['quantidade']})

    try:
        pedido = cliente.fazer_pedido(itens, dados.get('observacoes', ''))
        db.session.add(pedido)
        db.session.commit()
        return jsonify(pedido.to_dict()), 201
    except ValueError as e:
        return jsonify({'erro': str(e)}), 400

@pedidos_bp.route('/<int:id>/status', methods=['PATCH'])
def atualizar_status(id):
    pedido = Pedido.query.get_or_404(id)
    dados = request.get_json()
    try:
        pedido.atualizar_status(dados['status'])
        db.session.commit()
        return jsonify(pedido.to_dict())
    except ValueError as e:
        return jsonify({'erro': str(e)}), 400
