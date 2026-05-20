"""
Simulador de Sensor IoT — módulo iot/sensor_simulado.py

Simula leituras periódicas de sensores de estoque e envia
os dados para a API Flask via HTTP.

Como executar (em terminal separado, com o Flask rodando):
    python iot/sensor_simulado.py
"""

import time
import random
import requests
from datetime import datetime

API_URL = 'http://localhost:5000/api/sensores'

# Configuração dos sensores simulados
# Cada entrada representa um sensor cadastrado no banco
SENSORES = [
    {'sensor_id': 1, 'nome': 'Farinha',  'nivel': 75.0},
    {'sensor_id': 2, 'nome': 'Açúcar',   'nivel': 45.0},
    {'sensor_id': 3, 'nome': 'Manteiga', 'nivel': 18.0},  # já começa crítico
]


def simular_leitura(sensor):
    """
    Simula uma variação realista no nível do sensor.
    O nível cai gradualmente ao longo do tempo (consumo),
    com pequenas variações aleatórias.

    Args:
        sensor (dict): Dados do sensor com nível atual.

    Returns:
        float: Novo nível simulado.
    """
    consumo = random.uniform(0.5, 3.0)       # consumo normal
    variacao = random.uniform(-0.5, 0.5)     # ruído do sensor
    novo_nivel = sensor['nivel'] - consumo + variacao
    novo_nivel = max(0.0, min(100.0, novo_nivel))  # limita entre 0 e 100
    sensor['nivel'] = novo_nivel
    return round(novo_nivel, 2)


def enviar_leitura(sensor_id, valor):
    """
    Envia uma leitura para a API Flask.

    Args:
        sensor_id (int): ID do sensor no banco de dados.
        valor (float): Valor lido pelo sensor.

    Returns:
        bool: True se enviado com sucesso.
    """
    try:
        resposta = requests.post(
            f'{API_URL}/{sensor_id}/leitura',
            json={'valor': valor},
            timeout=3
        )
        return resposta.status_code == 201
    except requests.exceptions.ConnectionError:
        print('  [ERRO] Não foi possível conectar à API. Flask está rodando?')
        return False


def executar_simulacao(intervalo_segundos=10, ciclos=None):
    """
    Loop principal do simulador.

    Args:
        intervalo_segundos (int): Tempo entre cada rodada de leituras.
        ciclos (int|None): Número de ciclos. None = infinito.
    """
    print('=' * 50)
    print('  Simulador IoT — Loja de Bolos')
    print(f'  Intervalo: {intervalo_segundos}s | Sensores: {len(SENSORES)}')
    print('=' * 50)

    ciclo = 0
    while ciclos is None or ciclo < ciclos:
        ciclo += 1
        agora = datetime.now().strftime('%H:%M:%S')
        print(f'\n[{agora}] Ciclo #{ciclo}')

        for sensor in SENSORES:
            valor = simular_leitura(sensor)
            sucesso = enviar_leitura(sensor['sensor_id'], valor)

            status = '✓' if sucesso else '✗'
            alerta = ' ⚠️  CRÍTICO!' if valor <= 20 else ''
            print(f'  {status} {sensor["nome"]:10s} → {valor:6.2f}%{alerta}')

        time.sleep(intervalo_segundos)


if __name__ == '__main__':
    executar_simulacao(intervalo_segundos=10)
