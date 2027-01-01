"""Banco de dados (SQLite): conexão, tabelas e dados iniciais."""
# SQLite já vem com o Python; Path localiza o arquivo do banco
import sqlite3
from pathlib import Path

CAMINHO = Path(__file__).with_name("clinica.db")

# Estrutura das tabelas: um tutor tem vários pets; um pet tem vários agendamentos
ESQUEMA = """
CREATE TABLE IF NOT EXISTS tutor (
  id INTEGER PRIMARY KEY, nome TEXT NOT NULL, telefone TEXT NOT NULL,
  email TEXT, endereco TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS pet (
  id INTEGER PRIMARY KEY, tutor_id INTEGER NOT NULL REFERENCES tutor(id),
  nome TEXT NOT NULL, especie TEXT NOT NULL, raca TEXT, porte TEXT NOT NULL,
  nascimento TEXT, idade_anos INTEGER, idade_meses INTEGER);
CREATE TABLE IF NOT EXISTS servico (
  id INTEGER PRIMARY KEY, nome TEXT UNIQUE NOT NULL, area TEXT NOT NULL,
  duracao INTEGER NOT NULL, preco_p REAL, preco_m REAL, preco_g REAL);
CREATE TABLE IF NOT EXISTS agendamento (
  id INTEGER PRIMARY KEY, pet_id INTEGER NOT NULL REFERENCES pet(id),
  servico_id INTEGER NOT NULL REFERENCES servico(id), area TEXT NOT NULL,
  inicio TEXT NOT NULL, fim TEXT NOT NULL,
  valor REAL NOT NULL);  -- valor cobrado na época (não muda com reajuste)
"""

# (nome, área que atende, duração em minutos, preço P, M, G)
# Para mudar preços, edite aqui e apague o clinica.db (apaga os agendamentos)
SERVICOS = [
    ("Consulta geral", "Clínico geral", 30, 150, 150, 150),
    ("Consulta dermatológica", "Dermatologia", 60, 220, 220, 220),
    ("Vacinação", "Clínico geral", 30, 90, 90, 90),
    ("Banho", "Estética", 60, 50, 70, 95),
    ("Tosa", "Estética", 60, 60, 80, 110),
    ("Banho e tosa", "Estética", 90, 95, 130, 180),
    ("Corte de unhas", "Estética", 30, 25, 30, 40),
]


def conectar():
    """Abre a conexão; isolation_level=None deixa a transação sob nosso controle."""
    con = sqlite3.connect(CAMINHO, timeout=10, isolation_level=None)
    con.row_factory = sqlite3.Row            # permite acessar coluna pelo nome
    con.execute("PRAGMA foreign_keys = ON")  # ativa as chaves estrangeiras
    return con


def iniciar():
    """Cria as tabelas e cadastra os serviços (sem duplicar)."""
    con = conectar()
    con.executescript(ESQUEMA)
    con.executemany(
        "INSERT OR IGNORE INTO servico (nome, area, duracao, preco_p, preco_m, preco_g) "
        "VALUES (?,?,?,?,?,?)", SERVICOS)
    con.close()
