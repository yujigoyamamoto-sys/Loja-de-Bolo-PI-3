"""
Modelo: Produto
Representa um produto do cardápio da loja (bolos, tortas, docinhos etc.).
"""

from app import db


class Produto(db.Model):
    """
    Classe que representa um produto da loja.

    Conceitos de POO aplicados:
        - Encapsulamento: lógica de estoque e disponibilidade dentro da classe.
        - Associação: ligação com Categoria (N:1) e ItemPedido (1:N).

    Atributos:
        id (int): Identificador único.
        nome (str): Nome do produto.
        descricao (str): Descrição do produto.
        preco (float): Preço unitário.
        estoque_atual (int): Quantidade atual em estoque.
        estoque_minimo (int): Quantidade mínima antes de gerar alerta IoT.
        ativo (bool): Se o produto está disponível no cardápio.
        categoria_id (int): FK para Categoria.
    """

    __tablename__ = 'produtos'

    id             = db.Column(db.Integer, primary_key=True)
    nome           = db.Column(db.String(100), nullable=False)
    descricao      = db.Column(db.String(300))
    preco          = db.Column(db.Float, nullable=False)
    estoque_atual  = db.Column(db.Integer, default=0, nullable=False)
    estoque_minimo = db.Column(db.Integer, default=5, nullable=False)
    ativo          = db.Column(db.Boolean, default=True, nullable=False)
    categoria_id   = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=False)

    # Relacionamentos
    itens   = db.relationship('ItemPedido', backref='produto', lazy=True)
    sensores = db.relationship('Sensor',    backref='produto', lazy=True)

    def __repr__(self):
        return f'<Produto {self.nome} R${self.preco:.2f}>'

    # ──────────────────────────────────────────────
    # Métodos de negócio (encapsulamento)
    # ──────────────────────────────────────────────

    def esta_disponivel(self):
        """
        Verifica se o produto pode ser pedido.
        Retorna True se estiver ativo E com estoque maior que zero.
        """
        return self.ativo and self.estoque_atual > 0

    def estoque_baixo(self):
        """
        Verifica se o estoque está abaixo do mínimo configurado.
        Usado pelo módulo IoT para disparar alertas.
        """
        return self.estoque_atual <= self.estoque_minimo

    def atualizar_estoque(self, quantidade):
        """
        Atualiza o estoque do produto.

        Args:
            quantidade (int): Valor positivo para entrada, negativo para saída.

        Raises:
            ValueError: Se a quantidade resultante for negativa.
        """
        novo_estoque = self.estoque_atual + quantidade
        if novo_estoque < 0:
            raise ValueError(
                f"Estoque insuficiente para '{self.nome}'. "
                f"Disponível: {self.estoque_atual}, solicitado: {abs(quantidade)}"
            )
        self.estoque_atual = novo_estoque

    def desativar(self):
        """Remove o produto do cardápio sem excluí-lo do banco."""
        self.ativo = False

    def ativar(self):
        """Recoloca o produto no cardápio."""
        self.ativo = True

    def to_dict(self):
        """Serializa o produto para dicionário."""
        return {
            'id':             self.id,
            'nome':           self.nome,
            'descricao':      self.descricao,
            'preco':          self.preco,
            'estoque_atual':  self.estoque_atual,
            'estoque_minimo': self.estoque_minimo,
            'ativo':          self.ativo,
            'disponivel':     self.esta_disponivel(),
            'estoque_baixo':  self.estoque_baixo(),
            'categoria_id':   self.categoria_id,
            'categoria_nome': self.categoria.nome if self.categoria else None
        }
