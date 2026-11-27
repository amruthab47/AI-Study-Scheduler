"""Schedule Execution and Feedback: weekly outcome -> metrics and reward."""
import numpy as np

# reward = adherence - MISS_PEN * deadline-miss share - BAL_PEN * std(daily hours)
MISS_PEN = 1.0
BAL_PEN = 0.1
PROGRESS_W = 0.5


def week_metrics(out: dict) -> dict:
    due = out["deadlines_due"]
    return dict(
        adherence=out["adherence"],
        deadlines_due=due,
        deadlines_missed=out["deadlines_missed"],
        miss_rate=out["deadlines_missed"] / due if due else 0.0,
        balance_std=float(np.std(out["daily_planned"])),
        completed=out["completed"],
        planned=out["planned"],
        density=out["density"],
    )


def reward(out: dict, required_hours: int, expected: bool = False) -> float:
    """expected=True (training only) replaces the sampled completions by the simulator's
    completion probabilities: same expectation, much lower variance."""
    m = week_metrics(out)
    adh = out["expected_adherence"] if expected else m["adherence"]
    done = out["expected_completed"] if expected else out["completed"]
    # progress keeps the agent from preferring weeks where little is planned
    progress = done / required_hours if required_hours else 1.0
    return float(adh + PROGRESS_W * progress
                 - MISS_PEN * m["deadlines_missed"]
                 - BAL_PEN * m["balance_std"])
