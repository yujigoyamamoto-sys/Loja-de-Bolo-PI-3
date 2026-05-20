-- ============================================================
-- consultas.sql — Consultas úteis para o projeto
-- Use com: sqlite3 instance/loja.db  (após rodar o seed)
-- ============================================================

-- ------------------------------------------------------------
-- 1. CARDÁPIO: produtos disponíveis com categoria
-- ------------------------------------------------------------
SELECT
    c.nome          AS categoria,
    p.nome          AS produto,
    p.preco         AS preco,
    p.estoque_atual AS estoque
FROM produtos p
JOIN categorias c ON c.id = p.categoria_id
WHERE p.ativo = 1 AND p.estoque_atual > 0
ORDER BY c.nome, p.nome;

-- ------------------------------------------------------------
-- 2. PEDIDOS: todos os pedidos com nome do cliente e total
-- ------------------------------------------------------------
SELECT
    pe.id           AS pedido,
    cl.nome         AS cliente,
    pe.data_pedido  AS data,
    pe.status       AS status,
    pe.total        AS total_R$
FROM pedidos pe
JOIN clientes cl ON cl.id = pe.cliente_id
ORDER BY pe.data_pedido DESC;

-- ------------------------------------------------------------
-- 3. DETALHES de um pedido específico (substitua o id=1)
-- ------------------------------------------------------------
SELECT
    pe.id             AS pedido_id,
    cl.nome           AS cliente,
    pr.nome           AS produto,
    ip.quantidade     AS qtd,
    ip.preco_unitario AS preco_unit,
    (ip.quantidade * ip.preco_unitario) AS subtotal
FROM itens_pedido ip
JOIN pedidos  pe ON pe.id = ip.pedido_id
JOIN clientes cl ON cl.id = pe.cliente_id
JOIN produtos pr ON pr.id = ip.produto_id
WHERE pe.id = 1;

-- ------------------------------------------------------------
-- 4. RELATÓRIO: faturamento por status de pedido
-- ------------------------------------------------------------
SELECT
    status,
    COUNT(*)    AS quantidade_pedidos,
    SUM(total)  AS faturamento_total
FROM pedidos
GROUP BY status
ORDER BY faturamento_total DESC;

-- ------------------------------------------------------------
-- 5. CLIENTES: ranking por total gasto
-- ------------------------------------------------------------
SELECT
    cl.nome                 AS cliente,
    COUNT(pe.id)            AS total_pedidos,
    SUM(pe.total)           AS total_gasto
FROM clientes cl
LEFT JOIN pedidos pe ON pe.cliente_id = cl.id AND pe.status != 'cancelado'
GROUP BY cl.id, cl.nome
ORDER BY total_gasto DESC;

-- ------------------------------------------------------------
-- 6. PRODUTOS: mais pedidos
-- ------------------------------------------------------------
SELECT
    pr.nome           AS produto,
    SUM(ip.quantidade) AS total_vendido,
    SUM(ip.quantidade * ip.preco_unitario) AS receita_total
FROM itens_pedido ip
JOIN produtos pr ON pr.id = ip.produto_id
JOIN pedidos  pe ON pe.id = ip.pedido_id
WHERE pe.status != 'cancelado'
GROUP BY pr.id, pr.nome
ORDER BY total_vendido DESC;

-- ------------------------------------------------------------
-- 7. ESTOQUE: produtos com estoque abaixo do mínimo
-- ------------------------------------------------------------
SELECT
    c.nome          AS categoria,
    p.nome          AS produto,
    p.estoque_atual AS estoque_atual,
    p.estoque_minimo AS estoque_minimo,
    (p.estoque_minimo - p.estoque_atual) AS deficit
FROM produtos p
JOIN categorias c ON c.id = p.categoria_id
WHERE p.estoque_atual <= p.estoque_minimo AND p.ativo = 1
ORDER BY deficit DESC;

-- ------------------------------------------------------------
-- 8. IoT: últimas leituras de cada sensor
-- ------------------------------------------------------------
SELECT
    s.id            AS sensor_id,
    s.descricao     AS sensor,
    pr.nome         AS produto,
    l.valor_lido    AS ultimo_valor,
    s.unidade       AS unidade,
    s.nivel_critico AS nivel_critico,
    l.timestamp     AS data_leitura,
    CASE WHEN l.valor_lido <= s.nivel_critico THEN '⚠️ CRÍTICO' ELSE 'Normal' END AS status
FROM sensores s
JOIN produtos pr ON pr.id = s.produto_id
JOIN leituras_sensor l ON l.id = (
    SELECT id FROM leituras_sensor
    WHERE sensor_id = s.id
    ORDER BY timestamp DESC LIMIT 1
)
WHERE s.ativo = 1
ORDER BY s.id;

-- ------------------------------------------------------------
-- 9. IoT: alertas não resolvidos
-- ------------------------------------------------------------
SELECT
    a.id            AS alerta_id,
    a.nivel         AS nivel,
    s.descricao     AS sensor,
    a.mensagem      AS mensagem,
    a.data_criacao  AS criado_em
FROM alertas a
JOIN sensores s ON s.id = a.sensor_id
WHERE a.resolvido = 0
ORDER BY a.data_criacao DESC;

-- ------------------------------------------------------------
-- 10. IoT: histórico de leituras de um sensor (id=1)
-- ------------------------------------------------------------
SELECT
    valor_lido,
    timestamp,
    CASE WHEN alerta_disparado = 1 THEN '⚠️' ELSE '✓' END AS status
FROM leituras_sensor
WHERE sensor_id = 1
ORDER BY timestamp ASC;
