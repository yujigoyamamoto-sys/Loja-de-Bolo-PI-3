# 🎂 Loja de Bolos — Sistema de Gestão Digital com IoT
**Projeto Integrador · 3º Semestre · CCOMP 2025**

---

## ▶ Rodar localmente (demonstração para o professor)

```bash
# 1. Instalar dependências
pip install flask flask-sqlalchemy requests

# 2. Popular o banco (só na primeira vez)
python database/seed.py

# 3. Iniciar o sistema
python run.py
```

Abra o navegador em:
- **http://localhost:5000** → Painel Administrativo
- **http://localhost:5000/iot** → Dashboard IoT em tempo real

---

## 🌐 Deploy online — Render.com (gratuito)

### Pré-requisitos
- Conta no [GitHub](https://github.com)
- Conta no [Render.com](https://render.com) (gratuita)

### Passo 1 — Subir o código no GitHub
```bash
git init
git add .
git commit -m "projeto loja de bolos"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/loja-bolos.git
git push -u origin main
```

### Passo 2 — Criar o serviço no Render
1. Acesse [render.com](https://render.com) → **New +** → **Web Service**
2. Conecte sua conta do GitHub
3. Selecione o repositório `loja-bolos`
4. Preencha as configurações:
   - **Name:** loja-bolos
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn run:app`
   - **Plan:** Free
5. Clique em **Create Web Service**

Após ~3 minutos o site estará disponível em:
`https://loja-bolos.onrender.com`

### ⚠️ Observação sobre o banco de dados
O SQLite no Render é temporário (os dados somem quando o servidor reinicia).
Para demonstração acadêmica isso é suficiente — o seed roda automaticamente.

Para persistência permanente: adicione um banco PostgreSQL gratuito no próprio Render
e atualize a variável `SQLALCHEMY_DATABASE_URI` no `app/__init__.py`.

---

## 📁 Estrutura do projeto

```
loja-bolos/
├── run.py                    ← inicia o sistema completo
├── Procfile                  ← configuração para o Render
├── requirements.txt          ← dependências Python
├── app/
│   ├── __init__.py           ← cria o Flask + banco
│   ├── models/               ← classes POO (Produto, Pedido, Cliente...)
│   └── routes/               ← API REST + painel admin
├── database/
│   ├── schema.sql            ← documentação do banco
│   ├── seed.py               ← dados iniciais realistas
│   └── consultas.sql         ← consultas SQL de exemplo
└── iot/
    ├── gerenciador.py        ← módulo IoT com threading
    └── sensor_simulado.py    ← simulador standalone
```

---

## 🛠 Tecnologias utilizadas

| Camada | Tecnologia |
|--------|-----------|
| Backend | Python 3.x + Flask |
| Banco de dados | SQLite + SQLAlchemy |
| Frontend | HTML + CSS + JavaScript |
| IoT | Python + Threading + SSE |
| Deploy | Render.com / Gunicorn |

---

## 📡 Endpoints da API

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Painel administrativo |
| GET | `/iot` | Dashboard IoT |
| GET | `/api/produtos/` | Lista produtos |
| POST | `/api/produtos/` | Cadastra produto |
| GET | `/api/pedidos/` | Lista pedidos |
| POST | `/api/pedidos/` | Cria pedido |
| PATCH | `/api/pedidos/:id/status` | Atualiza status |
| GET | `/api/clientes/` | Lista clientes |
| GET | `/api/sensores/alertas` | Alertas IoT |
| GET | `/api/iot/status` | Status do módulo IoT |
| GET | `/api/iot/stream` | SSE em tempo real |

---

*Desenvolvido para o Projeto Integrador — CCOMP 2025*
