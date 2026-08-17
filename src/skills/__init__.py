# Skills package
from .boveda_skill import BovedaSkill
from .ingesta_documentos_skill import IngestaDocumentosSkill
from .memoria_skill import MemoriaEpisodicaSkill
from .interpreter_skill import InterpreterSkill
from .os_control_skill import OSControlSkill
from .phonetic_skill import PhoneticLearningSkill
from .http_client_skill import HttpClientSkill
from .spotify_skill import SpotifySkill
from .self_evolution_skill import SelfEvolutionSkill

__all__ = [
    "BovedaSkill",
    "IngestaDocumentosSkill",
    "MemoriaEpisodicaSkill",
    "InterpreterSkill",
    "OSControlSkill",
    "PhoneticLearningSkill",
    "HttpClientSkill",
    "SpotifySkill",
    "SelfEvolutionSkill",
]
