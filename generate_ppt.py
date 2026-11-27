"""Generate modern 16:9 PowerPoint Presentation for AI Study Scheduler."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette
    C_BG_DARK = RGBColor(15, 23, 42)      # Slate 900
    C_BG_CARD = RGBColor(30, 41, 59)      # Slate 800
    C_PRIMARY = RGBColor(37, 99, 235)     # Royal Blue
    C_CYAN = RGBColor(56, 189, 248)       # Sky Cyan
    C_WHITE = RGBColor(255, 255, 255)
    C_MUTED = RGBColor(148, 163, 184)     # Slate 400
    C_ACCENT_GREEN = RGBColor(34, 197, 94)# Green
    C_CARD_BORDER = RGBColor(51, 65, 85)

    def set_slide_background(slide, color=C_BG_DARK):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, title, category="AI COURSE PROJECT | CSE VIT VELLORE"):
        # Category / Pill
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(11), Inches(0.4))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = C_CYAN

        # Title
        t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.5), Inches(0.8))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(24)
        p_t.font.bold = True
        p_t.font.color.rgb = C_WHITE

    def add_card(slide, left, top, width, height, bg_color=C_BG_CARD, border_color=C_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
        return card

    # ==========================================
    # SLIDE 1: Title Slide
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_BG_DARK)

    # Accent decorative bar
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.15), Inches(4.2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_CYAN
    bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(1.4), Inches(11.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "ARTIFICIAL INTELLIGENCE CAPSTONE PROJECT"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = C_CYAN
    p0.space_after = Pt(14)

    p1 = tf.add_paragraph()
    p1.text = "AI Study Scheduler"
    p1.font.size = Pt(38)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE
    p1.space_after = Pt(8)

    p2 = tf.add_paragraph()
    p2.text = "Reinforcement Learning Guided Constraint Solving for Adaptive Study Scheduling"
    p2.font.size = Pt(20)
    p2.font.color.rgb = C_MUTED
    p2.space_after = Pt(30)

    p3 = tf.add_paragraph()
    p3.text = "Authors:  Amrutha Babu (24BCE2832)  &  Suhani Mohapatra (24BCE2844)"
    p3.font.size = Pt(15)
    p3.font.bold = True
    p3.font.color.rgb = C_WHITE
    p3.space_after = Pt(6)

    p4 = tf.add_paragraph()
    p4.text = "School of Computer Science and Engineering (SCOPE), VIT Vellore • 2026"
    p4.font.size = Pt(13)
    p4.font.color.rgb = C_MUTED

    # ==========================================
    # SLIDE 2: Problem Statement
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "The Real-World Problem: Why Traditional Timetables Fail")

    cards_data = [
        ("1. Cognitive Rhythm vs. Rigid Blocks", 
         "Students don't operate at constant energy. Scheduling heavy mathematics right after 5 hours of continuous university lectures leads directly to procrastination and burnout.",
         C_PRIMARY),
        ("2. Deadline Cascades & Panic", 
         "Standard tools (Google Calendar, fixed spreadsheets) don't anticipate deadline clustering. When 3 assignments collide, students panic, cram all night, and drop other courses.",
         C_CYAN),
        ("3. The Spacing & Switching Penalty", 
         "Learning science (distributed practice) proves spaced sessions maximize retention. Yet students either clump 6 hours in one day or context-switch rapidly between 5 subjects.",
         C_ACCENT_GREEN)
    ]
    for i, (head, body, acc) in enumerate(cards_data):
        cx = Inches(0.8 + i * 3.95)
        add_card(s2, cx, Inches(1.8), Inches(3.7), Inches(4.8))
        
        tbox = s2.shapes.add_textbox(cx + Inches(0.25), Inches(2.0), Inches(3.2), Inches(4.3))
        tf = tbox.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = head
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = acc
        p.space_after = Pt(14)
        
        p2 = tf.add_paragraph()
        p2.text = body
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_WHITE
        p2.space_before = Pt(8)

    # ==========================================
    # SLIDE 3: Why Pure Heuristics & Pure RL Fail
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "The AI Challenge: Why Existing Paradigms Fall Short")

    add_card(s3, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8))
    tb_l = s3.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.0), Inches(4.4))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "Approach A: Pure Heuristics / Static Solvers"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(12)

    bullets_a = [
        "Rigid assumptions: Fixed priority weights cannot sense if a student is falling behind.",
        "Zero personalization: Treats morning larks and night owls with the exact same rules.",
        "Fail under stress: When exam week hits, static solvers fail to re-allocate study weights dynamically."
    ]
    for b in bullets_a:
        pb = tf_l.add_paragraph()
        pb.text = "• " + b
        pb.font.size = Pt(13)
        pb.font.color.rgb = C_WHITE
        pb.space_after = Pt(10)

    add_card(s3, Inches(6.8), Inches(1.8), Inches(5.6), Inches(4.8))
    tb_r = s3.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.0), Inches(4.4))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "Approach B: Pure End-to-End RL"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = RGBColor(248, 113, 113) # Red/Coral
    p.space_after = Pt(12)

    bullets_b = [
        "Combinatorial explosion: 7 days × 15 time slots × 6 subjects = massive discrete state-action space.",
        "Fatal constraint violations: Pure neural networks violate hard calendar constraints (schedule study over live lectures) 20% to 40% of the time.",
        "Reward hacking: Unsafe schedules during training exploration make it unusable in real life."
    ]
    for b in bullets_b:
        pb = tf_r.add_paragraph()
        pb.text = "• " + b
        pb.font.size = Pt(13)
        pb.font.color.rgb = C_WHITE
        pb.space_after = Pt(10)

    # ==========================================
    # SLIDE 4: The Neuro-Symbolic Solution
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Our Innovation: Bi-Level Neuro-Symbolic Architecture")

    # Add diagram card
    add_card(s4, Inches(0.8), Inches(1.8), Inches(7.2), Inches(4.9))
    if os.path.exists("figures/fig1_architecture.png"):
        s4.shapes.add_picture("figures/fig1_architecture.png", Inches(0.9), Inches(1.9), Inches(7.0), Inches(4.7))

    # Explanation card
    add_card(s4, Inches(8.2), Inches(1.8), Inches(4.3), Inches(4.9))
    tb_expl = s4.shapes.add_textbox(Inches(8.4), Inches(2.0), Inches(3.9), Inches(4.5))
    tf_e = tb_expl.text_frame
    tf_e.word_wrap = True
    p = tf_e.paragraphs[0]
    p.text = "Decoupled Responsibilities"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(10)

    points = [
        ("Upper Level (RL Policy)", "Watches weekly student state (adherence, procrastination, energy, upcoming deadlines). Outputs 6 continuous objective weights."),
        ("Lower Level (CP-SAT Solver)", "Receives weights and solves integer linear programming model. Mathematically guarantees 100% hard constraints in <200ms."),
        ("Closed-Loop Feedback", "Simulated or real student executes the week. Weekly completion and fatigue reward the RL agent for long-term learning.")
    ]
    for title, desc in points:
        pt = tf_e.add_paragraph()
        pt.text = title
        pt.font.size = Pt(13)
        pt.font.bold = True
        pt.font.color.rgb = C_WHITE
        
        pd = tf_e.add_paragraph()
        pd.text = desc
        pd.font.size = Pt(11)
        pd.font.color.rgb = C_MUTED
        pd.space_after = Pt(8)

    # ==========================================
    # SLIDE 5: Mathematical Formulation
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Constraint Formulation: Hard Guarantees vs Soft Objectives")

    add_card(s5, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.9))
    tb_h = s5.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.0), Inches(4.5))
    tf_h = tb_h.text_frame
    tf_h.word_wrap = True
    p = tf_h.paragraphs[0]
    p.text = "100% Strict Hard Constraints (CP-SAT)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(10)

    hard_c = [
        "No Overlap with Classes: Binary mask prevents scheduling any block during college lectures.",
        "Daily Study Ceilings: Max 6 total hours per day to prevent acute mental exhaustion.",
        "Subject Session Limits: Max 3 hours of the same subject on any single day.",
        "Deadline Conformance: Required study quota must be placed before deadline day D_k."
    ]
    for h in hard_c:
        ph = tf_h.add_paragraph()
        ph.text = "✔ " + h
        ph.font.size = Pt(12)
        ph.font.color.rgb = C_WHITE
        ph.space_after = Pt(8)

    add_card(s5, Inches(6.8), Inches(1.8), Inches(5.6), Inches(4.9))
    tb_s = s5.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.0), Inches(4.5))
    tf_s = tb_s.text_frame
    tf_s.word_wrap = True
    p = tf_s.paragraphs[0]
    p.text = "Adaptive Soft Objectives (RL-Weighted)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_ACCENT_GREEN
    p.space_after = Pt(10)

    soft_c = [
        "Energy Alignment: Matches hardest subjects with student's peak circadian energy.",
        "Spacing / Distributed Practice: Penalizes back-to-back cramming; spreads learning across days.",
        "Subject Balance: Evenly distributes progress across all enrolled courses.",
        "Urgency Awareness: Front-loads subjects with immediate exam or submission dates.",
        "Context Switching Penalty: Prevents jarring 1-hour subject hopping."
    ]
    for s in soft_c:
        ps = tf_s.add_paragraph()
        ps.text = "★ " + s
        ps.font.size = Pt(12)
        ps.font.color.rgb = C_WHITE
        ps.space_after = Pt(8)

    # ==========================================
    # SLIDE 6: Reinforcement Learning & Training
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "RL Training: Stable-Baselines3 PPO & SAC")

    add_card(s6, Inches(0.8), Inches(1.8), Inches(6.8), Inches(4.9))
    if os.path.exists("figures/fig2_training.png"):
        s6.shapes.add_picture("figures/fig2_training.png", Inches(0.9), Inches(1.9), Inches(6.6), Inches(4.7))

    add_card(s6, Inches(7.8), Inches(1.8), Inches(4.7), Inches(4.9))
    tb_train = s6.shapes.add_textbox(Inches(8.0), Inches(2.0), Inches(4.3), Inches(4.5))
    tf_tr = tb_train.text_frame
    tf_tr.word_wrap = True
    p = tf_tr.paragraphs[0]
    p.text = "Training Details & Convergence"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(12)

    tr_points = [
        ("Simulated Student Environment", "Built on empirical psychological models (Steel's Procrastination equation + Cepeda's Spacing Effect)."),
        ("State Representation (16 dims)", "Rolling completion rates, subject difficulty profiles, deadline proximity, and historical fatigue."),
        ("Action Space (6 dims)", "Continuous weight vectors scaled to [0.1, 10.0]."),
        ("Rapid Convergence", "Reaches stable policy reward within 30,000 steps (~4 minutes on standard CPU).")
    ]
    for title, desc in tr_points:
        pt = tf_tr.add_paragraph()
        pt.text = title
        pt.font.size = Pt(13)
        pt.font.bold = True
        pt.font.color.rgb = C_WHITE
        pd = tf_tr.add_paragraph()
        pd.text = desc
        pd.font.size = Pt(11)
        pd.font.color.rgb = C_MUTED
        pd.space_after = Pt(8)

    # ==========================================
    # SLIDE 7: Key Experimental Results
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Experimental Results: 150 Held-Out Students, 15-Week Semesters")

    add_card(s7, Inches(0.8), Inches(1.8), Inches(7.0), Inches(4.9))
    if os.path.exists("figures/fig3_main_results.png"):
        s7.shapes.add_picture("figures/fig3_main_results.png", Inches(0.9), Inches(1.9), Inches(6.8), Inches(4.7))

    # Metric summary card
    add_card(s7, Inches(8.0), Inches(1.8), Inches(4.5), Inches(4.9))
    tb_m = s7.shapes.add_textbox(Inches(8.2), Inches(2.0), Inches(4.1), Inches(4.5))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True
    p = tf_m.paragraphs[0]
    p.text = "Key Performance Metrics"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(10)

    stats = [
        ("65% Reduction in Missed Deadlines", "Deadline miss rate dropped from 66.8% (naive) to 23.6% (PPO) and 22.5% (SAC)."),
        ("+21.5% Higher Study Adherence", "Mean study completion increased from 64.6% to 86.1% across full semesters."),
        ("3.3x Increase in Student Return", "Overall semester cumulative reward jumped from 4.30 to 14.40 (p < 0.001)."),
        ("195 ms Average Solve Time", "Google CP-SAT solves the entire weekly schedule in under a fraction of a second.")
    ]
    for h, b in stats:
        ph = tf_m.add_paragraph()
        ph.text = h
        ph.font.size = Pt(13)
        ph.font.bold = True
        ph.font.color.rgb = C_ACCENT_GREEN
        pb = tf_m.add_paragraph()
        pb.text = b
        pb.font.size = Pt(11)
        pb.font.color.rgb = C_MUTED
        pb.space_after = Pt(6)

    # ==========================================
    # SLIDE 8: Dynamic Weight Adaptation
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "Explainability: How the AI Truly Adapts (Figure 6)")

    add_card(s8, Inches(0.8), Inches(1.8), Inches(6.8), Inches(4.9))
    if os.path.exists("figures/fig6_weights.png"):
        s8.shapes.add_picture("figures/fig6_weights.png", Inches(0.9), Inches(1.9), Inches(6.6), Inches(4.7))

    add_card(s8, Inches(7.8), Inches(1.8), Inches(4.7), Inches(4.9))
    tb_wa = s8.shapes.add_textbox(Inches(8.0), Inches(2.0), Inches(4.3), Inches(4.5))
    tf_wa = tb_wa.text_frame
    tf_wa.word_wrap = True
    p = tf_wa.paragraphs[0]
    p.text = "The 'Proof' of Intelligence"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(12)

    wa_bullets = [
        "Normal Weeks (Low Pressure): The policy elevates Spacing and Energy weights, ensuring healthy habit building and distributed learning.",
        "Deadline-Crunch Weeks: When multiple assignments hit simultaneously, the policy dynamically spikes the Urgency weight.",
        "No Hand-Crafting: The neural policy discovers this human-like trade-off entirely through reward maximization, outperforming static weights."
    ]
    for b in wa_bullets:
        pb = tf_wa.add_paragraph()
        pb.text = "• " + b
        pb.font.size = Pt(12)
        pb.font.color.rgb = C_WHITE
        pb.space_after = Pt(10)

    # ==========================================
    # SLIDE 9: Real-User Validation & Live Demo
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Real Student Deployment & Live Execution")

    add_card(s9, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.9))
    tb_cmd = s9.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(5.2), Inches(4.5))
    tf_cmd = tb_cmd.text_frame
    tf_cmd.word_wrap = True
    p = tf_cmd.paragraphs[0]
    p.text = "Live Console Execution"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN
    p.space_after = Pt(10)

    code_text = (
        "$ python -m real_user.generate_schedule \\\n"
        "         real_user/amrutha_profile.json --week 1\n\n"
        ">> weights (ppo): [0.34, 1.18, 10.0, 0.33, 0.17, 2.93]\n"
        ">> status: FEASIBLE in 188 ms\n\n"
        "Mon: 17:00 AI, 19:00 AI, 21:00 AI\n"
        "Tue: 17:00 AI, 19:00 AI, 21:00 AI\n"
        "Wed: 17:00 OS, 19:00 OS, 21:00 OS\n"
        "Thu: 17:00 DBMS, 19:00 DBMS, 21:00 DBMS\n"
        "Fri: 18:00 Maths, 19:00 DBMS, 20:00 Maths\n"
        "Sat: 17:00 Maths, 19:00 Maths, 21:00 Maths\n"
        "Sun: 17:00 OS, 19:00 OS"
    )
    p_code = tf_cmd.add_paragraph()
    p_code.text = code_text
    p_code.font.size = Pt(11)
    p_code.font.name = "Consolas"
    p_code.font.color.rgb = C_WHITE

    add_card(s9, Inches(6.8), Inches(1.8), Inches(5.6), Inches(4.9))
    tb_val = s9.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.0), Inches(4.5))
    tf_val = tb_val.text_frame
    tf_val.word_wrap = True
    p = tf_val.paragraphs[0]
    p.text = "Real Student Protocol"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_ACCENT_GREEN
    p.space_after = Pt(12)

    val_points = [
        "Tested on Real VIT Timetables: Input profiles (amrutha_profile.json, suhani_profile.json) incorporate real university theory & lab lecture hours.",
        "Daily Adherence Tracking: Automatically writes CSV logs with 1/0 completion, subjective energy (1-5), and reason-if-skipped.",
        "Closed-Loop Real-World Tuning: The model reads previous weeks' logged completions to calibrate subsequent week schedules."
    ]
    for v in val_points:
        pv = tf_val.add_paragraph()
        pv.text = "✔ " + v
        pv.font.size = Pt(12)
        pv.font.color.rgb = C_WHITE
        pv.space_after = Pt(10)

    # ==========================================
    # SLIDE 10: Conclusion & Summary
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "Summary & Key Contributions")

    c_cards = [
        ("1. Neuro-Symbolic Synergy", 
         "Proved that combining RL for strategic soft trade-offs with CP-SAT for hard constraint guarantees completely eliminates scheduling errors while preserving adaptiveness.",
         C_PRIMARY),
        ("2. Empirical Rigor", 
         "Extensive testing across 150 student profiles (over 2,250 student weeks) showed statistically significant gains (p < 0.001) and a 65% reduction in missed deadlines.",
         C_CYAN),
        ("3. Instant Feasibility", 
         "Achieved sub-200ms solve times, proving feasibility for deployment into real student calendar applications or LMS platforms like Moodle/Canvas.",
         C_ACCENT_GREEN)
    ]
    for i, (head, body, acc) in enumerate(c_cards):
        cx = Inches(0.8 + i * 3.95)
        add_card(s10, cx, Inches(1.8), Inches(3.7), Inches(4.8))
        
        tbox = s10.shapes.add_textbox(cx + Inches(0.25), Inches(2.0), Inches(3.2), Inches(4.3))
        tf = tbox.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = head
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = acc
        p.space_after = Pt(14)
        
        p2 = tf.add_paragraph()
        p2.text = body
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_WHITE
        p2.space_before = Pt(8)

    # ==========================================
    # SLIDE 11: Final Q&A Slide
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_BG_DARK)

    tb_end = s11.shapes.add_textbox(Inches(1.5), Inches(2.2), Inches(10.3), Inches(3.5))
    tf_end = tb_end.text_frame
    tf_end.word_wrap = True

    p_thx = tf_end.paragraphs[0]
    p_thx.text = "Thank You!"
    p_thx.font.size = Pt(44)
    p_thx.font.bold = True
    p_thx.font.color.rgb = C_WHITE
    p_thx.alignment = PP_ALIGN.CENTER
    p_thx.space_after = Pt(12)

    p_qa = tf_end.add_paragraph()
    p_qa.text = ""
    p_qa.font.size = Pt(22)
    p_qa.font.color.rgb = C_CYAN
    p_qa.alignment = PP_ALIGN.CENTER
    p_qa.space_after = Pt(24)

    p_authors = tf_end.add_paragraph()
    p_authors.text = "Amrutha Babu (24BCE2832) • Suhani Mohapatra (24BCE2844)\nVIT Vellore"
    p_authors.font.size = Pt(14)
    p_authors.font.color.rgb = C_MUTED
    p_authors.alignment = PP_ALIGN.CENTER

    out_file = "AI_Study_Scheduler_Presentation.pptx"
    prs.save(out_file)
    print(f"Presentation saved successfully to {out_file}")

if __name__ == "__main__":
    create_deck()
