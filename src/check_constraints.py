from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from db import SessionLocal
from models import Product, User


def show_rejection(label, statement, model):
    with SessionLocal() as session:
        row = session.get(model, 1)
        before = row.balance if model is User else row.stock

    session = SessionLocal()
    try:
        session.execute(statement)
        session.flush()
    except IntegrityError as error:
        print(f"{label}: отказ базы: {error.orig}")
    else:
        raise RuntimeError(f"{label}: база не отклонила недопустимое значение")
    finally:
        session.rollback()
        session.close()

    with SessionLocal() as session:
        row = session.get(model, 1)
        after = row.balance if model is User else row.stock
    print(f"{label}: до={before}, после={after}")
    assert after == before


show_rejection(
    "Баланс",
    update(User).where(User.id == 1).values(balance=User.balance - User.balance - 1),
    User,
)
show_rejection(
    "Склад",
    update(Product).where(Product.id == 1).values(stock=Product.stock - Product.stock - 1),
    Product,
)
