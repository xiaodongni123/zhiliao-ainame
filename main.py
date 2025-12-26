from fastapi import FastAPI
import uvicorn
from fastapi_mail import FastMail,MessageSchema, MessageType
from fastapi import Depends
from dependencies import get_mail
from aiosmtplib import SMTPResponseException
from routers.auth_router import router as auth_router
from routers.name_router import router as name_router



app = FastAPI(debug=True)  # 开启debug模式，返回详细报错栈

app.include_router(auth_router)
app.include_router(name_router)



@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


@app.get("/mail/test")
async def mail_test(email:str, mail: FastMail = Depends(get_mail),):
    message = MessageSchema(subject="hello", recipients=[email], body=f"hello {email}", subtype="plain")
    try:
        await mail.send_message(message)
    except SMTPResponseException as e:
        if e.code == -1 and  b"\x00\x00\x00\x1a\x00\x00\x00\n" in str(e).encode():
            print("忽略QQ邮箱SMTP关闭阶段的非标准响应邮件已成功发送")
    return {'message': "邮件发送成功！"}



if __name__ == "__main__":
    uvicorn.run(
        "main:app",  # 文件名:app实例
        host="0.0.0.0",
        port=8001,
        reload=True  # 开发环境用
    )