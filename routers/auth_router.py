from fastapi import APIRouter, Query, Depends, HTTPException
from typing import Annotated
from fastapi_mail import FastMail, MessageSchema, MessageType

from models.user import User
from schemas import ResponseOut
from dependencies import get_mail, get_session
from pydantic import EmailStr
from models import AsyncSession
import string
import random
from aiosmtplib import SMTPResponseException
from repository.user_repo import EmailCodeRepository, UserRepository
from schemas.user import RegisterIn, UserCreateSchema, LoginIn, LoginOut
from core.auth import AuthHandler

router = APIRouter(prefix="/auth", tags=["user"])
auth_handler = AuthHandler()

@router.get("/code", response_model=ResponseOut)
async def get_mail_code(
        email:Annotated[EmailStr, Query(...)],
        mail:FastMail = Depends(get_mail),
        session: AsyncSession = Depends(get_session)
):
    # 生成验证码
    source = string.digits * 4
    code = "".join(random.sample(source, 4))
    # 创建消息对象
    message = MessageSchema(
        subject="【知了课堂】注册验证码",
        recipients=[email],
        body=f"【知了课堂】您的注册验证码为：{code}，5分钟有效。",
        subtype=MessageType.plain
    )
    try:
        await mail.send_message(message)
        # # 新增：正常发送成功后，也需要存储验证码（之前漏了！）
        email_code_repo = EmailCodeRepository(session=session)
        await email_code_repo.create(str(email), code)
    except SMTPResponseException as e:
        print(f"SMTP 错误详情：code={e.code}, message={e.message}, str(e)={str(e)}")
        # 修正判断条件：直接匹配 e.code 和 e.message 中的特征字符
        if e.code == -1 and "\x00\x00\x00\x1a\x00\x00\x00\n" in e.message:
            print("忽略QQ邮箱SMTP关闭阶段的非标准响应，邮件已成功发送")
            # 将邮箱和验证码存储到数据库中
            email_code_repo = EmailCodeRepository(session=session)
            await email_code_repo.create(str(email), code)
        else:
            raise HTTPException(status_code=500, detail=f"邮件发送失败：{e.code} {e.message}")
    return ResponseOut()



@router.post('/register', response_model=ResponseOut)
async def register(
        data: RegisterIn,
        session: AsyncSession = Depends(get_session)
):
    user_repo = UserRepository(session)
    email_exist = await user_repo.email_is_exist(str(data.email))
    if email_exist:
        raise HTTPException(status_code=400, detail="邮箱已经存在！")

    email_code_repo = EmailCodeRepository(session)
    email_code_match = await email_code_repo.check_email_code(email=str(data.email), code=data.code)
    if not email_code_match:
        raise HTTPException(status_code=400, detail="邮箱验证码错误！")
    try:
        await user_repo.create(UserCreateSchema(email=data.email, username=data.username, password=data.password))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return ResponseOut()

@router.post('/login', response_model=LoginOut)
async def login(
    data: LoginIn,
    session: AsyncSession = Depends(get_session),
):
    # 1. 创建user_repo对象
    user_repo = UserRepository(session=session)
    # 2. 根据邮箱查找用户
    user: User|None = await user_repo.get_by_email(str(data.email))
    if not user:
        raise HTTPException(400, detail="该用户不存在！")
    if not user.check_password(data.password):
        raise HTTPException(400, detail="邮箱或密码错误！")
    # 3. 生成JWToken
    tokens = auth_handler.encode_login_token(user.id)
    return {
        "user": user,
        "token": tokens['access_token']
    }
