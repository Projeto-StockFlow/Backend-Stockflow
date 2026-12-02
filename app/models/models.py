# Arquivo de modelar as tabelas do banco de dados
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class VendedorEntrada(BaseModel): # Dados recebidos no cadastro (POST)
    nome: str
    nome_loja: str
    email: str
    senha: str
    telefone: str

class Vendedor(BaseModel): # Dados devolvidos pela API (GET, POST, PUT etc.)
    id_vendedor: str
    nome: str
    nome_loja: str
    email: str
    telefone: str

class ProdutoEntrada(BaseModel):
    nome: str
    categoria: str
    quantidade: int
    descricao: str
    estoque_minimo: int
    id_vendedor: int

class Produto(ProdutoEntrada):
    id_produto: int



class MovimentacaoEntrada(BaseModel):
    tipo: str
    quantidade: int
    data_hora: datetime
    observacao: str
    id_produto: int


class Movimentacao(MovimentacaoEntrada):
    id_movimentacao: int


class ProdutoAtualizacao(BaseModel):  ##para conseguir editar sem exigir todos os dados
    nome: str | None = None
    categoria: str | None = None
    estoque_minimo: int | None = None
    descricao: str | None = None 