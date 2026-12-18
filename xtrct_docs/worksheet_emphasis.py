"""Optional reading cues for printed questions. Terms are literal, case-insensitive text."""
from functools import lru_cache
import re


PHYSICS_TERMS = (
    "initial velocity", "final velocity", "average velocity", "constant velocity",
    "initial speed", "final speed", "average speed", "constant speed",
    "velocity", "speed", "acceleration", "constant acceleration", "displacement",
    "net displacement", "total distance", "distance", "elapsed time", "time",
    "launch angle", "launch speed", "maximum height", "horizontal distance",
    "mass", "center of mass", "net force", "applied force", "normal force",
    "average force", "average net force", "tension", "frictionless",
    "coefficient of friction", "coefficient of static friction", "coefficient of kinetic friction",
    "momentum", "initial momentum", "final momentum", "change in momentum",
    "momentum change", "impulse", "net impulse", "stick together", "sticks together",
    "at rest", "released from rest", "from rest", "stationary",
    "leftward", "rightward", "upward", "downward", "left", "right",
)

_MEASUREMENT = (
    r"(?<![\w.])[+−-]?(?:\d+(?:\.\d+)?|\.\d+)\s*"
    r"(?:kg[· ]?m/s|m/s(?:²|\^2|2)?|N[· ]?s|kg|N|km/h|km|cm|m|s|seconds?|meters?|degrees?|°"
    r"|newtons?|kilograms?)(?!\w)"
)


@lru_cache(maxsize=128)
def emphasis_pattern(terms=(), automatic=True):
    """Use the longest matching phrase. Keep labels in 'Mass = 5 kg' light."""
    patterns = []
    if automatic:
        patterns.append(_MEASUREMENT)
    phrases = set(PHYSICS_TERMS if automatic else ()).union(terms)
    if phrases:
        alternatives = "|".join(re.escape(t) for t in sorted(phrases, key=len, reverse=True))
        patterns.append(r"(?<!\w)(?:" + alternatives + r")(?!\w|\s*=)")
    return re.compile("|".join(patterns), re.IGNORECASE) if patterns else None
