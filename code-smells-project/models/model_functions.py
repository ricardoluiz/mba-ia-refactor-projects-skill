from models.repositories import get_db
from werkzeug.security import generate_password_hash, check_password_hash

def products():
    db=get_db(); return [dict(r) for r in db.execute('SELECT * FROM produtos').fetchall()]
def product(pid):
    r=get_db().execute('SELECT * FROM produtos WHERE id=?',(pid,)).fetchone(); return dict(r) if r else None
def create_product(data):
    db=get_db(); cur=db.execute('INSERT INTO produtos (nome,descricao,preco,estoque,categoria) VALUES (?,?,?,?,?)',(data['nome'],data.get('descricao',''),data['preco'],data['estoque'],data.get('categoria','geral'))); db.commit(); return cur.lastrowid
def update_product(pid,data):
    db=get_db(); db.execute('UPDATE produtos SET nome=?,descricao=?,preco=?,estoque=?,categoria=? WHERE id=?',(data['nome'],data.get('descricao',''),data['preco'],data['estoque'],data.get('categoria','geral'),pid)); db.commit()
def delete_product(pid):
    db=get_db(); db.execute('DELETE FROM produtos WHERE id=?',(pid,)); db.commit()
def search_products(termo,categoria,preco_min,preco_max):
    db=get_db(); sql='SELECT * FROM produtos WHERE 1=1'; params=[]
    if termo: sql+=' AND (nome LIKE ? OR descricao LIKE ?)'; params += [f'%{termo}%']*2
    if categoria: sql+=' AND categoria=?'; params.append(categoria)
    if preco_min is not None: sql+=' AND preco>=?'; params.append(preco_min)
    if preco_max is not None: sql+=' AND preco<=?'; params.append(preco_max)
    return [dict(r) for r in db.execute(sql,params).fetchall()]
def users():
    db=get_db(); return [dict(r) for r in db.execute('SELECT id,nome,email,tipo,criado_em FROM usuarios').fetchall()]
def user(uid):
    r=get_db().execute('SELECT id,nome,email,tipo,criado_em FROM usuarios WHERE id=?',(uid,)).fetchone(); return dict(r) if r else None
def create_user(data):
    password_hash = generate_password_hash(data['senha'])
    db=get_db(); cur=db.execute('INSERT INTO usuarios (nome,email,senha,tipo) VALUES (?,?,?,?)',(data['nome'],data['email'],password_hash,data.get('tipo','cliente'))); db.commit(); return cur.lastrowid
def login(email,senha):
    r=get_db().execute('SELECT id,nome,email,senha,tipo FROM usuarios WHERE email=?',(email,)).fetchone()
    if not r or not check_password_hash(r['senha'], senha):
        return None
    return {'id':r['id'],'nome':r['nome'],'email':r['email'],'tipo':r['tipo']}
def create_order(usuario_id,itens):
    db=get_db(); total=0
    try:
        for item in itens:
            p=db.execute('SELECT * FROM produtos WHERE id=?',(item['produto_id'],)).fetchone()
            if p is None: return {'erro':f"Produto {item['produto_id']} não encontrado"}
            if p['estoque']<item['quantidade']: return {'erro':'Estoque insuficiente'}
            total += p['preco']*item['quantidade']
        cur=db.execute('INSERT INTO pedidos (usuario_id,status,total) VALUES (?,\'pendente\',?)',(usuario_id,total)); pedido_id=cur.lastrowid
        for item in itens:
            p=db.execute('SELECT preco FROM produtos WHERE id=?',(item['produto_id'],)).fetchone()
            db.execute('INSERT INTO itens_pedido (pedido_id,produto_id,quantidade,preco_unitario) VALUES (?,?,?,?)',(pedido_id,item['produto_id'],item['quantidade'],p['preco']))
            db.execute('UPDATE produtos SET estoque=estoque-? WHERE id=?',(item['quantidade'],item['produto_id']))
        db.commit(); return {'pedido_id':pedido_id,'total':total}
    except Exception:
        db.rollback(); raise
def orders(user_id=None):
    db=get_db(); sql='SELECT * FROM pedidos'; params=()
    if user_id is not None: sql+=' WHERE usuario_id=?'; params=(user_id,)
    result=[]
    for row in db.execute(sql,params).fetchall():
        pedido=dict(row); pedido['itens']=[]
        for item in db.execute('SELECT * FROM itens_pedido WHERE pedido_id=?',(pedido['id'],)).fetchall():
            item=dict(item); prod=db.execute('SELECT nome FROM produtos WHERE id=?',(item['produto_id'],)).fetchone(); item['produto_nome']=prod['nome'] if prod else 'Desconhecido'; pedido['itens'].append(item)
        result.append(pedido)
    return result
def update_status(pid,status):
    db=get_db(); db.execute('UPDATE pedidos SET status=? WHERE id=?',(status,pid)); db.commit()
def sales_report():
    db=get_db(); total=db.execute('SELECT COUNT(*) FROM pedidos').fetchone()[0]; faturamento=db.execute('SELECT SUM(total) FROM pedidos').fetchone()[0] or 0
    status=lambda s: db.execute('SELECT COUNT(*) FROM pedidos WHERE status=?',(s,)).fetchone()[0]
    desconto=faturamento*.1 if faturamento>10000 else faturamento*.05 if faturamento>5000 else faturamento*.02 if faturamento>1000 else 0
    return {'total_pedidos':total,'faturamento_bruto':round(faturamento,2),'desconto_aplicavel':round(desconto,2),'faturamento_liquido':round(faturamento-desconto,2),'pedidos_pendentes':status('pendente'),'pedidos_aprovados':status('aprovado'),'pedidos_cancelados':status('cancelado'),'ticket_medio':round(faturamento/total,2) if total else 0}
def health():
    db=get_db(); db.execute('SELECT 1').fetchone(); return {'status':'ok','database':'connected','counts':{'produtos':db.execute('SELECT COUNT(*) FROM produtos').fetchone()[0],'usuarios':db.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0],'pedidos':db.execute('SELECT COUNT(*) FROM pedidos').fetchone()[0]}}
