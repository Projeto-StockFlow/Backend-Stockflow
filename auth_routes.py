from fastapi import APIRouter, Depends, HTTPException
from app.db.session import VendedorDB, get_db
from app.core.config import settings
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordRequestForm
from app.models.models import VendedorEntrada, LoginSchema
from dependencies import verificar_token
from app.core.security import bcrypt_context
from uuid import uuid4

auth_router = APIRouter(prefix="/auth", tags=["auth"])

def create_token(vendedor_id, duration_token=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)):
    expiration_date = datetime.now(timezone.utc) + duration_token
    dict_info = {"sub":str(vendedor_id), "exp":expiration_date}
    encoded_jwt = jwt.encode(dict_info, settings.SECRET_KEY, settings.ALGORITHM)

    return encoded_jwt

def authenticate_user(email, password, session):
    vendedor = session.query(VendedorDB).filter(VendedorDB.email==email).first()
    if not vendedor or not bcrypt_context.verify(password, vendedor.senha):
        raise HTTPException(status_code=401, detail="Email ou senha incorretos")
    
    return vendedor

@auth_router.get("/")
async def home():
    return {"mensagem":"rota de autenticação"}

@auth_router.post("/create_account")
async def create_account(vendedor_schema:VendedorEntrada, session: Session=Depends(get_db)):
    vendedor = session.query(VendedorDB).filter(VendedorDB.email==vendedor_schema.email).first()

    if vendedor:
        raise HTTPException(status_code=409, detail="Email de usuário já cadastrado")
    
    else:
        encrypted_password = bcrypt_context.hash(vendedor_schema.senha)
        new_vendedor = VendedorDB(
            id_vendedor =str(uuid4()),
            nome_vendedor = vendedor_schema.nome_vendedor,
            nome_loja = vendedor_schema.nome_loja,
            email = vendedor_schema.email,
            telefone = vendedor_schema.telefone,
            senha = encrypted_password
        )
        session.add(new_vendedor)
        session.commit()

        return {"mensagem":f"usuário cadastrado com sucesso {vendedor_schema.email}"}

@auth_router.post("/login")
async def login(login_schema:LoginSchema, session:Session=Depends(get_db)):
    vendedor = authenticate_user(login_schema.email, login_schema.password, session)
    
    access_token = create_token(vendedor.id_vendedor)

    return {
        "access_token": access_token,
        "token_type": "Bearer"
    }


@auth_router.post("/login_form")
async def login_form(forms_data: OAuth2PasswordRequestForm = Depends(), session:Session = Depends(get_db)):
    vendedor = authenticate_user(forms_data.username, forms_data.password, session)

    access_token = create_token(vendedor.id_vendedor)

    return {
        "access_token": access_token,
        "token_type": "Bearer"
    }

@auth_router.get("/refresh")
async def use_refresh_token(vendedor: VendedorDB = Depends(verificar_token)):
    access_token = create_token(vendedor.id_vendedor)
    return {
        "access_token": access_token,
        "token_type": "refresh"
    }