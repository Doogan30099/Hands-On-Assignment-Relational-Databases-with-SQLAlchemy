from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Mapped, mapped_column
from sqlalchemy import Table, DateTime, func, select
from typing import List



engine = create_engine('mysql+mysqlconnector://root:<YOUR_MYSQL_PASSWORD>@localhost/shop.db')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session(engine)
db = session

ordered_products = Table(
    'ordered_products',
    Base.metadata,
    Column('order_id', ForeignKey('orders.id'), primary_key=True),
    Column('product_id', ForeignKey('products.id'), primary_key=True)   
)




class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    orders: Mapped[List['Order']] = relationship(back_populates='user', cascade='all, delete-orphan')


new_user1 = User(
    name='PJ Nunes',
    address='123 Main St, Anytown, USA',
    email= 'pjnunes@email.com'
)

new_user2 = User(
    name='Ana Silva',
    address='456 Oak St, Othertown, USA',
    email= 'anasilva@email.com'
)

# session.add_all([new_user1, new_user2])
# session.commit()






class Order(Base):
    __tablename__ = 'orders'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_date: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)


    user: Mapped['User'] = relationship(back_populates='orders')

    products: Mapped[List["Product"]] = relationship(
        secondary=ordered_products, back_populates='orders')
 
new_order1 = Order(
    user=new_user1, 
    products=[]
)
new_order2 = Order(
    user=new_user2, 
    products=[]
)
new_order3 = Order(
    user=new_user1, 
    products=[]
)
new_order4 = Order(
    user=new_user2, 
    products=[]
)
# session.add_all([new_order1, new_order2, new_order3, new_order4])
# session.commit()

class Product(Base): 
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(150), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)

    orders: Mapped[List["Order"]] = relationship(
        secondary=ordered_products, back_populates='products'
    )

product1 = Product(
    product_name='Laptop',
    price=999.99
)

product2 = Product(
    product_name='Smartphone',
    price=499.99
)
product3 = Product(
    product_name='Headphones',
    price=199.99
)
# session.add_all([product1, product2, product3])
# session.commit()

new_order1.products.append(product1)
new_order1.products.append(product3)
new_order2.products.append(product2)
new_order3.products.append(product1)
new_order3.products.append(product2)
new_order3.products.append(product3)
new_order4.products.append(product3)

# session.commit()

query = select(User)
users = session.execute(query).scalars().all()
for user in users:
    print(user.name, user.email)


query = select(Product)
products = session.execute(query).scalars().all()
for product in products:
    print(product.product_name, product.price)

query = select(Order)
orders = session.execute(query).scalars().all()
for item in orders:
    print(f"Order ID: {item.id}, User: {item.user.name}, Products: {[product.product_name for product in item.products]}")



query = select(Product).where(Product.id == 1)
product = session.execute(query).scalars().first()


product.price = 899.99

# session.commit()


query = select(User).where(User.id == 1)
user = session.execute(query).scalars().first()

session.delete(user)

Base.metadata.create_all(engine)