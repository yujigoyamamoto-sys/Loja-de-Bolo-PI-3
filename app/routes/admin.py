"""
app/routes/admin.py — Serve o painel administrativo HTML.
"""
from flask import Blueprint, render_template

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
@admin_bp.route('/admin')
def painel():
    """Serve o painel administrativo."""
    return render_template('admin.html')

@admin_bp.route('/loja')
def loja():
    """Serve o painel do cliente (cardápio + carrinho)."""
    return render_template('cliente.html')
