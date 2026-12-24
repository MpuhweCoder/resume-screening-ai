"""Resume Screening AI: parse resumes, extract skills and rank candidates."""

from .pipeline import screen_resumes
from .models import Candidate

__all__ = ["screen_resumes", "Candidate"]
__version__ = "1.0.0"
