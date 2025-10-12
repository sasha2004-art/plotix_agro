from pydantic import BaseModel, EmailStr

# Схема для создания пользователя
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str

# Схема для отображения пользователя (без пароля)
class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        orm_mode = True

# Схема для токена
class Token(BaseModel):
    access_token: str
    token_type: str