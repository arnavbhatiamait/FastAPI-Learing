from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base


SQLALCHEMY_DATABASE_URL = 'sqlite:///./todos.db'
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread': False})

# ! This is the session local variable that will be used to create a new session for each request
SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ! This is the base class that will be used to create the models
base=declarative_base()

