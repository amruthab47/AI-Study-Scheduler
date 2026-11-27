"""Global configuration for the AI Study Scheduler."""

DAYS = 7                 # Mon..Sun
SLOTS = 14               # one-hour slots, 08:00 - 22:00
START_HOUR = 8
DAILY_CAP = 6            # max self-study hours per day (hard)
WEEKS_PER_SEMESTER = 14
MAX_SUBJECTS = 6         # encoder pads to this many subjects

# Soft objective terms, in the order the weight vector is interpreted.
SOFT_TERMS = ["energy", "spacing", "balance", "urgency", "switching", "overload"]
COMFORT_HOURS = 3       # hours per day before the overload term starts counting
N_WEIGHTS = len(SOFT_TERMS)
W_MIN, W_MAX = 0.1, 10.0          # range a policy action in [0, 1] is mapped to

# Hand-tuned static weights used by the CSP baseline.
STATIC_WEIGHTS = [3.0, 2.0, 2.0, 3.0, 1.0, 2.0]

SLACK_PENALTY = 10_000   # per unscheduled required hour (keeps model always feasible)
COEF_SCALE = 10          # float weights -> integer CP-SAT coefficients
SOLVER_TIME_LIMIT = 0.2  # seconds per weekly solve (greedy hint makes this enough)
SOLVER_WORKERS = 1      # one thread per solve; parallelism comes from parallel environments
