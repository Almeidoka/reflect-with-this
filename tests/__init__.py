# Importar helpers primeiro garante que a pasta do jogo esteja no sys.path
# antes de qualquer teste importar config/core/models.
from . import helpers  # noqa: F401
