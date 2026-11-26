from domain.matches_api import router as matches
from domain.models_api import router as models
from domain.plies_api import router as plies
from domain.referee_flags_api import router as referee_flags
from domain.errata_api import router as errata

routers = (matches, models, plies, referee_flags, errata,)
