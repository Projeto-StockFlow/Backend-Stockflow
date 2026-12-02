# Arquivo para criar o código de conexão com o banco de dados
import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, CheckConstraint, text, DateTime, func
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

SQLALCHEMY_DATABASE_URL = "sqlite:///.stockflow.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    db.execute(text("PRAGMA Foreign_keys = ON"))

    try:
        yield db
    finally:
        db.close()


class VendedorDB(Base):
    __tablename__ = "vendedor"

    id_vendedor = Column(String(36), primary_key=True)
    nome_loja = Column(String, nullable=False)
    email = Column(String, nullable=False)
    senha = Column(String, nullable=False)
    telefone = Column(String, nullable=False)
    produtos = relationship("ProdutoDB", back_populates="vendedor")

class ProdutoDB(Base):
    __tablename__ = "produto"

    id_produto = Column(String(36), primary_key=True)
    id_vendedor = Column(String(36), ForeignKey("vendedor.id_vendedor"), nullable=False)
    nome = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    quantidade = Column(Integer, nullable=False)
    estoque_minimo = Column(Integer, nullable=False)
    descricao = Column(String, nullable=False)

    vendedor = relationship("VendedorDB", back_populates="produtos")
    movimentacoes = relationship("MovimentacaoDB", back_populates="produto")

class MovimentacaoDB(Base):
    __tablename__ = "movimentacao"

    id_movimentacao = Column(String(36), primary_key=True)
    id_produto = Column(String(36), ForeignKey("produto.id_produto"))
    quantidade = Column(Integer, nullable=False)
    data_hora = Column(DateTime, nullable=False, server_default=func.now())
    observacao = Column(String, nullable=True)
    
    produto = relationship("ProdutoDB", back_populates="movimentacoes")
    