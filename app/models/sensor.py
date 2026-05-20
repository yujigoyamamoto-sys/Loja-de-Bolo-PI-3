"""
Modelos: Sensor e SensorEstoque
Sensor é a classe base para dispositivos IoT.
SensorEstoque herda de Sensor e especializa o comportamento
para monitoramento de ingredientes/produtos.

Conceitos de POO aplicados:
    - Herança: SensorEstoque estende Sensor.
    - Polimorfismo: verificar_alerta() se comporta diferente em cada classe.
    - Encapsulamento: lógica de alerta interna à classe.
"""

from datetime import datetime
from app import db


# ─────────────────────────────────────────────────────────
# Classe base: Sensor
# ─────────────────────────────────────────────────────────

class Sensor(db.Model):
    """
    Classe base que representa um sensor IoT genérico.

    Usa herança por tabela única (single-table inheritance) do SQLAlchemy:
    todas as subclasses compartilham a tabela 'sensores',
    diferenciadas pelo campo 'tipo'.

    Atributos:
        id (int): Identificador único.
        produto_id (int): FK para Produto monitorado.
        descricao (str): Descrição do sensor.
        unidade (str): Unidade de medida (%, kg, litros...).
        ativo (bool): Se o sensor está em operação.
        tipo (str): Discriminador da subclasse ('sensor', 'estoque').
    """

    __tablename__ = 'sensores'

    id         = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    descricao  = db.Column(db.String(150))
    unidade    = db.Column(db.String(20), default='%')
    ativo      = db.Column(db.Boolean, default=True, nullable=False)
    tipo       = db.Column(db.String(20), nullable=False)  # discriminador

    # Relacionamentos
    leituras = db.relationship('LeituraSensor', backref='sensor',
                               lazy=True, cascade='all, delete-orphan')
    alertas  = db.relationship('Alerta', backref='sensor',
                               lazy=True, cascade='all, delete-orphan')

    # Herança por tipo (polimorfismo)
    __mapper_args__ = {
        'polymorphic_on':       tipo,
        'polymorphic_identity': 'sensor'
    }

    def __repr__(self):
        return f'<Sensor #{self.id} produto={self.produto_id} tipo={self.tipo}>'

    # ──────────────────────────────────────────────
    # Métodos base
    # ──────────────────────────────────────────────

    def registrar_leitura(self, valor):
        """
        Registra uma nova leitura do sensor no banco de dados.

        Args:
            valor (float): Valor lido pelo sensor.

        Returns:
            LeituraSensor: A leitura criada.
        """
        alerta_disparado = self.verificar_alerta_valor(valor)

        leitura = LeituraSensor(
            sensor_id=self.id,
            valor_lido=valor,
            alerta_disparado=alerta_disparado
        )
        db.session.add(leitura)

        if alerta_disparado:
            self._criar_alerta(valor)

        return leitura

    def verificar_alerta_valor(self, valor):
        """
        Verifica se um valor lido deve disparar alerta.
        Método base: sempre retorna False (subclasses sobrescrevem).

        Args:
            valor (float): Valor a verificar.

        Returns:
            bool: True se deve disparar alerta.
        """
        return False

    def _criar_alerta(self, valor):
        """Cria um registro de alerta no banco."""
        alerta = Alerta(
            sensor_id=self.id,
            mensagem=f'Alerta do sensor #{self.id}: valor {valor} {self.unidade}',
            nivel='aviso'
        )
        db.session.add(alerta)

    def ultima_leitura(self):
        """Retorna a leitura mais recente do sensor."""
        return (LeituraSensor.query
                .filter_by(sensor_id=self.id)
                .order_by(LeituraSensor.timestamp.desc())
                .first())

    def to_dict(self):
        ultima = self.ultima_leitura()
        return {
            'id':             self.id,
            'produto_id':     self.produto_id,
            'produto_nome':   self.produto.nome if self.produto else None,
            'descricao':      self.descricao,
            'unidade':        self.unidade,
            'ativo':          self.ativo,
            'tipo':           self.tipo,
            'ultima_leitura': ultima.valor_lido if ultima else None,
            'ultima_data':    ultima.timestamp.strftime('%d/%m/%Y %H:%M') if ultima else None
        }


# ─────────────────────────────────────────────────────────
# Subclasse: SensorEstoque (herda Sensor)
# ─────────────────────────────────────────────────────────

class SensorEstoque(Sensor):
    """
    Sensor especializado para monitoramento de estoque de ingredientes.

    Herda todos os atributos e métodos de Sensor e adiciona:
        - nivel_critico: percentual ou quantidade mínima aceitável.
        - Polimorfismo: sobrescreve verificar_alerta_valor() com lógica própria.
        - Novo método: status_estoque() para descrição textual do nível.

    Atributos adicionais:
        nivel_critico (float): Valor abaixo do qual o alerta é disparado.
    """

    nivel_critico = db.Column(db.Float, default=20.0)

    __mapper_args__ = {
        'polymorphic_identity': 'estoque'
    }

    def __repr__(self):
        return (f'<SensorEstoque #{self.id} '
                f'produto={self.produto_id} '
                f'nivel_critico={self.nivel_critico}{self.unidade}>')

    # ──────────────────────────────────────────────
    # Polimorfismo: sobrescreve o método da classe base
    # ──────────────────────────────────────────────

    def verificar_alerta_valor(self, valor):
        """
        Verifica se o nível de estoque está abaixo do crítico.
        SOBRESCREVE o método da classe base (polimorfismo).

        Args:
            valor (float): Nível atual lido pelo sensor.

        Returns:
            bool: True se valor <= nivel_critico.
        """
        return valor <= self.nivel_critico

    def disparar_alerta(self, valor):
        """
        Força o disparo de um alerta crítico para este sensor.

        Args:
            valor (float): Valor que causou o alerta.
        """
        alerta = Alerta(
            sensor_id=self.id,
            mensagem=(
                f'⚠️ Estoque crítico! '
                f'{self.produto.nome if self.produto else "Produto"}: '
                f'{valor}{self.unidade} '
                f'(mínimo: {self.nivel_critico}{self.unidade})'
            ),
            nivel='critico'
        )
        db.session.add(alerta)
        return alerta

    def status_estoque(self, valor_atual):
        """
        Retorna uma descrição textual do nível de estoque.

        Args:
            valor_atual (float): Valor atual lido.

        Returns:
            str: 'critico', 'baixo' ou 'normal'.
        """
        if valor_atual <= self.nivel_critico:
            return 'critico'
        elif valor_atual <= self.nivel_critico * 1.5:
            return 'baixo'
        else:
            return 'normal'

    def to_dict(self):
        d = super().to_dict()
        ultima = self.ultima_leitura()
        d['nivel_critico'] = self.nivel_critico
        d['status_estoque'] = self.status_estoque(ultima.valor_lido) if ultima else 'desconhecido'
        return d


# ─────────────────────────────────────────────────────────
# Modelos auxiliares: LeituraSensor e Alerta
# ─────────────────────────────────────────────────────────

class LeituraSensor(db.Model):
    """
    Registra cada leitura feita por um sensor.

    Atributos:
        id (int): Identificador único.
        sensor_id (int): FK para Sensor.
        valor_lido (float): Valor capturado pelo sensor.
        timestamp (datetime): Data/hora da leitura.
        alerta_disparado (bool): Se esta leitura gerou alerta.
    """

    __tablename__ = 'leituras_sensor'

    id               = db.Column(db.Integer, primary_key=True)
    sensor_id        = db.Column(db.Integer, db.ForeignKey('sensores.id'), nullable=False)
    valor_lido       = db.Column(db.Float, nullable=False)
    timestamp        = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    alerta_disparado = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<LeituraSensor sensor={self.sensor_id} valor={self.valor_lido}>'

    def to_dict(self):
        return {
            'id':               self.id,
            'sensor_id':        self.sensor_id,
            'valor_lido':       self.valor_lido,
            'timestamp':        self.timestamp.strftime('%d/%m/%Y %H:%M:%S'),
            'alerta_disparado': self.alerta_disparado
        }


class Alerta(db.Model):
    """
    Representa um alerta gerado pelo sistema IoT.

    Atributos:
        id (int): Identificador único.
        sensor_id (int): FK para Sensor que gerou o alerta.
        mensagem (str): Descrição do alerta.
        nivel (str): 'aviso' ou 'critico'.
        resolvido (bool): Se o alerta foi tratado pelo admin.
        data_criacao (datetime): Quando o alerta foi gerado.
    """

    __tablename__ = 'alertas'

    id           = db.Column(db.Integer, primary_key=True)
    sensor_id    = db.Column(db.Integer, db.ForeignKey('sensores.id'), nullable=False)
    mensagem     = db.Column(db.String(300), nullable=False)
    nivel        = db.Column(db.String(20), default='aviso')   # 'aviso' | 'critico'
    resolvido    = db.Column(db.Boolean, default=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Alerta [{self.nivel}] sensor={self.sensor_id}>'

    def resolver(self):
        """Marca o alerta como resolvido pelo administrador."""
        self.resolvido = True

    def to_dict(self):
        return {
            'id':          self.id,
            'sensor_id':   self.sensor_id,
            'mensagem':    self.mensagem,
            'nivel':       self.nivel,
            'resolvido':   self.resolvido,
            'data_criacao': self.data_criacao.strftime('%d/%m/%Y %H:%M')
        }
