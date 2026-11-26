from sqlalchemy import select

from core.queueing import result, submit
from core.records import get, insert, need, update
from domain.learning import BASELINE, BASELINE_WEIGHTS, compare
from domain.models_model import model_state, models


def _read(conn, code):
    row = conn.execute(select(models).where(models.c.code == code)).mappings().first()
    return {'code': code, 'weights': dict(row['weights'])} if row else \
           {'code': BASELINE, 'weights': BASELINE_WEIGHTS}


def current(conn, lock=False):
    query = select(model_state.c.active).where(model_state.c.id == 1)
    if lock:
        query = query.with_for_update()
    code = conn.execute(query).scalar()
    return _read(conn, code) if code else _read(conn, BASELINE)


def listing(conn):
    active = current(conn)['code']
    return [{'code': row['code'], 'weights': dict(row['weights']), 'active': row['code'] == active}
            for row in conn.execute(select(models).order_by(models.c.code)).mappings()]


def _weights(capture_weight, repeat_weight):
    return {'正常': 1.0, '核对提子': capture_weight, '疑似重复落点': repeat_weight}


def propose(conn, user, data):
    need(data.capture_weight > 0 and data.repeat_weight > 0, '候选权重须为正数')
    baseline = current(conn)
    need(data.code != baseline['code'], '该模型编号正在使用')
    weights = _weights(data.capture_weight, data.repeat_weight)
    present = conn.scalar(select(models.c.code).where(models.c.code == data.code))
    if present is None:
        insert(conn, models, code=data.code, weights=weights)
    else:
        update(conn, models, data.code, weights=weights)
    return submit(user, {'kind': 'compare', 'candidate': {'code': data.code, 'weights': weights},
                         'baseline': {'code': baseline['code'], 'weights': baseline['weights']}})


def activate(conn, user, data):
    outcome = result(user, data.token)
    metrics = outcome.get('result') or {}
    candidate = metrics.get('candidate')
    need(candidate is not None, '该计算号不是候选比较结果')
    active = current(conn, lock=True)
    need(candidate['code'] != active['code'], '该候选已是现用模型')
    stored = get(conn, models, candidate['code'])
    need(stored['weights'] == candidate['weights'], '候选权重已变更，请重新比较')
    fresh = compare({'candidate': candidate,
                     'baseline': {'code': active['code'], 'weights': active['weights']}})
    need(fresh['passed'], '候选使留出样本同类判对数变少：' + '、'.join(fresh['regressed']))
    conn.execute(model_state.update().where(model_state.c.id == 1).values(active=candidate['code']))
    return {'code': candidate['code'], 'weights': candidate['weights'],
            'baseline': active['code'], 'accuracy': fresh['candidate']['accuracy'],
            'per_class': fresh['candidate']['per_class']}
