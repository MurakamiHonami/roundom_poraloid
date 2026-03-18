from sqlalchemy import Column, Integer, String, Float
from database import Base

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    display_name = Column(String, nullable=True)
    effect = Column(String, nullable=False)
    rarity = Column(String, nullable=False)
    tags = Column(String, nullable=True)
    score = Column(Float, default=0.0)
