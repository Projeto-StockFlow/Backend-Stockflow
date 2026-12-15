from fastapi import HTTPException, Depends
from app.db.session import get_db, VendedorDB
from app.core.config import settings
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login_form")

def verificar_token(token:str = Depends(oauth2_schema), session:Session = Depends(get_db)):
    try:
        info_dict = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        vendedor_id = info_dict.get("sub")

        if not vendedor_id:
            raise HTTPException(
                status_code=401,
                detail="Token sem identificador de vendedor."
            )
    except JWTError:
        raise HTTPException(status_code=401, detail="Access denied, please check the token's validity.")

    vendedor = session.query(VendedorDB).filter(VendedorDB.id_vendedor==vendedor_id).first()

    if not vendedor:
        raise HTTPException(status_code=401, detail="Invalid access")

    return vendedor