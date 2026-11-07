from app.models.user import User, UserProfile
from app.models.prediction import Prediction
from app.models.waste_category import WasteCategory, RecyclingGuide
from app.models.recycling_centre import RecyclingCentre, CentreMaterial
from app.models.environmental import EnvironmentalRecord, ModelVersion
from app.models.quiz import QuizQuestion, QuizAttempt
from app.models.activity_log import ActivityLog, SavedCentre

# New model files in this package are imported automatically so db.create_all() sees them.
import importlib as _il, pkgutil as _pk
for _m in _pk.iter_modules(__path__):
    _il.import_module(f'{__name__}.{_m.name}')
