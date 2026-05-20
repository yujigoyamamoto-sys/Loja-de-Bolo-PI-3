"""
Modelo: Cliente
Representa um cliente cadastrado na loja.
"""

from datetime import datetime
from app import db


class Cliente(db.Model):
    """
    Classe que representa um cliente da loja.

    Conceitos de POO aplicados:
        - Encapsulamento: lógica de pedidos dentro da própria classe.
        - Associação: ligação com Pedido (1:N).

    Atributos:
        id (int): Identificador único.
        nome (str): Nome completo do cliente.
        telefone (str): Telefone de contato.
        email (str): E-mail único do cliente.
        endereco (str): Endereço para entrega.
        data_cadastro (datetime): Data de criação do cadastro.
    """

    __tablename__ = 'clientes'

    id            = db.Column(db.Integer, primary_key=True)
    nome          = db.Column(db.String(120), nullable=False)
    telefone      = db.Column(db.String(20))
    email         = db.Column(db.String(120), unique=True, nullable=False)
    endereco      = db.Column(db.String(250))
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamento: um cliente tem vários pedidos
    pedidos = db.relationship('Pedido', backref='cliente', lazy=True)

    def __repr__(self):
        return f'<Cliente {self.nome}>'

    # ──────────────────────────────────────────────
    # Métodos de negócio
    # ──────────────────────────────────────────────

    def fazer_pedido(self, itens, observacoes=''):
        """
        Cria um novo pedido para este cliente.

        Args:
            itens (list[dict]): Lista de {'produto': Produto, 'quantidade': int}.
            observacoes (str): Observações opcionais do pedido.

        Returns:
            Pedido: O pedido criado (ainda não salvo no banco).

        Raises:
            ValueError: Se algum produto não estiver disponível.
        """
        from app.models.pedido import Pedido, ItemPedido

        # Valida disponibilidade de todos os itens antes de criar o pedido
        for item in itens:
            produto = item['produto']
            qtd = item['quantidade']
            if not produto.esta_disponivel():
                raise ValueError(f"Produto '{produto.nome}' não está disponível.")
            if produto.estoque_atual < qtd:
                raise ValueError(
                    f"Estoque insuficiente para '{produto.nome}'. "
                    f"Disponível: {produto.estoque_atual}"
                )

        # Cria o pedido
        novo_pedido = Pedido(cliente_id=self.id, observacoes=observacoes)

        # Adiciona os itens e desconta o estoque
        for item in itens:
            produto = item['produto']
            qtd = item['quantidade']
            novo_pedido.adicionar_item(produto, qtd)
            produto.atualizar_estoque(-qtd)

        novo_pedido.calcular_total()
        return novo_pedido

    def historico_pedidos(self):
        """Retorna todos os pedidos do cliente ordenados do mais recente."""
        return sorted(self.pedidos, key=lambda p: p.data_pedido, reverse=True)

    def total_gasto(self):
        """Calcula o valor total gasto pelo cliente em todos os pedidos."""
        return sum(p.total for p in self.pedidos if p.status != 'cancelado')

    def to_dict(self):
        """Serializa o cliente para dicionário."""
        return {
            'id':            self.id,
            'nome':          self.nome,
            'telefone':      self.telefone,
            'email':         self.email,
            'endereco':      self.endereco,
            'data_cadastro': self.data_cadastro.strftime('%d/%m/%Y'),
            'total_pedidos': len(self.pedidos),
            'total_gasto':   self.total_gasto()
        }
