from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
from dotenv import load_dotenv
load_dotenv()

# SQLALCHEMY_DATABASE_URL = 'sqlite:///./todos.db'
DATABASE_URL=os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

# ! This is the session local variable that will be used to create a new session for each request
SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ! This is the base class that will be used to create the models
base=declarative_base()

