"""
run.py — Ponto de entrada da aplicação completa.

Inicia:
  1. Servidor Flask (API + frontend)
  2. Módulo IoT em thread background (automático)

Como rodar:
    pip install flask flask-sqlalchemy requests
    python database/seed.py     # popula o banco (só na primeira vez)
    python run.py               # inicia tudo

Acesse:
    http://localhost:5000/iot              -> Dashboard IoT em tempo real
    http://localhost:5000/api/iot/status   -> Status do módulo em JSON
    http://localhost:5000/api/produtos     -> API de produtos
    http://localhost:5000/api/pedidos      -> API de pedidos
    http://localhost:5000/api/clientes     -> API de clientes
    http://localhost:5000/api/sensores/alertas -> Alertas IoT
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    print()
    print('╔══════════════════════════════════════════╗')
    print('║   Loja de Bolos — Sistema Completo       ║')
    print('╠══════════════════════════════════════════╣')
    print('║  Flask  → http://localhost:5000          ║')
    print('║  IoT    → http://localhost:5000/iot      ║')
    print('║  Ctrl+C para encerrar                    ║')
    print('╚══════════════════════════════════════════╝')
    print()
    # use_reloader=False evita que o IoT inicie duas vezes no debug
    app.run(debug=True, use_reloader=False)
