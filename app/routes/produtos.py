from flask import Blueprint, request, jsonify
from app import db
from app.models.produto   import Produto
from app.models.categoria import Categoria

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route('/', methods=['GET'])
def listar():
    produtos = Produto.query.filter_by(ativo=True).all()
    return jsonify([p.to_dict() for p in produtos])

@produtos_bp.route('/<int:id>', methods=['GET'])
def detalhar(id):
    p = Produto.query.get_or_404(id)
    return jsonify(p.to_dict())

@produtos_bp.route('/', methods=['POST'])
def criar():
    dados = request.get_json()
    p = Produto(
        nome=dados['nome'],
        descricao=dados.get('descricao', ''),
        preco=dados['preco'],
        estoque_atual=dados.get('estoque_atual', 0),
        estoque_minimo=dados.get('estoque_minimo', 5),
        categoria_id=dados['categoria_id']
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201

@produtos_bp.route('/<int:id>', methods=['PUT'])
def atualizar(id):
    p = Produto.query.get_or_404(id)
    dados = request.get_json()
    for campo in ['nome', 'descricao', 'preco', 'estoque_minimo', 'ativo']:
        if campo in dados:
            setattr(p, campo, dados[campo])
    db.session.commit()
    return jsonify(p.to_dict())

@produtos_bp.route('/<int:id>', methods=['DELETE'])
def remover(id):
    p = Produto.query.get_or_404(id)
    p.desativar()
    db.session.commit()
    return jsonify({'mensagem': f"Produto '{p.nome}' desativado."})
