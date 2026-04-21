from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def encriptar_contrasenia(password: str) -> str:
    return pwd_context.hash(password)

def verificar_contrasenia(password: str, hash: str) -> bool:
    return pwd_context.verify(password, hash)
