from sqlalchemy import Column, Integer, JSON, String, Table

from core.db import metadata


models = Table('models', metadata,
    Column('code', String(64), primary_key=True),
    Column('weights', JSON, nullable=False),
)

model_state = Table('model_state', metadata,
    Column('id', Integer, primary_key=True),
    Column('active', String(64), nullable=False),
)
