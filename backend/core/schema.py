from sqlalchemy import inspect, select, text

from core.db import engine, metadata, transaction
from domain.learning import BASELINE, BASELINE_WEIGHTS
from domain.models_model import model_state, models


def reconcile():
    """Create tables, then add columns an older volume may be missing."""
    metadata.create_all(engine)
    with transaction() as conn:
        columns = {c['name'] for c in inspect(conn).get_columns('referee_flags')}
        if 'model' not in columns:
            conn.execute(text('ALTER TABLE referee_flags ADD COLUMN model VARCHAR(64)'))
            conn.execute(text('UPDATE referee_flags SET model = :code WHERE model IS NULL'), {'code': BASELINE})
        if conn.scalar(select(models.c.code).where(models.c.code == BASELINE)) is None:
            conn.execute(models.insert().values(code=BASELINE, weights=BASELINE_WEIGHTS))
        if conn.scalar(select(model_state.c.active).where(model_state.c.id == 1)) is None:
            conn.execute(model_state.insert().values(id=1, active=BASELINE))
