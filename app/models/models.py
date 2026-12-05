# Arquivo de modelar as tabelas do banco de dados
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.db.session import TipoMovimentacao

class VendedorEntrada(BaseModel): # Dados recebidos no cadastro (POST)
    nome_vendedor: str
    nome_loja: str
    email: str
    senha: str
    telefone: str

class Vendedor(BaseModel): # Dados devolvidos pela API (GET, POST, PUT etc.)
    id_vendedor: str
    nome_vendedor: str
    nome_loja: str
    email: str
    telefone: str

class ProdutoEntrada(BaseModel):
    nome_produto: str
    categoria: str
    quantidade: int
    descricao: str
    estoque_minimo: int
    id_vendedor: str

class Produto(ProdutoEntrada):
    id_produto: str



class MovimentacaoEntrada(BaseModel):
    tipo: TipoMovimentacao
    quantidade: int
    data_hora: datetime
    observacao: str
    id_produto: str


class Movimentacao(MovimentacaoEntrada):
    id_movimentacao: str


class ProdutoAtualizacao(BaseModel):  ##para conseguir editar sem exigir todos os dados
    nome_produto: str | None = None
    categoria: str | None = None
    estoque_minimo: int | None = None
    descricao: str | None = None 