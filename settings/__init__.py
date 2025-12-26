DB_URI = "mysql+aiomysql://root:XIAOdongni0000@127.0.01:3306/zhiliao_ainame?charset=utf8mb4"



# 邮箱相关配置
MAIL_USERNAME="472756601@qq.com"
MAIL_PASSWORD="zhdsutrlmauibhid"
MAIL_FROM="472756601@qq.com"
MAIL_PORT=587
MAIL_SERVER="smtp.qq.com"
MAIL_FROM_NAME="知了课堂"
MAIL_STARTTLS=True
MAIL_SSL_TLS=False



from datetime import timedelta

JWT_SECRET_KEY = "sfsadadafsj32w"
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=15)
JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)



DS_API_KEY = "sk-xxx"