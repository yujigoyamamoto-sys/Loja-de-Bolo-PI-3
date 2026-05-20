"""
iot/gerenciador.py — Gerenciador central do módulo IoT

Responsável por:
  - Iniciar/parar o loop de leituras em uma thread separada
  - Gerenciar múltiplos sensores simultaneamente
  - Enviar leituras para a API Flask via HTTP
  - Registrar logs de atividade

Como usar standalone:
    python iot/gerenciador.py

Como usar junto com o Flask (em run.py):
    from iot.gerenciador import iniciar_iot
    iniciar_iot()
"""

import time
import random
import threading
import requests
import logging
from datetime import datetime

# ─────────────────────────────────────────────────────────
# Configuração de logging
# ─────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s IoT | %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger('iot')

API_BASE = 'http://localhost:5000/api/sensores'
INTERVALO_PADRAO = 8   # segundos entre cada rodada de leituras


# ─────────────────────────────────────────────────────────
# Classe: SensorVirtual
# Representa um sensor físico simulado em software
# ─────────────────────────────────────────────────────────
class SensorVirtual:
    """
    Simula o comportamento de um sensor físico IoT.

    Cada sensor tem:
      - Um nível atual que varia ao longo do tempo
      - Uma taxa de consumo (quanto cai por ciclo)
      - Um ruído aleatório (simula variação do hardware)
      - Um nível crítico abaixo do qual gera alerta

    Conceito de POO: encapsula o estado e comportamento
    do sensor físico dentro de um único objeto Python.
    """

    def __init__(self, sensor_id, nome, nivel_inicial,
                 nivel_critico, taxa_consumo, unidade='%',
                 modo='consumo'):
        """
        Args:
            sensor_id (int):      ID correspondente no banco de dados.
            nome (str):           Nome descritivo para o log.
            nivel_inicial (float):Nível de partida (0–100 ou °C etc.).
            nivel_critico (float):Limite que dispara alerta.
            taxa_consumo (float): Quanto o nível cai por ciclo (média).
            unidade (str):        Unidade de medida exibida no log.
            modo (str):           'consumo' (cai) | 'temperatura' (oscila).
        """
        self.sensor_id     = sensor_id
        self.nome          = nome
        self.nivel_atual   = nivel_inicial
        self.nivel_critico = nivel_critico
        self.taxa_consumo  = taxa_consumo
        self.unidade       = unidade
        self.modo          = modo
        self.historico     = []       # últimas leituras em memória
        self.total_leituras = 0
        self.total_alertas  = 0

    def simular_leitura(self):
        """
        Calcula o próximo valor simulado do sensor.

        Modo 'consumo': nível cai gradualmente (ingredientes).
        Modo 'temperatura': oscila em torno de um ponto (câmara fria).

        Returns:
            float: Valor lido simulado.
        """
        if self.modo == 'consumo':
            # Consome entre 80% e 120% da taxa média + ruído pequeno
            consumo  = self.taxa_consumo * random.uniform(0.8, 1.2)
            ruido    = random.uniform(-0.3, 0.3)
            novo     = self.nivel_atual - consumo + ruido
            # Limita entre 0 e 100
            self.nivel_atual = max(0.0, min(100.0, novo))

        elif self.modo == 'temperatura':
            # Oscila ±0.5°C em torno do valor atual
            self.nivel_atual += random.uniform(-0.5, 0.5)
            # Mantém dentro de uma faixa realista (2–10°C p/ câmara fria)
            self.nivel_atual = max(2.0, min(10.0, self.nivel_atual))

        valor = round(self.nivel_atual, 2)
        self.historico.append(valor)
        if len(self.historico) > 20:   # mantém só as últimas 20 leituras
            self.historico.pop(0)

        self.total_leituras += 1
        return valor

    def esta_em_alerta(self):
        """Verifica se o nível atual está abaixo do crítico."""
        return self.nivel_atual <= self.nivel_critico

    def icone_status(self):
        """Retorna um ícone visual para o log."""
        if self.nivel_atual <= self.nivel_critico:
            return '🚨'
        elif self.nivel_atual <= self.nivel_critico * 1.5:
            return '⚠️ '
        else:
            return '✅'

    def __repr__(self):
        return (f'SensorVirtual(id={self.sensor_id}, '
                f'nome={self.nome}, '
                f'nivel={self.nivel_atual:.1f}{self.unidade})')


# ─────────────────────────────────────────────────────────
# Classe: GerenciadorIoT
# Orquestra todos os sensores em uma thread dedicada
# ─────────────────────────────────────────────────────────
class GerenciadorIoT:
    """
    Gerencia o ciclo de vida do módulo IoT.

    Responsabilidades:
      - Manter a lista de sensores virtuais
      - Rodar o loop de leituras em background (threading)
      - Enviar dados para a API Flask
      - Expor estatísticas para o dashboard

    Conceito de POO: abstrai toda a complexidade do IoT
    atrás de uma interface simples (iniciar/parar/status).
    """

    def __init__(self, intervalo=INTERVALO_PADRAO):
        self.intervalo  = intervalo
        self.sensores   = []          # lista de SensorVirtual
        self.rodando    = False
        self._thread    = None
        self.ciclos     = 0
        self.erros_api  = 0
        self.inicio     = None

    def adicionar_sensor(self, sensor: SensorVirtual):
        """Registra um sensor virtual no gerenciador."""
        self.sensores.append(sensor)
        log.info(f'Sensor registrado: {sensor.nome} (id={sensor.sensor_id})')

    def iniciar(self):
        """Inicia o loop de leituras em uma thread separada (non-blocking)."""
        if self.rodando:
            log.warning('Gerenciador já está rodando.')
            return

        self.rodando = True
        self.inicio  = datetime.now()
        self._thread = threading.Thread(
            target=self._loop,
            daemon=True,     # encerra junto com o processo principal
            name='IoT-Loop'
        )
        self._thread.start()
        log.info(f'Módulo IoT iniciado — {len(self.sensores)} sensor(es) | intervalo={self.intervalo}s')

    def parar(self):
        """Para o loop de leituras."""
        self.rodando = False
        log.info('Módulo IoT encerrado.')

    def _loop(self):
        """Loop principal (roda em thread separada)."""
        while self.rodando:
            self.ciclos += 1
            log.info(f'──── Ciclo #{self.ciclos} ────')

            for sensor in self.sensores:
                valor = sensor.simular_leitura()
                sucesso = self._enviar_leitura(sensor.sensor_id, valor)

                if sucesso:
                    if sensor.esta_em_alerta():
                        sensor.total_alertas += 1
                    log.info(
                        f'{sensor.icone_status()} {sensor.nome:<35} '
                        f'{valor:>7.2f} {sensor.unidade}'
                    )
                else:
                    log.warning(f'  ✗ Falha ao enviar leitura do sensor {sensor.nome}')

            time.sleep(self.intervalo)

    def _enviar_leitura(self, sensor_id, valor):
        """
        Envia uma leitura para a API Flask via HTTP POST.

        Args:
            sensor_id (int): ID do sensor no banco.
            valor (float):   Valor lido.

        Returns:
            bool: True se enviado com sucesso.
        """
        try:
            resp = requests.post(
                f'{API_BASE}/{sensor_id}/leitura',
                json={'valor': valor},
                timeout=3
            )
            return resp.status_code == 201
        except requests.exceptions.ConnectionError:
            self.erros_api += 1
            return False
        except Exception as e:
            self.erros_api += 1
            log.error(f'Erro inesperado ao enviar leitura: {e}')
            return False

    def status(self):
        """
        Retorna um dicionário com o status atual do módulo IoT.
        Usado pelo endpoint /api/iot/status.
        """
        uptime = None
        if self.inicio:
            delta = datetime.now() - self.inicio
            horas, resto = divmod(int(delta.total_seconds()), 3600)
            minutos, segs = divmod(resto, 60)
            uptime = f'{horas:02d}:{minutos:02d}:{segs:02d}'

        return {
            'rodando':     self.rodando,
            'ciclos':      self.ciclos,
            'erros_api':   self.erros_api,
            'uptime':      uptime,
            'sensores': [
                {
                    'id':            s.sensor_id,
                    'nome':          s.nome,
                    'nivel_atual':   round(s.nivel_atual, 2),
                    'nivel_critico': s.nivel_critico,
                    'unidade':       s.unidade,
                    'em_alerta':     s.esta_em_alerta(),
                    'total_leituras': s.total_leituras,
                    'total_alertas':  s.total_alertas,
                    'historico':     s.historico[-10:],  # últimas 10
                }
                for s in self.sensores
            ]
        }


# ─────────────────────────────────────────────────────────
# Instância global do gerenciador (singleton)
# ─────────────────────────────────────────────────────────
gerenciador = GerenciadorIoT(intervalo=8)

# Sensores pré-configurados (devem corresponder aos IDs no banco)
gerenciador.adicionar_sensor(SensorVirtual(
    sensor_id=1, nome='Farinha de Trigo',
    nivel_inicial=55.0, nivel_critico=20.0,
    taxa_consumo=1.5, unidade='%', modo='consumo'
))
gerenciador.adicionar_sensor(SensorVirtual(
    sensor_id=2, nome='Açúcar Refinado',
    nivel_inicial=40.0, nivel_critico=15.0,
    taxa_consumo=1.2, unidade='%', modo='consumo'
))
gerenciador.adicionar_sensor(SensorVirtual(
    sensor_id=3, nome='Chocolate em Pó',
    nivel_inicial=30.0, nivel_critico=25.0,
    taxa_consumo=1.0, unidade='%', modo='consumo'
))
gerenciador.adicionar_sensor(SensorVirtual(
    sensor_id=4, nome='Câmara Fria',
    nivel_inicial=5.0, nivel_critico=8.0,
    taxa_consumo=0.0, unidade='°C', modo='temperatura'
))


def iniciar_iot():
    """Função pública para iniciar o IoT (chamada pelo run.py)."""
    gerenciador.iniciar()


# ─────────────────────────────────────────────────────────
# Execução standalone (sem Flask)
# ─────────────────────────────────────────────────────────
if __name__ == '__main__':
    print('=' * 55)
    print('  Módulo IoT — Loja de Bolos (standalone)')
    print('  Ctrl+C para encerrar')
    print('=' * 55)
    gerenciador.iniciar()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        gerenciador.parar()
        print('\n  Módulo IoT encerrado.')
