# Real-user validation protocol (2 weeks, 2 participants)

1. Edit `real_user/<name>_profile.json` with your real class timetable (hour of each class),
   subjects, hours owed this week, deadline day (0 = Mon … 6 = Sun), difficulty (0–1),
   and the hour you feel most alert (`peak_hour`).
2. Sunday evening: `python -m real_user.generate_schedule real_user/<name>_profile.json --week 1`
   → prints the timetable and writes `real_user/logs/<name>_week1.csv`.
3. Every evening fill each row: `date`, `completed` (1/0), `energy_1to5`, `difficulty_1to5`,
   `reason_if_skipped` (short text).
4. Week 2: update hours owed / deadlines in the profile, run with `--week 2`, log again.
5. `python -m real_user.analyze_logs` → adherence per person/week, adherence by energy,
   skip reasons. Compare with simulated adherence for similar profiles.

The log is used for validation only, never for training.
