import random
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema
from sqlalchemy.orm import Session
from db.database import get_db
from db.hashing import Hash
from schemas import UserCreate, UserLogin, UserResponse, UserActivate, UserUpdate
from models import User
from auth.authentication import create_access_token

router = APIRouter()

# ========================
# Email Configuration
# ========================
conf = ConnectionConfig(
    MAIL_USERNAME="sayedalimahmadi247@gmail.com",   
    MAIL_PASSWORD="ufiozaxxtuczgilc",              
    MAIL_FROM="sayedalimahmadi247@gmail.com",
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True
)

fm = FastMail(conf)

def generate_6_digit_code():
    return str(random.randint(100000, 999999))

async def send_activation_email(email: str, code: str):
    message = MessageSchema(
        subject="Activate your account",
        recipients=[email],
        body=f"Your activation code is: {code}",
        subtype="plain"
    )
    await fm.send_message(message)

# ========================
# Signup
# ========================
@router.post("/signup", response_model=UserResponse)
def signup(user: UserCreate, bg_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    code = generate_6_digit_code()
    
    new_user = User(
        username=user.username,
        email=user.email,
        password=Hash.bcrypt(user.password),
        activation_code=code,
        is_active=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    
    bg_tasks.add_task(send_activation_email, user.email, code)
    
    return new_user


# Activate

@router.post("/activate")
def activate(data: UserActivate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.activation_code != data.code:
        raise HTTPException(status_code=400, detail="Invalid activation code")
    
    user.is_active = True
    user.activation_code = None
    db.commit()
    db.refresh(user)
    
    return {"message": "Account activated successfully"}


# Login

@router.post("/login-api")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not db_user.is_active:
        raise HTTPException(status_code=403, detail="User not activated")
    
    if not Hash.verify(db_user.password, user.password):
        raise HTTPException(status_code=401, detail="Wrong password")
    
    access_token = create_access_token(data={"username": db_user.username})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user.id,
            "username": db_user.username,
            "email": db_user.email
        }
    }


# Update User

@router.patch("/users/{username}", response_model=UserResponse)
def update_user(
    username: str,
    request: UserUpdate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if request.username is not None:
        user.username = request.username
    if request.email is not None:
        user.email = request.email
    db.commit()
    db.refresh(user)

    return user
