#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A BATERIA DOS SCRIPTS DA PUBLICAÇÃO (.github/scripts/)
======================================================
Corre em local, NÃO no CI (como a .github/test-guardas.mjs): prova o que os
scripts fazem em casos que os dados de hoje não têm, e um teste falhado não
pode parar uma publicação.

    python3 .github/test-scripts.py

O repositório não se toca: o servidor só lê.

O que prova:
  · prerender.py, o servidor do Chrome do pré-render aguenta a rajada de
    pedidos de uma página. A fila do socketserver é de 5, e o Chrome abre uma
    ligação por ficheiro, todas ao mesmo tempo: no macOS as que passavam da
    fila levavam RESET, e um data/*.json perdido deixava no HTML congelado o
    que lá estava da corrida anterior (o app.js não avisa). O mesmo defeito, e
    a mesma correção, que no site da PokeAuto (1 dez 2026).
"""
import os
import socket
import sys
import threading

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(AQUI, 'scripts')
sys.path.insert(0, SCRIPTS)
import prerender  # noqa: E402  (só a biblioteca-padrão: o Chrome não arranca)

certas = 0
falhas = 0


def certo(cond, msg, extra=''):
    global certas, falhas
    if cond:
        certas += 1
    else:
        falhas += 1
        print('  ✗ %s%s' % (msg, ('  — %s' % (extra,)) if extra != '' else ''))


def grupo(titulo):
    print('\n%s' % titulo)


def porta_livre():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def rajada(porta, n):
    """n ligações ao mesmo tempo, cada uma a pedir o data/site.json; devolve o que se perdeu."""
    barreira = threading.Barrier(n)
    erros = []

    def uma():
        try:
            barreira.wait(timeout=10)
            s = socket.create_connection(('127.0.0.1', porta), timeout=10)
            s.sendall(b'GET /data/site.json HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n')
            dados = b''
            while True:
                b = s.recv(65536)
                if not b:
                    break
                dados += b
            s.close()
            if not dados.startswith(b'HTTP/1.0 200'):
                erros.append('resposta %r' % dados[:30])
        except Exception as e:  # noqa: BLE001 — conta-se o que for: RESET, recusa, tempo
            erros.append(type(e).__name__)
    fios = [threading.Thread(target=uma) for _ in range(n)]
    for f in fios:
        f.start()
    for f in fios:
        f.join()
    return erros


grupo('prerender.py: o servidor do pré-render aguenta a rajada de pedidos de uma página')

porta_ensaio = porta_livre()
servidor = prerender.servir(porta_ensaio)
try:
    perdidas = []
    for _ in range(5):
        perdidas += rajada(porta_ensaio, 30)
finally:
    servidor.shutdown()
    servidor.server_close()
certo(not perdidas, 'cinco rajadas de 30 ligações ao mesmo tempo: nenhuma recusada nem cortada (%d perdidas)' % len(perdidas),
      sorted(set(perdidas)))


print('\n%s test-scripts: %d certas, %d falhadas' % ('✗' if falhas else '✓', certas, falhas))
sys.exit(1 if falhas or not certas else 0)
