"""Role constants. The only role that public registration may create is ATHLETE."""

ATHLETE = "athlete"
EVALUATOR = "evaluator"
ADMIN = "admin"

ALL_ROLES = (ATHLETE, EVALUATOR, ADMIN)
PUBLIC_REGISTRATION_ROLE = ATHLETE

ROLE_LABELS = {
    ATHLETE: "Athlete",
    EVALUATOR: "Coach / Evaluator",
    ADMIN: "Administrator",
}

# Endpoint each role lands on after login.
ROLE_HOME_ENDPOINTS = {
    ATHLETE: "athlete.dashboard",
    EVALUATOR: "evaluator.dashboard",
    ADMIN: "admin.dashboard",
}
