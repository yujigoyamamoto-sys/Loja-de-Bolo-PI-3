"""
database/seed.py — Popula o banco com dados iniciais realistas.

Como usar:
    python database/seed.py

Atenção: apaga todos os dados existentes antes de inserir.
"""

import sys
import os

# Garante que o Python encontra o pacote 'app'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models.categoria import Categoria
from app.models.produto   import Produto
from app.models.cliente   import Cliente
from app.models.pedido    import Pedido, ItemPedido
from app.models.sensor    import Sensor, SensorEstoque, LeituraSensor, Alerta


def limpar_banco():
    """Remove todos os dados existentes (mantém a estrutura)."""
    print('  Limpando banco de dados...')
    db.session.query(Alerta).delete()
    db.session.query(LeituraSensor).delete()
    db.session.query(Sensor).delete()
    db.session.query(ItemPedido).delete()
    db.session.query(Pedido).delete()
    db.session.query(Cliente).delete()
    db.session.query(Produto).delete()
    db.session.query(Categoria).delete()
    db.session.commit()


def seed_categorias():
    """Insere as categorias de produtos."""
    print('  Inserindo categorias...')
    categorias = [
        Categoria(nome='Bolos Tradicionais',
                  descricao='Bolos clássicos assados, inteiros ou por fatia'),
        Categoria(nome='Bolos Decorados',
                  descricao='Bolos artísticos para festas e ocasiões especiais'),
        Categoria(nome='Tortas',
                  descricao='Tortas doces e salgadas'),
        Categoria(nome='Docinhos',
                  descricao='Doces finos para festas: brigadeiro, beijinho, cajuzinho'),
        Categoria(nome='Bebidas',
                  descricao='Cafés, chás e sucos para acompanhar'),
    ]
    db.session.add_all(categorias)
    db.session.commit()
    print(f'    ✓ {len(categorias)} categorias inseridas')
    return {c.nome: c for c in categorias}


def seed_produtos(cats):
    """Insere o cardápio completo de produtos."""
    print('  Inserindo produtos...')

    produtos = [
        # ── Bolos Tradicionais ──────────────────────────────
        Produto(nome='Bolo de Chocolate',
                descricao='Bolo fofinho de chocolate com cobertura de ganache',
                preco=48.90, estoque_atual=8,  estoque_minimo=3,
                categoria_id=cats['Bolos Tradicionais'].id),
        Produto(nome='Bolo de Cenoura com Chocolate',
                descricao='Clássico bolo de cenoura com cobertura de chocolate',
                preco=42.90, estoque_atual=6,  estoque_minimo=3,
                categoria_id=cats['Bolos Tradicionais'].id),
        Produto(nome='Bolo de Fubá',
                descricao='Bolo de fubá com erva-doce, receita da vovó',
                preco=35.00, estoque_atual=4,  estoque_minimo=2,
                categoria_id=cats['Bolos Tradicionais'].id),
        Produto(nome='Bolo de Milho Verde',
                descricao='Bolo úmido de milho verde com queijo',
                preco=38.00, estoque_atual=5,  estoque_minimo=2,
                categoria_id=cats['Bolos Tradicionais'].id),
        Produto(nome='Bolo de Banana com Canela',
                descricao='Bolo de banana caramelizada com canela e nozes',
                preco=40.00, estoque_atual=3,  estoque_minimo=2,
                categoria_id=cats['Bolos Tradicionais'].id),
        Produto(nome='Bolo de Limão',
                descricao='Bolo de limão siciliano com glacê de limão',
                preco=44.90, estoque_atual=0,  estoque_minimo=2,
                ativo=True,  # disponivel=False pois estoque=0
                categoria_id=cats['Bolos Tradicionais'].id),

        # ── Bolos Decorados ─────────────────────────────────
        Produto(nome='Bolo Temático Infantil (1kg)',
                descricao='Bolo decorado personalizado, tema a combinar — encomenda',
                preco=120.00, estoque_atual=2, estoque_minimo=1,
                categoria_id=cats['Bolos Decorados'].id),
        Produto(nome='Bolo Naked Cake (2 andares)',
                descricao='Bolo rústico com recheio de chantilly e frutas vermelhas',
                preco=180.00, estoque_atual=1, estoque_minimo=1,
                categoria_id=cats['Bolos Decorados'].id),
        Produto(nome='Bolo de Casamento (por andar)',
                descricao='Bolo de casamento com pasta americana — encomenda',
                preco=250.00, estoque_atual=0, estoque_minimo=1,
                ativo=False,  # temporariamente fora do cardápio
                categoria_id=cats['Bolos Decorados'].id),

        # ── Tortas ──────────────────────────────────────────
        Produto(nome='Torta de Frango',
                descricao='Torta salgada de frango desfiado com catupiry',
                preco=55.00, estoque_atual=4, estoque_minimo=2,
                categoria_id=cats['Tortas'].id),
        Produto(nome='Torta de Palmito',
                descricao='Torta cremosa de palmito ao molho branco',
                preco=58.00, estoque_atual=3, estoque_minimo=2,
                categoria_id=cats['Tortas'].id),
        Produto(nome='Torta de Morango',
                descricao='Torta doce com creme e morangos frescos',
                preco=62.00, estoque_atual=5, estoque_minimo=2,
                categoria_id=cats['Tortas'].id),
        Produto(nome='Torta de Maçã',
                descricao='Torta americana de maçã com canela e calda',
                preco=52.00, estoque_atual=4, estoque_minimo=2,
                categoria_id=cats['Tortas'].id),

        # ── Docinhos ────────────────────────────────────────
        Produto(nome='Brigadeiro Tradicional (caixa 30un)',
                descricao='Brigadeiros de chocolate belga enrolados no granulado',
                preco=45.00, estoque_atual=10, estoque_minimo=5,
                categoria_id=cats['Docinhos'].id),
        Produto(nome='Beijinho (caixa 30un)',
                descricao='Beijinhos de coco com cravo-da-índia',
                preco=40.00, estoque_atual=8,  estoque_minimo=5,
                categoria_id=cats['Docinhos'].id),
        Produto(nome='Mix de Docinhos (caixa 50un)',
                descricao='Seleção com brigadeiro, beijinho, cajuzinho e olho-de-sogra',
                preco=75.00, estoque_atual=6,  estoque_minimo=3,
                categoria_id=cats['Docinhos'].id),

        # ── Bebidas ─────────────────────────────────────────
        Produto(nome='Café Especial (200ml)',
                descricao='Café coado na hora, grão selecionado',
                preco=6.00,  estoque_atual=50, estoque_minimo=10,
                categoria_id=cats['Bebidas'].id),
        Produto(nome='Chá Gelado de Limão (300ml)',
                descricao='Chá verde com limão e hortelã',
                preco=8.00,  estoque_atual=30, estoque_minimo=10,
                categoria_id=cats['Bebidas'].id),
        Produto(nome='Suco de Laranja Natural (300ml)',
                descricao='Suco espremido na hora',
                preco=9.00,  estoque_atual=20, estoque_minimo=8,
                categoria_id=cats['Bebidas'].id),
    ]

    db.session.add_all(produtos)
    db.session.commit()
    print(f'    ✓ {len(produtos)} produtos inseridos')
    return produtos


def seed_clientes():
    """Insere clientes de exemplo."""
    print('  Inserindo clientes...')
    clientes = [
        Cliente(nome='Ana Paula Ferreira',    email='ana.ferreira@email.com',
                telefone='(11) 98765-4321',   endereco='Rua das Flores, 123 — Jardim Primavera'),
        Cliente(nome='Carlos Eduardo Lima',   email='carlos.lima@gmail.com',
                telefone='(11) 91234-5678',   endereco='Av. Brasil, 456 — Centro'),
        Cliente(nome='Mariana Souza',         email='mariana.souza@hotmail.com',
                telefone='(11) 99999-0001',   endereco='Rua XV de Novembro, 789'),
        Cliente(nome='Roberto Alves',         email='r.alves@empresa.com.br',
                telefone='(11) 93333-2222',   endereco='Rua do Comércio, 10 — Sala 5'),
        Cliente(nome='Fernanda Costa',        email='fer.costa@email.com',
                telefone='(11) 97777-8888',   endereco='Alameda Santos, 321'),
        Cliente(nome='João Pedro Nascimento', email='joaopedro@email.com',
                telefone='(11) 96666-5544',   endereco='Rua Augusta, 654'),
    ]
    db.session.add_all(clientes)
    db.session.commit()
    print(f'    ✓ {len(clientes)} clientes inseridos')
    return clientes


def seed_pedidos(clientes, produtos):
    """Insere pedidos com diferentes status."""
    print('  Inserindo pedidos...')

    # Mapa nome → produto para facilitar
    p = {prod.nome: prod for prod in produtos}
    c = clientes

    pedidos_criados = []

    # Pedido 1 — Ana Paula — entregue
    ped1 = Pedido(cliente_id=c[0].id, status='entregue', observacoes='Sem glúten, por favor')
    db.session.add(ped1)
    db.session.flush()
    ped1.itens.append(ItemPedido(pedido_id=ped1.id, produto_id=p['Bolo de Chocolate'].id,        quantidade=1, preco_unitario=48.90))
    ped1.itens.append(ItemPedido(pedido_id=ped1.id, produto_id=p['Café Especial (200ml)'].id,    quantidade=2, preco_unitario=6.00))
    ped1.calcular_total()
    pedidos_criados.append(ped1)

    # Pedido 2 — Carlos — em preparo
    ped2 = Pedido(cliente_id=c[1].id, status='em_preparo', observacoes='Retirada às 18h')
    db.session.add(ped2)
    db.session.flush()
    ped2.itens.append(ItemPedido(pedido_id=ped2.id, produto_id=p['Brigadeiro Tradicional (caixa 30un)'].id, quantidade=2, preco_unitario=45.00))
    ped2.itens.append(ItemPedido(pedido_id=ped2.id, produto_id=p['Torta de Morango'].id,                    quantidade=1, preco_unitario=62.00))
    ped2.calcular_total()
    pedidos_criados.append(ped2)

    # Pedido 3 — Mariana — pendente
    ped3 = Pedido(cliente_id=c[2].id, status='pendente')
    db.session.add(ped3)
    db.session.flush()
    ped3.itens.append(ItemPedido(pedido_id=ped3.id, produto_id=p['Bolo de Cenoura com Chocolate'].id, quantidade=1, preco_unitario=42.90))
    ped3.calcular_total()
    pedidos_criados.append(ped3)

    # Pedido 4 — Roberto — pronto
    ped4 = Pedido(cliente_id=c[3].id, status='pronto', observacoes='Entrega no escritório')
    db.session.add(ped4)
    db.session.flush()
    ped4.itens.append(ItemPedido(pedido_id=ped4.id, produto_id=p['Torta de Frango'].id,              quantidade=2, preco_unitario=55.00))
    ped4.itens.append(ItemPedido(pedido_id=ped4.id, produto_id=p['Torta de Palmito'].id,             quantidade=1, preco_unitario=58.00))
    ped4.itens.append(ItemPedido(pedido_id=ped4.id, produto_id=p['Suco de Laranja Natural (300ml)'].id, quantidade=4, preco_unitario=9.00))
    ped4.calcular_total()
    pedidos_criados.append(ped4)

    # Pedido 5 — Fernanda — cancelado
    ped5 = Pedido(cliente_id=c[4].id, status='cancelado', observacoes='Desmarcou o evento')
    db.session.add(ped5)
    db.session.flush()
    ped5.itens.append(ItemPedido(pedido_id=ped5.id, produto_id=p['Bolo Temático Infantil (1kg)'].id, quantidade=1, preco_unitario=120.00))
    ped5.calcular_total()
    pedidos_criados.append(ped5)

    # Pedido 6 — João Pedro — pendente (recém criado)
    ped6 = Pedido(cliente_id=c[5].id, status='pendente', observacoes='WhatsApp para confirmar endereço')
    db.session.add(ped6)
    db.session.flush()
    ped6.itens.append(ItemPedido(pedido_id=ped6.id, produto_id=p['Mix de Docinhos (caixa 50un)'].id, quantidade=3, preco_unitario=75.00))
    ped6.itens.append(ItemPedido(pedido_id=ped6.id, produto_id=p['Bolo Naked Cake (2 andares)'].id,  quantidade=1, preco_unitario=180.00))
    ped6.calcular_total()
    pedidos_criados.append(ped6)

    db.session.commit()
    print(f'    ✓ {len(pedidos_criados)} pedidos inseridos')
    return pedidos_criados


def seed_sensores(produtos):
    """Insere sensores IoT e leituras simuladas."""
    print('  Inserindo sensores IoT...')

    p = {prod.nome: prod for prod in produtos}

    sensores = [
        SensorEstoque(produto_id=p['Bolo de Chocolate'].id,
                      descricao='Sensor de estoque — Farinha de trigo',
                      unidade='%', nivel_critico=20.0),

        SensorEstoque(produto_id=p['Bolo de Cenoura com Chocolate'].id,
                      descricao='Sensor de estoque — Açúcar refinado',
                      unidade='%', nivel_critico=15.0),

        SensorEstoque(produto_id=p['Brigadeiro Tradicional (caixa 30un)'].id,
                      descricao='Sensor de estoque — Chocolate em pó',
                      unidade='%', nivel_critico=25.0),

        SensorEstoque(produto_id=p['Torta de Frango'].id,
                      descricao='Sensor de temperatura — Câmara fria',
                      unidade='°C', nivel_critico=8.0),
    ]

    db.session.add_all(sensores)
    db.session.flush()

    # Leituras simuladas históricas
    leituras_config = [
        # (sensor_idx, [(valor, gera_alerta), ...])
        (0, [(85.0, False), (72.0, False), (58.0, False), (40.0, False), (22.0, False), (15.0, True)]),
        (1, [(90.0, False), (75.0, False), (60.0, False), (38.0, False), (20.0, False), (12.0, True)]),
        (2, [(95.0, False), (80.0, False), (65.0, False), (45.0, False), (28.0, False), (22.0, True)]),
        (3, [(4.0,  False), (4.5, False),  (5.0, False),  (5.5, False),  (6.0, False),  (6.5, False)]),
    ]

    alertas_criados = 0
    for sensor_idx, leituras in leituras_config:
        sensor = sensores[sensor_idx]
        for valor, _ in leituras:
            alerta_disparado = sensor.verificar_alerta_valor(valor)
            leitura = LeituraSensor(
                sensor_id=sensor.id,
                valor_lido=valor,
                alerta_disparado=alerta_disparado
            )
            db.session.add(leitura)

            if alerta_disparado:
                alerta = Alerta(
                    sensor_id=sensor.id,
                    mensagem=(
                        f'⚠️ Estoque crítico! {sensor.descricao}: '
                        f'{valor}{sensor.unidade} '
                        f'(mínimo: {sensor.nivel_critico}{sensor.unidade})'
                    ),
                    nivel='critico',
                    resolvido=False
                )
                db.session.add(alerta)
                alertas_criados += 1

    db.session.commit()
    total_leituras = sum(len(l) for _, l in leituras_config)
    print(f'    ✓ {len(sensores)} sensores inseridos')
    print(f'    ✓ {total_leituras} leituras inseridas')
    print(f'    ✓ {alertas_criados} alertas críticos gerados')


def imprimir_resumo():
    """Imprime um resumo do banco após o seed."""
    from app.models.sensor import LeituraSensor, Alerta

    print()
    print('─' * 50)
    print('  RESUMO DO BANCO DE DADOS')
    print('─' * 50)
    print(f'  Categorias : {Categoria.query.count()}')
    print(f'  Produtos   : {Produto.query.count()} total  |  {Produto.query.filter_by(ativo=True).count()} ativos')
    print(f'  Clientes   : {Cliente.query.count()}')
    print(f'  Pedidos    : {Pedido.query.count()} total')

    for status in ['pendente', 'em_preparo', 'pronto', 'entregue', 'cancelado']:
        qtd = Pedido.query.filter_by(status=status).count()
        print(f'    → {status:12s}: {qtd}')

    print(f'  Sensores   : {Sensor.query.count()}')
    print(f'  Leituras   : {LeituraSensor.query.count()}')
    print(f'  Alertas    : {Alerta.query.filter_by(resolvido=False).count()} não resolvidos')
    print('─' * 50)


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()

        print()
        print('=' * 50)
        print('  SEED — Populando banco de dados')
        print('=' * 50)

        limpar_banco()
        cats     = seed_categorias()
        produtos = seed_produtos(cats)
        clientes = seed_clientes()
        seed_pedidos(clientes, produtos)
        seed_sensores(produtos)
        imprimir_resumo()

        print()
        print('  Banco populado com sucesso! ✓')
        print('  Rode: python run.py  para iniciar o servidor')
        print('=' * 50)
