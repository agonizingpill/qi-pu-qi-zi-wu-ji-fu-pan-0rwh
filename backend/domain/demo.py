from domain.matches_model import matches
from domain.models_model import model_state, models
from domain.plies_model import plies
from domain.referee_flags_model import referee_flags
from domain.errata_model import errata

FIXTURES = [
    (matches, [{'code': 'G-41', 'white': '澄泉', 'black': '青石', 'round_no': 4, 'open': True}]),
    (models, [{'code': 'MODEL-1', 'weights': {'正常': 1.0, '核对提子': 1.0, '疑似重复落点': 1.0}}]),
    (model_state, [{'id': 1, 'active': 'MODEL-1'}]),
    (plies, [{'code': 'MV-31',
  'game': 'G-41',
  'number': 31,
  'gap': 8,
  'capture_claim': 2,
  'replayed': 0,
  'repeat_move': True,
  'witness': False,
  'adjudicated': False}]),
    (referee_flags, [{'code': 'FLAG-00',
  'ply': 'MV-31',
  'reason': '原件人工复盘',
  'holdout': 0,
  'token': 'initial',
  'model': 'MODEL-1'}]),
    (errata, [{'code': 'ER-14', 'flag': 'FLAG-00', 'official': 2, 'corrigendum': '历史只读样条'}]),
]
