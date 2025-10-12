from sqlalchemy.orm import Session
import models

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, email: str, full_name: str, hashed_password: str):
    db_user = models.User(email=email, full_name=full_name, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_field_by_id(db: Session, field_id: int):
    return db.query(models.Field).filter(models.Field.id == field_id).first()

def create_field(db: Session, owner_id: int, name: str, geometry: str, area_hectares: float):
    db_field = models.Field(owner_id=owner_id, name=name, geometry=geometry, area_hectares=area_hectares)
    db.add(db_field)
    db.commit()
    db.refresh(db_field)
    return db_field