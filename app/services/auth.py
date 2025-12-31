from passlib.context import CryptContext
from sqlmodel import Session, select
from app.database import User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def verify_pin(self, plain_pin: str, hashed_pin: str) -> bool:
        return pwd_context.verify(plain_pin, hashed_pin)

    def get_password_hash(self, pin: str) -> str:
        return pwd_context.hash(pin)

    def get_user_by_username(self, username: str) -> User | None:
        statement = select(User).where(User.username == username)
        return self.session.exec(statement).first()

    def create_user(self, username: str, pin: str) -> User:
        hashed_pin = self.get_password_hash(pin)
        db_user = User(username=username, pin_hash=hashed_pin)
        self.session.add(db_user)
        self.session.commit()
        self.session.refresh(db_user)
        return db_user
    
    def authenticate_user(self, username: str, pin: str) -> User | None:
        user = self.get_user_by_username(username)
        if not user:
            return None
        if not self.verify_pin(pin, user.pin_hash):
            return None
        return user
