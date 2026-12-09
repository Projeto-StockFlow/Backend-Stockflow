from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from uuid import uuid4
from datetime import datetime
from app.models.models import *
from sqlalchemy.orm import Session
from app.db.session import *
from sqlalchemy import func, case

def main ():
    print("Hello from StockFlow!")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)   ##ajustar
    yield

app = FastAPI(title="StockFlow", version="2.0.0", lifespan=lifespan)


# ═══════════════════ HELPERS ═══════════════════

def encontrar_produto(id: str, db: Session) ->ProdutoDB:
    produto = db.query(ProdutoDB).filter(ProdutoDB.id_produto == id).first()

    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    return produto

def encontrar_vendedor(id: str, db: Session) ->VendedorDB:
    vendedor = db.query(VendedorDB).filter(VendedorDB.id_vendedor == id).first()

    if vendedor is None:
        raise HTTPException(status_code=404, detail="Vendedor não encontrado")
    
    return vendedor


# ═══════════════════ Vendedor - cadastro, busca, edição e exclusao ═══════════════════

@app.get("/")
def raiz():
    return {"mensagem": "StockFlow funcionando! 😊💕"}


@app.post("/vendedores", response_model=Vendedor, status_code=201)
def cadastrar_vendedor(dados: VendedorEntrada, db: Session = Depends(get_db)):
    id_vendedor = str(uuid4())

    novo_vendedor = VendedorDB(
        id_vendedor=id_vendedor,
        nome_vendedor=dados.nome_vendedor,
        nome_loja=dados.nome_loja,
        email=dados.email,
        senha=dados.senha,
        telefone=dados.telefone,
    )

    try:
        db.add(novo_vendedor)
        db.commit()
        db.refresh(novo_vendedor)

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro ao cadastrar vendedor")
    
    return Vendedor(
        id_vendedor=id_vendedor,
        nome_vendedor=dados.nome_vendedor,
        email=dados.email,
        nome_loja=dados.nome_loja,
        telefone=dados.telefone,
    )

@app.get("/vendedores/{id}", response_model=Vendedor)
def buscar_vendedor(id: str, db: Session = Depends(get_db)):
    return encontrar_vendedor(id, db)


@app.get("/vendedores", response_model=List[Vendedor])
def listar_vendedores(db: Session = Depends(get_db)):
    vendedores = db.query(VendedorDB).all()

    if not vendedores:
        raise HTTPException(status_code=404, detail="Nenhum vendedor encontrado")

    return vendedores


@app.put("/vendedores/{id_vendedor}", response_model=Vendedor)
def editar_vendedor(id_vendedor: str, dados: VendedorEntrada, db: Session = Depends(get_db)):
    vendedor = encontrar_vendedor(id_vendedor, db)

    vendedor.nome_vendedor = dados.nome_vendedor
    vendedor.email = dados.email
    vendedor.senha = dados.senha
    vendedor.nome_loja = dados.nome_loja
    vendedor.telefone = dados.telefone

    try:
        db.commit()
        db.refresh(vendedor)

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro ao editar vendedor")

    return vendedor


@app.delete("/vendedores/{id}", status_code=204)  ##se apikey, passa dentro dependencies=[Depends(verificar_api_key)]
def remover_vendedor(id: str, db: Session = Depends(get_db)):
    vendedor = encontrar_vendedor(id, db)

    if vendedor.produtos:
        raise HTTPException(
            status_code=400,
            detail="Não é possível excluir um vendedor que possui produtos cadastrados."
        )

    db.delete(vendedor)

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro ao remover vendedor")

    return None



# ═══════════════════ Produto - cadastro, busca, edição e exclusao ═══════════════════


@app.post("/vendedores/{id_vendedor}/produtos", response_model=Produto, status_code=201)
def cadastrar_produto(id_vendedor: str, dados: ProdutoEntrada, db: Session = Depends(get_db)  ):
    id_produto = str(uuid4())

    encontrar_vendedor(id_vendedor, db)

    novo_produto = ProdutoDB(
        id_produto=id_produto,
        nome_produto=dados.nome_produto,
        categoria=dados.categoria,
        quantidade=dados.quantidade,
        estoque_minimo=dados.estoque_minimo,
        descricao=dados.descricao,
        id_vendedor=id_vendedor
    )

    try:
        db.add(novo_produto)
        db.commit()
        db.refresh(novo_produto)

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro ao cadastrar produto")

    return Produto(
        id_produto=id_produto,
        nome_produto=dados.nome_produto,
        categoria=dados.categoria,
        quantidade=dados.quantidade,
        estoque_minimo=dados.estoque_minimo,
        descricao=dados.descricao,
        id_vendedor=id_vendedor,
    )

@app.get("/vendedores/{id_vendedor}/produtos", response_model=List[Produto])
def listar_produtos(id_vendedor: str,db: Session = Depends(get_db)):

    encontrar_vendedor(id_vendedor, db)

    produtos = db.query(ProdutoDB).filter(ProdutoDB.id_vendedor == id_vendedor).all()
    
    if not produtos:
        raise HTTPException(status_code=404, detail="Nenhum produto encontrado para esse vendedor")
    
    return produtos

@app.get("/produtos", response_model=List[Produto])
def listar_todos_produtos(db: Session = Depends(get_db)):
    produtos = db.query(ProdutoDB).all()

    if not produtos:
        raise HTTPException(status_code=404, detail="Nenhum produto encontrado")

    return produtos

@app.get("/vendedores/{id_vendedor}/produtos/{id_produto}", response_model=Produto)
def buscar_produto(id_vendedor: str, id_produto: str, db: Session = Depends(get_db)):
    
    encontrar_vendedor(id_vendedor, db)

    produto = db.query(ProdutoDB).filter(
        ProdutoDB.id_produto == id_produto,
        ProdutoDB.id_vendedor == id_vendedor
    ).first()

    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado para esse vendedor")

    return produto

@app.patch("/vendedores/{id_vendedor}/produtos/{id_produto}", response_model=Produto, status_code=200)
def editar_produto(id_vendedor:str,id_produto: str, dados: ProdutoAtualizacao, db: Session = Depends(get_db)):

    encontrar_vendedor(id_vendedor, db)

    vinculo_banco = db.query(ProdutoDB).filter(
    ProdutoDB.id_produto == id_produto,
    ProdutoDB.id_vendedor == id_vendedor
    ).first()

    if not vinculo_banco:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    if dados.nome_produto is not None:
        vinculo_banco.nome_produto = dados.nome_produto
    if dados.categoria is not None:
        vinculo_banco.categoria = dados.categoria
    if dados.estoque_minimo is not None:
        vinculo_banco.estoque_minimo = dados.estoque_minimo
    if dados.descricao is not None:
        vinculo_banco.descricao = dados.descricao

    try:
        db.commit()
        db.refresh(vinculo_banco)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="Erro ao editar o produto.")

    return Produto(
        id_produto=vinculo_banco.id_produto,
        nome_produto=vinculo_banco.nome_produto,
        categoria=vinculo_banco.categoria,
        quantidade=vinculo_banco.quantidade,
        estoque_minimo=vinculo_banco.estoque_minimo,
        descricao=vinculo_banco.descricao,
        id_vendedor=vinculo_banco.id_vendedor,
    )


@app.delete("/vendedores/{id_vendedor}/produtos/{id_produto}", status_code=204)  ##se apikey, passa dentro dependencies=[Depends(verificar_api_key)]

def remover_produto(id_vendedor:str, id_produto: str, db: Session = Depends(get_db)):
    
    encontrar_vendedor(id_vendedor, db)

    produto = db.query(ProdutoDB).filter(
        ProdutoDB.id_produto == id_produto,
        ProdutoDB.id_vendedor == id_vendedor
    ).first()

    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado para esse vendedor")

    try:
        db.query(MovimentacaoDB).filter(
            MovimentacaoDB.id_produto == id_produto
        ).delete(synchronize_session=False)

        db.delete(produto)
        
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro ao remover produto")

    return None

# ═══════════════════ Movimentação - cadastro, busca, edição e exclusao ═══════════════════

@app.get("/vendedores/{id_vendedor}/movimentacoes", response_model=List[Movimentacao])
def listar_movimentacoes(id_vendedor: str, db: Session = Depends(get_db)):

    movimentacoes = db.query(MovimentacaoDB).filter(
    MovimentacaoDB.id_vendedor == id_vendedor
    ).all()

    if not movimentacoes:
        raise HTTPException(status_code=404, detail="Nenhuma movimentação encontrada")
    
    return movimentacoes

# @app.post("/movimentacoes")
# def registrar_movimentacao(movimentacao: MovimentacaoEntrada, db: Session = Depends(get_db)):
#     nova_movimentacao = MovimentacaoDB(**movimentacao.model_dump())

#     db.add(nova_movimentacao)
#     db.commit()
#     db.refresh(nova_movimentacao)

#     return nova_movimentacao


@app.post("/vendedores/{id_vendedor}/movimentacoes/{id_produto}", response_model=Movimentacao, status_code=201)
def registrar_movimentacao(id_vendedor:str, id_produto: str, 
    dados: MovimentacaoEntrada, db: Session = Depends(get_db)):

    # produto = encontrar_produto(dados.id_produto, db)# 1. Encontrar o produto relacionado
    encontrar_vendedor(id_vendedor, db)

    produto = db.query(ProdutoDB).filter(
        ProdutoDB.id_produto == id_produto,
        ProdutoDB.id_vendedor == id_vendedor
    ).first()

    if not produto:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado para esse vendedor."
        )
    
    if dados.quantidade <= 0:
        raise HTTPException(status_code=400, detail="A quantidade deve ser maior que zero.")

    if dados.tipo == "entrada": # 2. Verificar o tipo de movimentação
        produto.quantidade += dados.quantidade

    elif dados.tipo == "saida":
        if produto.quantidade < dados.quantidade:
            raise HTTPException(
                status_code=400,
                detail="Estoque insuficiente para realizar a saída."
            )
        produto.quantidade -= dados.quantidade

    else:
        raise HTTPException(
            status_code=400,
            detail="Tipo de movimentação inválido."
        )
        
    id_movimentacao = str(uuid4()) # 3. Criar a movimentação

    nova_movimentacao = MovimentacaoDB(
        id_movimentacao=id_movimentacao,
        tipo=dados.tipo,
        quantidade=dados.quantidade,
        observacao=dados.observacao,
        id_produto=id_produto,
        id_vendedor=id_vendedor
    )

    try: # 4. Salvar as alterações
        db.add(nova_movimentacao)
        db.commit()
        db.refresh(nova_movimentacao)

    except Exception as e:
        db.rollback()
        print(repr(e))
        raise

    return nova_movimentacao