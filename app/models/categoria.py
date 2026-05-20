"""
Modelo: Categoria
Representa as categorias dos produtos da loja (ex: Bolos, Tortas, Docinhos).
"""

from app import db


class Categoria(db.Model):
    """
    Classe que representa uma categoria de produto.

    Atributos:
        id (int): Identificador único da categoria.
        nome (str): Nome da categoria.
        descricao (str): Descrição opcional da categoria.
        produtos (list): Relacionamento com a classe Produto (1 para N).
    """

    __tablename__ = 'categorias'

    id        = db.Column(db.Integer, primary_key=True)
    nome      = db.Column(db.String(80), nullable=False, unique=True)
    descricao = db.Column(db.String(200))

    # Relacionamento: uma categoria tem vários produtos
    produtos = db.relationship('Produto', backref='categoria', lazy=True)

    def __repr__(self):
        return f'<Categoria {self.nome}>'

    # ──────────────────────────────────────────────
    # Métodos de negócio
    # ──────────────────────────────────────────────

    def listar_produtos(self):
        """Retorna todos os produtos ativos desta categoria."""
        return [p for p in self.produtos if p.ativo]

    def total_produtos(self):
        """Retorna o total de produtos cadastrados na categoria."""
        return len(self.produtos)

    def to_dict(self):
        """Serializa a categoria para dicionário (útil nas rotas da API)."""
        return {
            'id':        self.id,
            'nome':      self.nome,
            'descricao': self.descricao,
            'total_produtos': self.total_produtos()
        }
