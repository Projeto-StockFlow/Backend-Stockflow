from pydantic import BaseModel
from typing import List, Optional, Literal
from datetime import datetime

class VendedorEntrada(BaseModel):
    nome_vendedor: str
    nome_loja: str
    email: str
    senha: str
    telefone: str

class Vendedor(BaseModel):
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

class Produto(ProdutoEntrada):
    id_produto: str
    id_vendedor: str



class MovimentacaoEntrada(BaseModel):
    tipo: Literal["entrada", "saida"]
    quantidade: int
    data_hora: datetime | None = None
    observacao: str | None = None
    


class Movimentacao(MovimentacaoEntrada):
    id_movimentacao: str
    id_produto: str
    id_vendedor: str


class ProdutoAtualizacao(BaseModel):
    nome_produto: str | None = None
    categoria: str | None = None
    estoque_minimo: int | None = None
    descricao: str | None = None

class LoginSchema(BaseModel):
    email: str
    password: str

    class Config:
        from_attributes = True