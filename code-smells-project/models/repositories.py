import sqlite3
import os
from werkzeug.security import generate_password_hash

_db = None

def get_db():
    global _db
    if _db is None:
        from config.settings import Settings
        _db = sqlite3.connect(Settings.DATABASE, check_same_thread=False)
        _db.row_factory = sqlite3.Row
        init_db(_db)
    return _db

def init_db(db):
    db.executescript('''
    CREATE TABLE IF NOT EXISTS produtos (id INTEGER PRIMARY KEY AUTOINCREMENT,nome TEXT,descricao TEXT,preco REAL,estoque INTEGER,categoria TEXT,ativo INTEGER DEFAULT 1,criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY AUTOINCREMENT,nome TEXT,email TEXT,senha TEXT,tipo TEXT DEFAULT 'cliente',criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS pedidos (id INTEGER PRIMARY KEY AUTOINCREMENT,usuario_id INTEGER,status TEXT DEFAULT 'pendente',total REAL,criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS itens_pedido (id INTEGER PRIMARY KEY AUTOINCREMENT,pedido_id INTEGER,produto_id INTEGER,quantidade INTEGER,preco_unitario REAL);
    ''')
    db.commit()
    if db.execute('SELECT COUNT(*) FROM produtos').fetchone()[0] == 0:
        db.executemany('INSERT INTO produtos (nome,descricao,preco,estoque,categoria) VALUES (?,?,?,?,?)',[
            ('Notebook Gamer','Notebook potente para jogos',5999.99,10,'informatica'),('Mouse Wireless','Mouse sem fio ergonômico',89.90,50,'informatica'),('Teclado Mecânico','Teclado mecânico RGB',299.90,30,'informatica'),('Monitor 27\'\'','Monitor 27 polegadas 144hz',1899.90,15,'informatica'),('Cadeira Gamer','Cadeira ergonômica',1299.90,8,'moveis')])
    if db.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0] == 0:
        db.executemany('INSERT INTO usuarios (nome,email,senha,tipo) VALUES (?,?,?,?)',[
            ('Admin','admin@loja.com',generate_password_hash('development-only'),'admin'),('João Silva','joao@email.com',generate_password_hash('development-only'),'cliente')])
    db.commit()

class Repository:
    def __init__(self): self.db = get_db()
    def rows(self, sql, params=(), one=False):
        cur=self.db.execute(sql,params); row=cur.fetchone(); return dict(row) if one and row else [dict(r) for r in cur.fetchall()] if not one else None
