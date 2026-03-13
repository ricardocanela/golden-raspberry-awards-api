"""SQLAlchemy models."""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    studios = Column(String, nullable=True)
    winner = Column(Boolean, default=False)

    producers = relationship("MovieProducer", back_populates="movie")


class MovieProducer(Base):
    __tablename__ = "movie_producers"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    producer = Column(String, nullable=False)

    movie = relationship("Movie", back_populates="producers")
