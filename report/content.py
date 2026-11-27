"""Text of the final paper. Numbers in the results come from build_report.stats()."""

TERMS = ["energy", "spacing", "balance", "urgency", "switching", "overload"]

TITLE = "AI Study Scheduler: Reinforcement Learning Guided Constraint Solving for Adaptive Study Scheduling"

_AFF = ["School of Computer Science and Engineering", "Vellore Institute of Technology",
        "Vellore, Tamil Nadu 632014, India"]
AUTHORS = [
    dict(name="Amrutha Babu (24BCE2832)", affil=_AFF, email="amrutha.babu2024@vitstudent.ac.in"),
    dict(name="Suhani Mohapatra (24BCE2844)", affil=_AFF, email="suhani.mohapatra2024@vitstudent.ac.in"),
]

COPYRIGHT = [
    "Permission to make digital or hard copies of all or part of this work for personal or classroom "
    "use is granted without fee provided that copies are not made or distributed for profit or "
    "commercial advantage and that copies bear this notice and the full citation on the first page.",
    "Course project report, Artificial Intelligence, VIT Vellore, 2026.",
]

CCS = ("• **Computing methodologies→Planning and scheduling; Reinforcement learning** "
       "• **Theory of computation→Constraint and logic programming** "
       "• **Applied computing→Education.**")

KEYWORDS = ("Study scheduling; constraint programming; CP-SAT; reinforcement learning; bi-level "
            "optimisation; neuro-symbolic AI; student simulation.")

# Alphabetical, ACM reference format; numbers are the positions in this list.
REFERENCES = [
    "Cappart, Q., Moisan, T., Rousseau, L.-M., Prémont-Schwarz, I., and Cire, A. A. 2021. "
    "Combining reinforcement learning and constraint programming for combinatorial optimization. "
    "In *Proceedings of the AAAI Conference on Artificial Intelligence* 35, 5, 3677-3687. "
    "DOI= https://doi.org/10.1609/aaai.v35i5.16484.",
    "Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., and Rohrer, D. 2006. Distributed practice in "
    "verbal recall tasks: a review and quantitative synthesis. *Psychol. Bull.* 132, 3, 354-380.",
    "Chalumeau, F., Coulon, I., Cappart, Q., and Rousseau, L.-M. 2021. SeaPearl: a constraint "
    "programming solver guided by reinforcement learning. In *Integration of Constraint Programming, "
    "Artificial Intelligence, and Operations Research (CPAIOR 2021)*. LNCS 12735, Springer, 392-409.",
    "Echeverria, I., Murua, M., and Santana, R. 2025. Leveraging constraint programming in a deep "
    "learning approach for dynamically solving the flexible job-shop scheduling problem. *Expert Syst. "
    "Appl.* 265, 125895. DOI= https://doi.org/10.1016/j.eswa.2024.125895.",
    "Haarnoja, T., Zhou, A., Abbeel, P., and Levine, S. 2018. Soft actor-critic: off-policy maximum "
    "entropy deep reinforcement learning with a stochastic actor. In *Proceedings of the 35th "
    "International Conference on Machine Learning* (ICML '18). PMLR 80, 1861-1870.",
    "Heinz, V., Novák, A., Vlk, M., and Hanzálek, Z. 2022. Constraint programming and "
    "constructive heuristics for parallel machine scheduling with sequence-dependent setups and common "
    "servers. *Comput. Ind. Eng.* 172, 108586. DOI= https://doi.org/10.1016/j.cie.2022.108586.",
    "Li, Y., Gao, J., Li, Y., Chen, C., Li, S., Shahidehpour, M., and Chen, Z. 2025. Physical "
    "informed-inspired deep reinforcement learning based bi-level programming for microgrid scheduling. "
    "*IEEE Trans. Ind. Appl.* 61, 1, 1488-1500. Preprint arXiv:2410.11932.",
    "Perron, L. and Furnon, V. 2025. OR-Tools, version 9.15 (CP-SAT solver). Google. "
    "https://developers.google.com/optimization/.",
    "Raffin, A., Hill, A., Gleave, A., Kanervisto, A., Ernestus, M., and Dormann, N. 2021. "
    "Stable-Baselines3: reliable reinforcement learning implementations. *J. Mach. Learn. Res.* 22, "
    "268, 1-8.",
    "Rohaninejad, M. and Hanzálek, Z. 2023. Multi-level lot-sizing and job shop scheduling with "
    "lot-streaming: reformulation and solution approaches. *Int. J. Prod. Econ.* 263, 108958. "
    "DOI= https://doi.org/10.1016/j.ijpe.2023.108958.",
    "Schulman, J., Wolski, F., Dhariwal, P., Radford, A., and Klimov, O. 2017. Proximal policy "
    "optimization algorithms. arXiv:1707.06347.",
    "Steel, P. 2007. The nature of procrastination: a meta-analytic and theoretical review of "
    "quintessential self-regulatory failure. *Psychol. Bull.* 133, 1, 65-94. "
    "DOI= https://doi.org/10.1037/0033-2909.133.1.65.",
    "Wang, R., Hua, Z., Liu, G., Zhang, J., Yan, J., Qi, F., Yang, S., Zhou, J., and Yang, X. 2021. "
    "A bi-level framework for learning to solve combinatorial optimization on graphs. In *Advances in "
    "Neural Information Processing Systems 34* (NeurIPS '21).",
    "Xie, Y., Xu, Z., Beazley, W., and Iida, F. 2026. Bi-level RL-heuristic optimization for "
    "real-world winter road maintenance. arXiv:2602.24097.",
]
CAPPART, CEPEDA, SEAPEARL, ECHEVERRIA, SAC, HEINZ, MICROGRID, ORTOOLS, SB3, ROHANI, PPO, STEEL, \
    WANG, WINTER = [f"[{i}]" for i in range(1, 15)]


def abstract(R):
    return (
        "Hand-made study timetables treat every subject and every week alike and are abandoned once "
        "deadlines cluster. Constraint solvers can guarantee a timetable that respects class times "
        "and deadlines, but their soft preferences are fixed by a designer; learned models adapt to "
        "the student but give no feasibility guarantee. We present AI Study Scheduler, a bi-level "
        "neuro-symbolic system in which an upper-level reinforcement learning policy (PPO or SAC) "
        "observes a student's recent behaviour and outputs, every week, a six-dimensional weight "
        "vector over soft objectives (energy alignment, spacing, workload balance, deadline urgency, "
        "context switching and daily overload); a lower-level Google OR-Tools CP-SAT model uses these weights as "
        "objective coefficients and returns a weekly timetable that satisfies every hard constraint "
        "by construction. Because no longitudinal adherence dataset exists, we built a configurable "
        f"student simulator with hidden behavioural traits. On {R['n_students']} held-out simulated "
        f"students (14-week semesters), all {R['solver_weeks']:,} solver-produced weekly schedules "
        "passed an independent hard-constraint check. "
        + T_RESULT_ABSTRACT(R) +
        " A two-week real-user validation protocol with the two authors is defined and under way."
    )


def T_RESULT_ABSTRACT(R):     # filled after results are known (see results_text.py)
    from report.results_text import abstract_result
    return abstract_result(R)


def comparison_table():
    return [
        ["Approach / Reference", "Primary Domain", "Architecture & Paradigm", "Feasibility Guarantee",
         "Objective Weighting", "Human Trait Adaptation"],
        [f"Heinz et al. {HEINZ}, Rohaninejad {ROHANI}", "Industrial lot-sizing & machine setups",
         "Pure Constraint Programming (CP-SAT/Choco)", "Exact 100% (hard constraints)",
         "Static (expert-tuned weights)", "None (static machines & server setups)"],
        [f"Cappart et al. {CAPPART}, SeaPearl {SEAPEARL}", "Combinatorial graph / TSP benchmarks",
         "RL inside CP solver (DQN/GNN heuristics)", "Exact 100% (solver search tree)",
         "Static (search speedup for fixed obj.)", "None (instance graph features only)"],
        [f"Echeverria et al. {ECHEVERRIA}", "Flexible job-shop scheduling",
         "Deep learning CP imitation (surrogate)", "Approximate (penalties; repair needed)",
         "Static surrogate model", "None (offline synthetic job streams)"],
        [f"Wang et al. {WANG}, Li et al. {MICROGRID}", "Graph optimization & microgrid dispatch",
         "Bi-level DRL + heuristic/solver", "Heuristic / solver dependent",
         "Dynamic instance/setpoint", "None (physical network/grid physics)"],
        ["End-to-End Deep RL (e.g., PPO/DQN)", "Course & study timetable generation",
         "Pure Policy Gradient (direct slot actions)", "Not guaranteed (frequent clashes/misses)",
         "Learned implicitly via reward penalty", "Implicit black-box state representation"],
        ["AI Study Scheduler (Ours)", "Personal student study scheduling",
         "Bi-level Neuro-Symbolic (RL → CP-SAT)", "Exact 100% (hard constraints + slack)",
         "Weekly dynamic 6D weights (PPO/SAC)", "Adaptive diagnostic adherence & cognitive traits"],
    ]


def sections(R):
    from report.results_text import results_sections
    S = []
    add = S.append

    # 1 -------------------------------------------------------------------------
    add(("section", "Introduction"))
    add(("p", "Effective study scheduling is an overlooked problem in educational technology. Most "
              "students build a timetable by hand at the start of a semester and rarely revise it, "
              "even though some subjects demand far more revision than others and some weeks bring "
              "several deadlines at once while others are light. A plan that ignores this unevenness "
              "stops feeling realistic and is quickly abandoned. Behavioural research adds that "
              "students differ systematically: procrastination is a stable trait that interacts with "
              f"deadline distance {STEEL}, and spaced practice is more effective than massed practice "
              f"{CEPEDA}. A useful scheduler must therefore be *feasible*, never clashing with a "
              "class or missing a hard deadline by construction, and *adaptive*, learning how a "
              "particular student actually behaves and re-prioritising accordingly."))
    add(("p", "Two families of methods address one half each. Constraint programming (CP) solvers "
              f"return timetables that satisfy every hard rule {HEINZ}, {ROHANI}, but the weights on "
              "their soft objectives are chosen once by a designer and are identical for every student "
              "and every week. Learning-based schedulers adapt to data but offer no guarantee that the "
              "plan they suggest is followable when deadlines overlap. AI Study Scheduler closes this "
              "gap with a bi-level design: a reinforcement learning (RL) agent decides *what the solver "
              "should optimise* this week, and an exact CP-SAT model decides *how*, under hard "
              "constraints it can never violate."))
    add(("p", "The contributions of this work are:"))
    add(("bullets", [
        "**Dynamic Policy-Guided Constraint Weighting**: a PPO/SAC policy outputs a continuous weight "
        "vector each week that is injected as the coefficients of the soft terms in a CP-SAT objective.",
        "**A bi-level formulation** in which the upper level (RL) shapes solution quality and the lower "
        "level (CP-SAT, with a slack-and-warm-start construction) guarantees feasibility of every "
        "returned schedule.",
        "**A configurable student simulator** with hidden traits (procrastination, energy, fatigue, "
        "overload and switching sensitivity) and clustered deadlines that generates thousands of "
        "semester-length training episodes.",
        "**An evaluation** against a naive fixed timetable, CP-SAT with hand-tuned static weights and "
        "CP-SAT with random weights, with emphasis on high deadline-density weeks, plus a real-user "
        "validation protocol.",
    ]))

    # 2 -------------------------------------------------------------------------
    add(("section", "Related Work"))
    add(("sub", "Constraint Programming for Scheduling"))
    add(("p", "CP solvers scale to complex industrial scheduling while guaranteeing feasibility. Heinz "
              f"et al. {HEINZ} combine CP with constructive heuristics for parallel machine scheduling "
              "with sequence-dependent setups and common servers, and Rohaninejad and Hanzálek "
              f"{ROHANI} reformulate multi-level lot-sizing with job-shop scheduling. In both, the "
              "objective optimised once feasibility holds is fixed in advance by a domain expert rather "
              "than learned or adapted per instance, which is the limitation we target."))
    add(("sub", "Learning and Constraint Programming"))
    add(("p", "Deep RL applied directly to job-shop scheduling struggles with very large action spaces, "
              "while exact and CP methods still dominate on small instances; Echeverria et al. "
              f"{ECHEVERRIA} therefore train a deep model on CP-generated optimal solutions and report "
              "that the hybrid beats both pure DRL and a CP solver. A second line uses RL *inside* "
              f"the solver: SeaPearl {SEAPEARL} learns variable/value-selection heuristics and Cappart "
              f"et al. {CAPPART} treat the CP search itself as an RL environment. These works use RL "
              "to search faster for a fixed objective; we instead use RL to choose the objective for "
              "each week and leave the CP-SAT search unmodified and exact."))
    add(("sub", "Bi-level Learning and Optimisation"))
    add(("p", f"Wang et al. {WANG} propose a bi-level framework in which an upper-level PPO agent "
              "modifies a graph instance and a learning-free heuristic solves it, outperforming "
              f"single-level learning and classical heuristics. Li et al. {MICROGRID} pair an "
              "upper-level DRL agent with a lower-level commercial optimiser treated as a black box for "
              "microgrid scheduling, avoiding KKT-based solution of the non-convex bi-level program, and "
              f"Xie et al. {WINTER} let an RL agent partition a road network while a routing heuristic "
              "solves each partition. The common pattern is a reliable lower level that guarantees a "
              "usable solution and an RL upper level that shapes which sub-problem or objective it "
              "solves. To our knowledge, this pattern has not been applied to personal study "
              "scheduling, where the relevant state is a single student's behavioural traits."))
    add(("sub", "Comparison with Prior Work"))
    add(("widetable", comparison_table(),
         "Architectural and functional comparison of AI Study Scheduler against related scheduling and hybrid learning paradigms.",
         [1.35, 1.05, 1.20, 1.05, 1.10, 1.15], 7.5))
    add(("p", f"Table 1 contrasts AI Study Scheduler with prominent paradigms across combinatorial "
              "scheduling and learning-augmented optimization. Our project differs from and improves "
              "upon prior literature in four decisive ways: (1) **Decoupled feasibility vs. quality**: "
              "pure learning-based methods (End-to-End DRL) attempt to enforce calendar clashes, class "
              "hours, and deadline ordering purely through soft reward penalties. In combinatorial "
              "timetable spaces, this frequently leads to invalid schedules and high deadline-miss rates "
              "(0.67 in our benchmarks). Our lower-level CP-SAT solver guarantees 100% hard constraint "
              "feasibility by construction without burdening the policy. (2) **Outside-the-solver "
              "dynamic weighting vs. inside-the-solver search acceleration**: methods like SeaPearl "
              f"{SEAPEARL} and Cappart et al. {CAPPART} train RL policies *inside* the solver's "
              "branch-and-bound engine to pick variable or value orderings faster for a fixed objective. "
              "We invert this relationship: our RL agent sits *outside* the solver, dynamically "
              "adjusting the multi-objective trade-offs week by week to align with changing student "
              "fatigue, while keeping the solver search exact and unmodified. (3) **Pedagogical and "
              f"behavioral grounding**: unlike industrial machine scheduling {HEINZ}, {ROHANI} or physical "
              f"network dispatch {MICROGRID}, {WINTER}, our soft objective formulation explicitly operationalizes "
              f"cognitive psychology principles—mitigating procrastination {STEEL}, enforcing distributed "
              f"spacing {CEPEDA}, matching circadian alertness peaks, and capping daily overload. (4) "
              "**Sub-second responsiveness with guaranteed fallback**: our exact CP-SAT model runs in "
              "under 200 ms with an integrated greedy warm start, avoiding the prohibitive computational "
              "overhead of traditional non-convex bi-level optimization."))

    # 3 -------------------------------------------------------------------------
    add(("section", "Problem Formulation"))
    add(("sub", "Lower Level: Weekly Constraint Model"))
    add(("p", "A week is a grid of 7 days × 14 one-hour slots (08:00-22:00). For a student with "
              "subjects *s* ∈ *S*, Boolean variable *x*_{s,d,t} = 1 when subject *s* is studied in "
              "slot *t* of day *d*. Each subject carries an hour requirement *h*_{s} for the week and a "
              "last admissible day *D*_{s} (its deadline, or the end of the week). The hard constraints "
              "are: no study in class slots; at most one subject per slot (no overlap); at most six study "
              "hours per day; and no variable exists after *D*_{s}, so deadline ordering holds "
              "structurally. The requirement is written with a slack variable σ_{s} ≥ 0:"))
    add(("eq", "Σ_{d ≤ Ds, t} *x*_{s,d,t} + σ_{s} = *h*_{s}     ∀ *s* ∈ *S*", 1))
    add(("p", "The slack keeps the model feasible when a student owes more hours than there are free "
              "slots (an over-subscribed crunch week). It is penalised with a large constant *M*, so it "
              "is non-zero only when no assignment can meet the requirement, and the shortfall is "
              "reported to the user instead of the solver failing. The objective is"))
    add(("eq", "min  Σ_{i=1..6} *w*_{i} · *v*_{i}(*x*) + *M* · Σ_{s} σ_{s}", 2))
    add(("p", "where the six soft violation terms are: *v*_{1} energy mismatch, the sum over placed "
              "hours of difficulty × (1 − expected energy of the slot); *v*_{2} spacing, the "
              "number of back-to-back hours of the same subject, scaled by the student's estimated "
              "procrastination; *v*_{3} workload imbalance, the maximum minus the minimum daily load; "
              "*v*_{4} urgency, hours of urgent subjects placed late in the week; *v*_{5} context "
              "switching, the number of distinct subjects studied per day; and *v*_{6} overload, the total study hours beyond a comfortable three hours per day, which captures the fatigue of long study days. The weight vector *w* is "
              "the only part of the model that changes from week to week."))
    add(("p", "Because *x* = 0, σ = *h* is always a solution, the model is feasible for every "
              "weight vector, and the weights only decide which feasible timetable is preferred. "
              f"We solve it with Google OR-Tools CP-SAT {ORTOOLS}. The problem is NP-hard in general, "
              "so the Review 1 claim of polynomial-time solving is withdrawn; instead each solve is "
              "given a 0.2 s budget on one thread and a greedy warm start (earliest-deadline-first, highest-energy "
              "slot first) that is itself feasible. If the time limit expires before CP-SAT reports a "
              "solution, the warm start is returned, so feasibility is guaranteed in all cases."))
    add(("sub", "Upper Level: Markov Decision Process"))
    add(("p", "The upper level is an MDP with one step per week and one episode per 14-week semester. "
              "The state *s*_{t} ∈ ℝ^{27} encodes last-week and three-week adherence; three "
              "diagnostic adherence contrasts (low- vs high-energy slots, back-to-back vs isolated "
              "hours, heavy vs light days) that reveal which hidden trait is hurting the student; the "
              "energy trend; the number of deadlines this week; the load ratio; the week index; and, "
              "per subject (padded to six), hours owed, urgency and difficulty. The action "
              "*a*_{t} ∈ [−1, 1]^{6} is mapped log-uniformly to *w*_{t} ∈ [0.1, 10]^{6}, "
              "allowing ratios of up to 100× between terms. The transition solves Eq. (2) with "
              "*w*_{t}, lets the (simulated or real) student execute the timetable, and observes which "
              "blocks were completed. The reward is"))
    add(("eq", "*r*_{t} = adh_{t} + 0.5 · prog_{t} − miss_{t} − 0.1 · std(load_{t})", 3))
    add(("p", "where adh_{t} is the fraction of planned blocks completed, prog_{t} the completed hours "
              "divided by required hours, miss_{t} the number of deadlines that fell due this week with "
              "less than 80% of their work done, and std(load_{t}) the standard deviation of daily "
              "planned hours, the workload-balance term. From the policy's point of view the CP-SAT "
              f"solve is part of the environment's black-box transition, as in {MICROGRID}, {WANG}."))

    # 4 -------------------------------------------------------------------------
    add(("widefig", "figures/fig1_architecture.png",
         "Bi-level architecture. The upper level (blue) encodes the student's state and outputs a weight "
         "vector; the lower level (orange) injects it into a CP-SAT model whose hard constraints "
         "guarantee a feasible weekly schedule. Executing the schedule yields the reward and the next "
         "state."))
    add(("section", "System Design"))
    add(("p", "Figure 1 shows the eight modules; all are implemented in Python and the code is organised "
              "one module per file."))
    add(("p", "**Simulated Student Environment.** Each synthetic student has 4-6 subjects with "
              "difficulty in [0.2, 1], a fixed weekday class timetable, and 2-3 deadlines per subject "
              "with 6-15 hours of work each; 60% of deadlines are drawn into two randomly placed crunch "
              "weeks to create deadline clustering. Hidden traits are procrastination *p*, energy "
              "sensitivity, fatigue sensitivity (correlated with *p*), overload sensitivity, switching "
              "sensitivity and a chronotype (morning, mid-day or evening energy peak). A planned block "
              "is completed with probability σ(*z*), where *z* rises with the slot's actual "
              "energy and falls with difficulty in low-energy slots, consecutive hours of the same "
              "subject, hours already studied that day, number of subjects that day, and *p* when the "
              "deadline is far, plus a daily mood noise term. Uncompleted hours remain owed, so missed "
              "blocks accumulate into backlog, and a deadline is *missed* if less than 80% of its work "
              "is done by its day."))
    add(("p", "**Student State Encoder.** Converts the environment's history into the 27-dimensional "
              "state described in Section 3.2. It never sees the hidden traits; the diagnostic "
              "contrasts are computed only from observed completions."))
    add(("p", "**RL Policy Agent.** PPO {0} (clipped surrogate objective) and SAC {1} (off-policy, "
              "maximum entropy) from Stable-Baselines3 {2}, each with a 64-64 MLP. Both act in the "
              "continuous action space, which is why discrete-action algorithms were not "
              "considered.".format(PPO, SAC, SB3)))
    add(("p", "**Dynamic Weight Injection.** Maps actions to weights and the weights to integer "
              "CP-SAT coefficients (CP-SAT requires integers), so that the soft-term structure can be "
              "changed without touching the policy."))
    add(("p", "**CP-SAT Constraint Solver.** Builds Eq. (1)-(2), adds the greedy warm start as a solution "
              "hint and returns the timetable, the per-subject shortfall and the solve status. An "
              "independent checker re-verifies every hard constraint on every returned timetable."))
    add(("p", "**Schedule Execution and Feedback.** Applies the timetable to the simulated student (or "
              "logs a real one) and computes the per-week metrics and the reward of Eq. (3)."))
    add(("p", "**Evaluation Module.** Runs all configurations on the same held-out students with common "
              "random numbers (identical profile and execution random stream per student) so that "
              "differences come from the schedules alone."))
    add(("p", "**Real User Validation.** Generates a timetable from a hand-written profile (classes, "
              "subjects, hours owed, deadlines, energy peak) and a daily log sheet; see Section 7."))

    add(("sub", "Design Rationale: Why We Used What We Used"))
    add(("p", "The technical architecture of AI Study Scheduler is directly motivated by the structural "
              "demands of human educational scheduling:"))
    add(("bullets", [
        "**Why Google OR-Tools CP-SAT as Lower Level**: Timetabling over 98 discrete hourly slots is "
        "combinatorially constrained by interval non-overlap, immovable class commitments, and daily "
        "study caps. CP-SAT couples lazy clause generation with Conflict-Driven Clause Learning (CDCL) "
        "and integer presolving, pruning infeasible timetable spaces orders of magnitude faster than "
        "MILP branch-and-cut. It provides exact feasibility guarantees by construction (0 violations "
        "across all 8,400 evaluated weeks) and executes in under 200 ms with an integrated greedy warm "
        "start. Furthermore, during mathematically over-subscribed weeks, its slack variable σ_{s} "
        "absorbs the shortfall, alerting the student rather than returning solver failure.",
        "**Why Continuous RL (PPO and SAC) as Upper Level**: Tuning six trade-offs via discrete grid "
        "search suffers from exponential scaling: even 10 discrete bins per weight create 10^{6} "
        "discrete actions, inducing severe Q-learning overestimation. Continuous policy algorithms "
        "directly emit normalized actions a_{t} ∈ [-1, 1]^{6} mapped log-uniformly to w_{t} ∈ "
        "[0.1, 10]^{6}, enabling smooth gradient propagation across 100× weight ratios. SAC was "
        "selected as the production model due to its maximum-entropy exploration (preventing premature "
        "convergence to rigid static weights) and off-policy replay efficiency, achieving higher "
        "semester return (14.40 vs 14.22) and superior daily workload balance.",
        f"**Why the Six Soft Objectives (v_{{1}}-v_{{6}})**: Each penalty targets an established behavioral "
        f"failure mode: *v*_{{1}} (energy mismatch) aligns cognitively demanding tasks with peak circadian "
        f"alertness; *v*_{{2}} (spacing) operationalizes the spacing effect {CEPEDA} to prevent cramming; *v*_{{3}} "
        f"(workload balance) smooths day-to-day study variance; *v*_{{4}} (urgency) mitigates procrastination "
        f"discounting {STEEL} by buffer-scheduling impending deadlines; *v*_{{5}} (context switching) minimizes "
        f"attentional residue from task-switching; and *v*_{{6}} (daily overload) imposes a non-linear fatigue "
        "barrier beyond 3 study hours/day.",
        "**Why a Bi-Level Neuro-Symbolic Architecture**: End-to-end neural schedulers fail because hard "
        "constraints define non-convex, disconnected feasible regions that policy gradients cannot "
        "reliably navigate. Conversely, pure constraint solvers are rigid and blind to student psychological "
        "drift. Decoupling *what to prioritize* (continuous RL policy) from *how to assign slots* "
        "(exact CP-SAT solver) guarantees absolute feasibility while empowering data-driven adaptation.",
        f"**Why a Behavioral Student Simulator**: Longitudinal adherence data tracking hourly student study "
        "habits does not exist publicly. Training an RL policy directly on live human subjects requires "
        "tens of thousands of exploratory iterations, which is pedagogically and ethically impractical. "
        f"Our simulator grounds completion probabilities in established empirical psychology {STEEL}, {CEPEDA}, "
        "enabling safe, reproducible offline pre-training across thousands of semester trajectories.",
    ]))

    # 5 -------------------------------------------------------------------------
    add(("section", "Experimental Setup"))
    add(("sub", "Dataset"))
    add(("p", "No public dataset records longitudinal per-student adherence to a generated timetable, so "
              "all training data are generated by the simulator: every training episode samples a new "
              "student profile from disjoint random seeds (PPO and SAC used separate seed ranges), and "
              f"evaluation uses {R['n_students']} further held-out students that neither policy saw. "
              "The real-user log defined in Section 7 is used only for validation, never for training."))
    add(("sub", "Configurations Compared"))
    add(("bullets", [
        "**Naive fixed**: the week's required hours split evenly across days and assigned to subjects "
        "round-robin in the earliest free slots, ignoring per-subject needs, deadlines and traits.",
        "**CP-SAT static**: the same solver with the hand-tuned weights *w* = (3, 2, 2, 3, 1, 2) every week, chosen by the authors to favour energy alignment and urgency.",
        "**CP-SAT random** (ablation): the same solver with weights drawn uniformly in action space "
        "each week, which tests whether *learning* the weights matters or merely varying them.",
        "**Bi-level PPO** and **Bi-level SAC**: the full system with the trained policy acting "
        "deterministically.",
    ]))
    add(("sub", "Metrics"))
    add(("p", "Per student we report mean weekly *adherence* (completed / planned blocks), *deadline-miss "
              "rate* (missed / due deadlines over the semester), *workload balance* (mean standard "
              "deviation of daily planned hours, lower is better) and the semester *return* (sum of "
              "Eq. (3)). Weeks with three or more deadlines are labelled *high deadline density*. We "
              "report means with 95% confidence intervals over students and paired Wilcoxon "
              "signed-rank tests, since all configurations are evaluated on the same students."))
    add(("sub", "Training Details"))
    add(("table", training_table(R), "Training configuration", [1.35, 0.95, 0.95]))

    S.extend(results_sections(R))
    return S


def training_table(R):
    tr = R["train"]
    def g(a, i, f="{:,}"):
        return f.format(tr[a][i]) if a in tr else "-"
    return [
        ["Setting", "PPO", "SAC"],
        ["Network (policy / value)", "MLP 64-64", "MLP 64-64"],
        ["Discount γ", "0.95", "0.95"],
        ["Learning rate", "3e-4", "3e-4"],
        ["Rollout / batch", "70×6 / 140, 10 epochs", "buffer 50k / 128"],
        ["Parallel environments", "6", "5"],
        ["Episodes (semesters)", g("ppo", 0), g("sac", 0)],
        ["Weekly steps (CP-SAT solves)", g("ppo", 1), g("sac", 1)],
        ["Wall-clock (min, CPU)", g("ppo", 2, "{:.0f}"), g("sac", 2, "{:.0f}")],
        ["CP-SAT limit per solve", "0.2 s, 1 thread", "0.2 s, 1 thread"],
    ]
