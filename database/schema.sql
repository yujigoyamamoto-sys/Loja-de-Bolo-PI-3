-- ============================================================
-- schema.sql — Estrutura completa do banco de dados
-- Sistema: Loja de Bolos | 3º Semestre CCOMP 2025
-- Banco:   SQLite (gerenciado pelo SQLAlchemy no Flask)
-- ============================================================
-- Este arquivo serve como documentação do schema.
-- A criação real das tabelas é feita pelo SQLAlchemy (db.create_all()).
-- Para recriar do zero: apague instance/loja.db e rode python run.py
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- Tabela: categorias
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categorias (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT    NOT NULL UNIQUE,
    descricao TEXT
);

-- ------------------------------------------------------------
-- Tabela: produtos
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS produtos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nome           TEXT    NOT NULL,
    descricao      TEXT,
    preco          REAL    NOT NULL CHECK (preco >= 0),
    estoque_atual  INTEGER NOT NULL DEFAULT 0 CHECK (estoque_atual >= 0),
    estoque_minimo INTEGER NOT NULL DEFAULT 5  CHECK (estoque_minimo >= 0),
    ativo          INTEGER NOT NULL DEFAULT 1,   -- 0=falso, 1=verdadeiro
    categoria_id   INTEGER NOT NULL,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

-- ------------------------------------------------------------
-- Tabela: clientes
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clientes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT    NOT NULL,
    telefone      TEXT,
    email         TEXT    NOT NULL UNIQUE,
    endereco      TEXT,
    data_cadastro TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- ------------------------------------------------------------
-- Tabela: pedidos
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pedidos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id  INTEGER NOT NULL,
    data_pedido TEXT    NOT NULL DEFAULT (datetime('now')),
    status      TEXT    NOT NULL DEFAULT 'pendente'
                        CHECK (status IN ('pendente','em_preparo','pronto','entregue','cancelado')),
    total       REAL    NOT NULL DEFAULT 0.0,
    observacoes TEXT,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- ------------------------------------------------------------
-- Tabela: itens_pedido  (N:N entre pedidos e produtos)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS itens_pedido (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id      INTEGER NOT NULL,
    produto_id     INTEGER NOT NULL,
    quantidade     INTEGER NOT NULL DEFAULT 1 CHECK (quantidade > 0),
    preco_unitario REAL    NOT NULL CHECK (preco_unitario >= 0),
    FOREIGN KEY (pedido_id)  REFERENCES pedidos(id)  ON DELETE CASCADE,
    FOREIGN KEY (produto_id) REFERENCES produtos(id)
);

-- ------------------------------------------------------------
-- Tabela: sensores  (herança por tabela única: Sensor + SensorEstoque)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sensores (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id    INTEGER NOT NULL,
    descricao     TEXT,
    unidade       TEXT    NOT NULL DEFAULT '%',
    ativo         INTEGER NOT NULL DEFAULT 1,
    tipo          TEXT    NOT NULL DEFAULT 'sensor',  -- 'sensor' | 'estoque'
    nivel_critico REAL    DEFAULT 20.0,               -- usado só por SensorEstoque
    FOREIGN KEY (produto_id) REFERENCES produtos(id)
);

-- ------------------------------------------------------------
-- Tabela: leituras_sensor
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS leituras_sensor (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id        INTEGER NOT NULL,
    valor_lido       REAL    NOT NULL,
    timestamp        TEXT    NOT NULL DEFAULT (datetime('now')),
    alerta_disparado INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (sensor_id) REFERENCES sensores(id) ON DELETE CASCADE
);

-- ------------------------------------------------------------
-- Tabela: alertas
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS alertas (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id    INTEGER NOT NULL,
    mensagem     TEXT    NOT NULL,
    nivel        TEXT    NOT NULL DEFAULT 'aviso'
                         CHECK (nivel IN ('aviso', 'critico')),
    resolvido    INTEGER NOT NULL DEFAULT 0,
    data_criacao TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (sensor_id) REFERENCES sensores(id) ON DELETE CASCADE
);

-- ------------------------------------------------------------
-- Índices para melhorar performance nas consultas
-- ------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_produtos_categoria  ON produtos(categoria_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_cliente      ON pedidos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_status       ON pedidos(status);
CREATE INDEX IF NOT EXISTS idx_itens_pedido         ON itens_pedido(pedido_id);
CREATE INDEX IF NOT EXISTS idx_leituras_sensor      ON leituras_sensor(sensor_id);
CREATE INDEX IF NOT EXISTS idx_leituras_timestamp   ON leituras_sensor(timestamp);
CREATE INDEX IF NOT EXISTS idx_alertas_resolvido    ON alertas(resolvido);
