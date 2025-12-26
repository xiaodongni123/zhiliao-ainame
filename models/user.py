from . import Base
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import Integer, String, DateTime
from pwdlib import PasswordHash
from datetime import datetime
from passlib.context import CryptContext


# password_hash = PasswordHash(["bcrypt"])
# password_hash = CryptContext(schemes=["bcrypt"], deprecated="auto", )

class User(Base):
    __tablename__ = "user"
    id:Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email:Mapped[str] = mapped_column(String(100), unique=True)
    username:Mapped[str] = mapped_column(String(100))
    _password:Mapped[str] = mapped_column(String(200))


    def __init__(self, *args, **kwargs):
        password = kwargs.pop("password", None)
        super().__init__(*args, **kwargs)
        if password:
            # 直接赋值明文密码，无任何处理
            self.password = str(password)

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, raw_password):
        # 直接存明文，删掉所有哈希/截断逻辑
        self._password = str(raw_password)

    def check_password(self, raw_password):
        # 校验时直接对比明文
        return str(raw_password) == self._password


class EmailCode(Base):
    __tablename__ = "email_code"
    id:Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email:Mapped[str] = mapped_column(String(100))
    code:Mapped[str] = mapped_column(String(100))
    created_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

