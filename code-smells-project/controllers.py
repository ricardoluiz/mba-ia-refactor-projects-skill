from flask import request, jsonify
from models import model_functions as models

def _json():
    data=request.get_json(silent=True)
    if not data: return None
    return data

def listar_produtos(): return jsonify({'dados':models.products(),'sucesso':True}),200
def buscar_produto(id):
    p=models.product(id); return (jsonify({'dados':p,'sucesso':True}),200) if p else (jsonify({'erro':'Produto não encontrado','sucesso':False}),404)
def criar_produto():
    d=_json()
    if not d or not d.get('nome') or d.get('preco') is None or d.get('estoque') is None: return jsonify({'erro':'Dados inválidos'}),400
    if d['preco']<0 or d['estoque']<0: return jsonify({'erro':'Preço ou estoque não pode ser negativo'}),400
    if len(d['nome'])<2 or len(d['nome'])>200: return jsonify({'erro':'Nome deve ter entre 2 e 200 caracteres'}),400
    if d.get('categoria','geral') not in ['informatica','moveis','vestuario','geral','eletronicos','livros']: return jsonify({'erro':'Categoria inválida'}),400
    pid=models.create_product(d); return jsonify({'dados':{'id':pid},'sucesso':True,'mensagem':'Produto criado'}),201
def atualizar_produto(id):
    d=_json()
    if not d or not models.product(id): return jsonify({'erro':'Produto não encontrado'}),404
    models.update_product(id,d); return jsonify({'sucesso':True,'mensagem':'Produto atualizado'}),200
def deletar_produto(id):
    if not models.product(id): return jsonify({'erro':'Produto não encontrado'}),404
    models.delete_product(id); return jsonify({'sucesso':True,'mensagem':'Produto deletado'}),200
def buscar_produtos():
    try:
        mn=float(request.args['preco_min']) if request.args.get('preco_min') else None; mx=float(request.args['preco_max']) if request.args.get('preco_max') else None
    except ValueError: return jsonify({'erro':'Preço inválido'}),400
    r=models.search_products(request.args.get('q',''),request.args.get('categoria'),mn,mx); return jsonify({'dados':r,'total':len(r),'sucesso':True}),200
def listar_usuarios(): return jsonify({'dados':models.users(),'sucesso':True}),200
def buscar_usuario(id):
    u=models.user(id); return (jsonify({'dados':u,'sucesso':True}),200) if u else (jsonify({'erro':'Usuário não encontrado'}),404)
def criar_usuario():
    d=_json()
    if not d or not d.get('nome') or not d.get('email') or not d.get('senha'): return jsonify({'erro':'Nome, email e senha são obrigatórios'}),400
    pid=models.create_user(d); return jsonify({'dados':{'id':pid},'sucesso':True}),201
def login():
    d=_json() or {}; u=models.login(d.get('email',''),d.get('senha',''))
    if not u: return jsonify({'erro':'Email ou senha inválidos','sucesso':False}),401
    return jsonify({'dados':u,'sucesso':True,'mensagem':'Login OK'}),200
def criar_pedido():
    d=_json()
    if not d or not d.get('usuario_id') or not d.get('itens'): return jsonify({'erro':'Usuario ID e itens são obrigatórios'}),400
    r=models.create_order(d['usuario_id'],d['itens'])
    if 'erro' in r: return jsonify({'erro':r['erro'],'sucesso':False}),400
    return jsonify({'dados':r,'sucesso':True,'mensagem':'Pedido criado com sucesso'}),201
def listar_pedidos_usuario(usuario_id): return jsonify({'dados':models.orders(usuario_id),'sucesso':True}),200
def listar_todos_pedidos(): return jsonify({'dados':models.orders(),'sucesso':True}),200
def atualizar_status_pedido(pedido_id):
    d=_json() or {}; status=d.get('status','')
    if status not in ['pendente','aprovado','enviado','entregue','cancelado']: return jsonify({'erro':'Status inválido'}),400
    models.update_status(pedido_id,status); return jsonify({'sucesso':True,'mensagem':'Status atualizado'}),200
def relatorio_vendas(): return jsonify({'dados':models.sales_report(),'sucesso':True}),200
def health_check(): return jsonify(models.health()),200
