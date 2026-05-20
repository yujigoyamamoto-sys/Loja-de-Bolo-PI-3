"""
Modelos: Pedido e ItemPedido
Pedido representa um pedido feito por um cliente.
ItemPedido representa cada linha do pedido (produto + quantidade).
"""

from datetime import datetime
from app import db


# ─────────────────────────────────────────────────────────
# Status possíveis de um pedido
# ─────────────────────────────────────────────────────────
STATUS_VALIDOS = ['pendente', 'em_preparo', 'pronto', 'entregue', 'cancelado']


class ItemPedido(db.Model):
    """
    Classe que representa um item dentro de um pedido.
    Implementa a tabela de junção entre Pedido e Produto (N:N).

    Atributos:
        id (int): Identificador único.
        pedido_id (int): FK para Pedido.
        produto_id (int): FK para Produto.
        quantidade (int): Quantidade do produto neste item.
        preco_unitario (float): Preço no momento da compra (histórico).
    """

    __tablename__ = 'itens_pedido'

    id             = db.Column(db.Integer, primary_key=True)
    pedido_id      = db.Column(db.Integer, db.ForeignKey('pedidos.id'), nullable=False)
    produto_id     = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    quantidade     = db.Column(db.Integer, nullable=False, default=1)
    preco_unitario = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<ItemPedido produto={self.produto_id} qtd={self.quantidade}>'

    # ──────────────────────────────────────────────
    # Métodos de negócio
    # ──────────────────────────────────────────────

    def subtotal(self):
        """Calcula o subtotal deste item (preço × quantidade)."""
        return self.preco_unitario * self.quantidade

    def to_dict(self):
        """Serializa o item para dicionário."""
        return {
            'id':             self.id,
            'produto_id':     self.produto_id,
            'produto_nome':   self.produto.nome if self.produto else None,
            'quantidade':     self.quantidade,
            'preco_unitario': self.preco_unitario,
            'subtotal':       self.subtotal()
        }


# ─────────────────────────────────────────────────────────

class Pedido(db.Model):
    """
    Classe que representa um pedido da loja.

    Conceitos de POO aplicados:
        - Encapsulamento: cálculo de total e controle de status internos.
        - Composição: um Pedido contém vários ItemPedido.
        - Associação: ligação com Cliente (N:1).

    Atributos:
        id (int): Identificador único.
        cliente_id (int): FK para Cliente.
        data_pedido (datetime): Data/hora da criação.
        status (str): Estado atual do pedido.
        total (float): Valor total calculado.
        observacoes (str): Observações do cliente.
    """

    __tablename__ = 'pedidos'

    id          = db.Column(db.Integer, primary_key=True)
    cliente_id  = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    data_pedido = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status      = db.Column(db.String(20), default='pendente', nullable=False)
    total       = db.Column(db.Float, default=0.0, nullable=False)
    observacoes = db.Column(db.String(300))

    # Composição: um pedido contém vários itens
    itens = db.relationship('ItemPedido', backref='pedido',
                            lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Pedido #{self.id} status={self.status} total=R${self.total:.2f}>'

    # ──────────────────────────────────────────────
    # Métodos de negócio
    # ──────────────────────────────────────────────

    def adicionar_item(self, produto, quantidade):
        """
        Adiciona um produto ao pedido.

        Args:
            produto (Produto): Instância do produto.
            quantidade (int): Quantidade desejada.
        """
        item = ItemPedido(
            pedido_id=self.id,
            produto_id=produto.id,
            quantidade=quantidade,
            preco_unitario=produto.preco   # congela o preço no momento da compra
        )
        self.itens.append(item)

    def calcular_total(self):
        """
        Recalcula e atualiza o valor total do pedido
        com base nos itens atuais.

        Returns:
            float: Valor total calculado.
        """
        self.total = sum(item.subtotal() for item in self.itens)
        return self.total

    def atualizar_status(self, novo_status):
        """
        Atualiza o status do pedido com validação.

        Args:
            novo_status (str): Novo status desejado.

        Raises:
            ValueError: Se o status não for um dos STATUS_VALIDOS.
        """
        if novo_status not in STATUS_VALIDOS:
            raise ValueError(
                f"Status inválido: '{novo_status}'. "
                f"Use um dos: {', '.join(STATUS_VALIDOS)}"
            )
        self.status = novo_status

    def cancelar(self, repor_estoque=True):
        """
        Cancela o pedido e opcionalmente repõe o estoque.

        Args:
            repor_estoque (bool): Se True, devolve as quantidades ao estoque.
        """
        if self.status == 'entregue':
            raise ValueError("Não é possível cancelar um pedido já entregue.")

        if repor_estoque:
            for item in self.itens:
                item.produto.atualizar_estoque(item.quantidade)

        self.status = 'cancelado'

    def to_dict(self):
        """Serializa o pedido para dicionário."""
        return {
            'id':          self.id,
            'cliente_id':  self.cliente_id,
            'cliente_nome': self.cliente.nome if self.cliente else None,
            'data_pedido': self.data_pedido.strftime('%d/%m/%Y %H:%M'),
            'status':      self.status,
            'total':       self.total,
            'observacoes': self.observacoes,
            'itens':       [item.to_dict() for item in self.itens]
        }
