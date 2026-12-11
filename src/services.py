from sqlalchemy import update
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        user = session.get(User, user_id)
        if user is None:
            raise LookupError("Пользователь не найден")
        product = session.get(Product, product_id)
        if product is None:
            raise LookupError("Товар не найден")

        reserved = session.execute(
            update(Product)
            .where(Product.id == product_id, Product.stock > 0)
            .values(stock=Product.stock - 1)
            .returning(Product.id)
        ).scalar_one_or_none()
        if reserved is None:
            raise OutOfStockError("Товара нет в наличии")

        paid = session.execute(
            update(User)
            .where(User.id == user_id, User.balance >= product.price)
            .values(balance=User.balance - product.price)
            .returning(User.id)
        ).scalar_one_or_none()
        if paid is None:
            raise InsufficientFundsError("Недостаточно средств")

        session.add(Order(user_id=user_id, product_id=product_id, amount=product.price))
