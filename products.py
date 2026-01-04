from auth.oauth2 import get_current_user
from fastapi import APIRouter,Depends, HTTPException, status
import models, schemas
from sqlalchemy.orm import Session
from db.database import get_db
from models import Product
from schemas import ProductResponse



router = APIRouter()



# create products
@router.post("/products/", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(get_current_user)
):

    db_product = models.Product(
        name=product.name,
        price=product.price,
        description=product.description,
        owner_id=current_user.id  
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

# get products
@router.get("/products/", response_model=list[schemas.ProductResponse])
def get_products(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    products = db.query(models.Product).filter(
        models.Product.owner_id == current_user.id
    ).all()
    return products
# get all products
@router.get('/productsAll/', response_model=list[schemas.ProductResponse])
def getAllProduct(db: Session = Depends(get_db)):
    products = db.query(models.Product).all()
    return products

# @router.get("{id}", response_model=ProductResponse)
# def getproduct(id: int, db: Session = Depends(get_db)):
#     getproducts = db.query(Product).filter(Product.id == id).first()
#     return getproducts