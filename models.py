# models.py
import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# 1 Base class for our models
Base = declarative_base()

# 2 Define our table as a Python class
class ScrapeJob(Base):
    __tablename__ = "scrape_jobs"  # Table name in the database

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending | in_progress | complete | failed
    result = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    completed_at = Column(DateTime, nullable=True)

# 3 Set the database file path
db_file = os.path.join(os.getcwd(), "scrape_jobs.db")

# 4 Create the engine that connects SQLAlchemy to SQLite
engine = create_engine(f"sqlite:///{db_file}")

# 5 Create all tables (if they don’t exist yet)
Base.metadata.create_all(engine)

# 6 Session factory — used to talk to the DB
Session = sessionmaker(bind=engine)




