from fastapi import APIRouter, Depends

from core.auth import actor, allow
from core.audit import record
from core.db import transaction
from domain import models_service as service
from domain.models_schemas import ActivateCandidate, ProposeCandidate

router = APIRouter()

@router.get('/models')
def list_models(user=Depends(actor)):
    with transaction() as conn:
        return service.listing(conn)


@router.get('/models/active')
def active_model(user=Depends(actor)):
    with transaction() as conn:
        return service.current(conn)


@router.post('/models/candidates')
def propose(data: ProposeCandidate, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.propose(conn, user, data)
        record(conn, user, 'models.propose')
        return output


@router.post('/models/activate')
def activate(data: ActivateCandidate, user=Depends(actor)):
    allow(user, ('reviewer',))
    with transaction() as conn:
        output = service.activate(conn, user, data)
        record(conn, user, 'models.activate')
        return output
