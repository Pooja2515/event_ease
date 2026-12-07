from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

connection_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="Pooja1@#123",
    host="localhost",
    port=3306,
    database="eventease_db"
)

engine = create_engine(connection_url, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            print("Database connected successfully!")

    except Exception as e:
        print("Database connection failed:", e)