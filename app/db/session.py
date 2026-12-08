from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, text, DateTime, func, CheckConstraint
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from app.core.config import settings

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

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
    nome_vendedor = Column(String(150), nullable=False)
    nome_loja = Column(String, nullable=False)
    email = Column(String, nullable=False)
    senha = Column(String, nullable=False)
    telefone = Column(String, nullable=False)

    produtos = relationship("ProdutoDB", back_populates="vendedor")
    movimentacoes =  relationship("MovimentaçãoDB", back_populates="vendedor")

class ProdutoDB(Base):
    __tablename__ = "produto"

    id_produto = Column(String(36), primary_key=True)   
    id_vendedor = Column(String(36), ForeignKey("vendedor.id_vendedor"), nullable=False)
    nome_produto = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    quantidade = Column(Integer, nullable=False)
    estoque_minimo = Column(Integer, nullable=False)
    descricao = Column(String, nullable=False)

    vendedor = relationship("VendedorDB", back_populates="produtos")
    movimentacoes = relationship("MovimentacaoDB", back_populates="produtos")

class MovimentacaoDB(Base):
    __tablename__ = "movimentacao"

    id_movimentacao = Column(String(36), primary_key=True)
    id_produto = Column(String(36), ForeignKey("produto.id_produto"), nullable=False)
    id_vendedor = Column(String(36), ForeignKey("vendedor.id_vendedor"), nullable=False)
    tipo = Column(String(20), nullable=False)
    quantidade = Column(Integer, nullable=False)
    data_hora = Column(DateTime, server_default=func.now())
    observacao = Column(String, nullable=True)

    vendedor = relationship("VendedorDB", back_populates="movimentacoes")
    produtos = relationship("ProdutoDB", back_populates="movimentacoes")

    __table_args__ = (CheckConstraint("tipo IN ('entrada', 'saída')", name="check_tipo_movimentacao"),)