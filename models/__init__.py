from .services import Service, SERVICES
from .updates import apply_updates, last_checked

apply_updates(SERVICES)
