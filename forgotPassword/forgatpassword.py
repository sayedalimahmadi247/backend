from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from db.database import get_db
from schemas import ForgotPasswordRequest, ResetPasswordRequest
from models import User
from sqlalchemy.orm import Session
from loginSignup import send_activation_email, generate_6_digit_code
from db.hashing import Hash





router = APIRouter()


@router.post("/forgot-password")
def forgot_password(
    data: ForgotPasswordRequest,
    bg_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    code = generate_6_digit_code()
    user.activation_code = code
    db.commit()

    bg_tasks.add_task(send_activation_email, data.email, code)

    return {"message": "Password reset code sent to your email"}


@router.post("/reset-password")
def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.activation_code != data.code:
        raise HTTPException(status_code=400, detail="Invalid code")

    user.password = Hash.bcrypt(data.new_password)
    user.activation_code = None
    db.commit()

    return {"message": "Password updated successfully"}
