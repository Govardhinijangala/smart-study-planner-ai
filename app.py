import streamlit as st
import yaml, os, random, math
import pandas as pd
import matplotlib.pyplot as plt

# --- Helpers ---
CONFIG_PATH = "config.yaml"

def load_config():
    if not os.path.exists(CONFIG_PATH):
        return {"subjects": [], "baseline_hours": {}}
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f) or {"subjects": [], "baseline_hours": {}}

def save_config(cfg):
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(cfg, f)

def demo_summarize(topic):
    """Generate a realistic-seeming demo summary for a topic (offline)."""
    lines = []
    lines.append(f"**Short summary:** {topic} is an important concept. In simple terms, {topic} involves key ideas and practical techniques that are widely used in modern AI and ML workflows.")
    lines.append("**Key points:**")
    lines.append(f"- Definition and purpose of {topic}.")
    lines.append("- How it fits into the larger model-training pipeline (intuition, not heavy math).")
    lines.append("- Typical algorithms or techniques related to this topic.")
    lines.append("**Practical tips:**")
    lines.append("- Start with intuitive examples, then implement a small demo to solidify understanding.")
    related = suggest_related_topics(topic)
    lines.append("**Related topics:** " + ", ".join(related))
    return "\\n\\n".join(lines)

def suggest_related_topics(topic):
    # Simple keyword-based related-topic generator
    t = topic.lower()
    mapping = {
        "backpropagation": ["Gradient Descent", "Loss Function", "Chain Rule", "Neural Networks"],
        "cnn": ["Convolution", "Pooling", "Image Augmentation", "Transfer Learning"],
        "rnn": ["Sequence Modeling", "LSTM", "GRU", "Time Series"],
        "transformer": ["Attention Mechanism", "BERT", "GPT", "Positional Encoding"],
        "overfitting": ["Regularization", "Dropout", "Cross-validation", "Early Stopping"],
        "gradient": ["Learning Rate", "Momentum", "Adam Optimizer", "Gradient Clipping"],
    }
    for k,v in mapping.items():
        if k in t:
            return v
    # fallback: pick some general ML topics
    general = ["Gradient Descent", "Loss Function", "Regularization", "Model Evaluation", "Feature Engineering"]
    random.shuffle(general)
    return general[:4]

def generate_timetable(subjects, baseline_hours, total_hours, days=7):
    # Generate weighted allocation based on baseline_hours; then create a 7-day plan with realistic advice.
    if not subjects:
        return {}, "No subjects provided."
    # Ensure baseline for any subject
    b = {s: baseline_hours.get(s, 3) for s in subjects}
    total_baseline = sum(b.values()) or 1
    # initial allocation proportional to baseline
    alloc = {s: max(0.5, (b[s] / total_baseline) * total_hours) for s in subjects}
    # small random adjustments to simulate 'AI'
    for s in alloc:
        alloc[s] = round(max(0.25, alloc[s] * random.uniform(0.9, 1.12)), 1)
    # normalize to total_hours
    current_sum = sum(alloc.values())
    if current_sum > 0:
        factor = total_hours / current_sum
        for s in alloc:
            alloc[s] = round(max(0.25, alloc[s] * factor), 1)
    # build day-wise plan: focus heavier topics earlier in week for deep work
    sorted_subjects = sorted(subjects, key=lambda x: alloc.get(x,0), reverse=True)
    plan = {f"Day {i+1}": {} for i in range(days)}
    for i in range(days):
        day_capacity = round(total_hours / days, 1)
        remaining = day_capacity
        # first slot: allocate main subject (rotate heavy subjects)
        main = sorted_subjects[i % len(sorted_subjects)]
        main_alloc = round(min(remaining, alloc.get(main,1.0)), 1)
        plan[f"Day {i+1}"][main] = main_alloc
        remaining -= main_alloc
        # fill with other subjects
        for s in sorted_subjects:
            if remaining <= 0.2:
                break
            if s == main: continue
            take = round(min(remaining, alloc.get(s,0.25)/2), 1)
            if take <= 0: continue
            plan[f"Day {i+1}"].setdefault(s, 0)
            plan[f"Day {i+1}"][s] += take
            remaining -= take
        # small review block
        if remaining > 0.2:
            plan[f"Day {i+1}"]["Review"] = round(remaining,1)
    # realistic explanation text
    explanation = ("Based on your available hours and the baseline importance you set for each subject, "
                   "the planner has created a balanced 7-day schedule. Heavy-focus topics are scheduled earlier in the week "
                   "to allow deep, uninterrupted study sessions. Short review blocks are placed at the end of each day to reinforce learning.")
    return plan, explanation

def ai_insights(subjects, baseline_hours, timetable_alloc):
    # Generate demo AI insights based on allocations vs baseline
    insights = []
    avg = sum(timetable_alloc.values())/len(timetable_alloc) if timetable_alloc else 0
    for s in subjects:
        planned = timetable_alloc.get(s, 0)
        base = baseline_hours.get(s, 3)
        if planned < base * 0.6:
            insights.append(f"🔴 Consider increasing time for **{s}** — planned {planned} hrs is low compared to baseline {base} hrs.")
        elif planned > base * 1.4:
            insights.append(f"🟢 You are allocating generous time to **{s}** (planned {planned} hrs). Consider moving some hours if needed.")
    # general tip
    if not insights:
        insights.append("✅ Your allocation looks balanced across subjects. Keep this routine for consistent improvement.")
    return insights

# --- App ---
st.set_page_config(page_title="Smart Study Planner — AI Edition", layout="wide")

cfg = load_config()
SUBJECTS = cfg.get("subjects", [])
BASELINE = cfg.get("baseline_hours", {})

st.title("📘 Smart Study Planner — AI Edition")
tabs = st.tabs(["📚 Subjects", "🧠 AI Timetable", "📘 Summarizer", "🎥 YouTube Recommender", "📊 Dashboard", "ℹ️ About"])

# --- Subjects Tab ---
with tabs[0]:
    st.header("📚 Manage Subjects")
    col1, col2 = st.columns([2,1])
    with col1:
        st.subheader("Current Subjects")
        if SUBJECTS:
            df = pd.DataFrame([{"Subject": s, "Baseline Hours": BASELINE.get(s, "")} for s in SUBJECTS])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No subjects added yet. Add your first subject below.")

    with col2:
        st.subheader("Add / Edit Subject")
        new_subject = st.text_input("Subject name:")
        new_baseline = st.number_input("Baseline hours:", min_value=1, max_value=24, value=3)
        add_col, edit_col = st.columns(2)
        with add_col:
            if st.button("➕ Add Subject"):
                if new_subject:
                    if new_subject in SUBJECTS:
                        st.warning("Subject already exists.")
                    else:
                        SUBJECTS.append(new_subject)
                        BASELINE[new_subject] = new_baseline
                        cfg["subjects"] = SUBJECTS
                        cfg["baseline_hours"] = BASELINE
                        save_config(cfg)
                        st.success(f"Added subject {new_subject}.")
                else:
                    st.error("Enter a subject name.")
        with edit_col:
            to_edit = st.selectbox("Select subject to edit:", options=["--select--"]+SUBJECTS)
            if st.button("✏️ Update Subject"):
                if to_edit and to_edit != "--select--":
                    # update baseline only for simplicity
                    BASELINE[to_edit] = new_baseline
                    cfg["baseline_hours"] = BASELINE
                    save_config(cfg)
                    st.success(f"Updated baseline hours for {to_edit}.")
                else:
                    st.error("Select a subject to edit.")

    st.markdown("---")
    st.subheader("Danger Zone")
    if st.button("🧹 Clear All Subjects"):
        cfg["subjects"] = []
        cfg["baseline_hours"] = {}
        save_config(cfg)
        st.experimental_rerun()

# --- AI Timetable Tab ---
with tabs[1]:
    st.header("🧠 AI-Generated Personalized Timetable")
    if not SUBJECTS:
        st.info("Add subjects in the Subjects tab first.")
    else:
        total_hours = st.number_input("Total available study hours this week:", min_value=1, max_value=168, value=20)
        days = st.slider("Days to plan (1-14):", min_value=3, max_value=14, value=7)
        if st.button("⚙️ Generate Timetable"):
            timetable, explanation = generate_timetable(SUBJECTS, BASELINE, total_hours, days=days)
            # show summary text
            st.subheader("Plan Overview")
            st.write(explanation)
            st.markdown("### Suggested Weekly Allocation")
            alloc = {s:0 for s in SUBJECTS}
            for d in timetable:
                for s,h in timetable[d].items():
                    if s != "Review":
                        alloc[s] = round(alloc.get(s,0)+h,1)
            alloc_table = pd.DataFrame(list(alloc.items()), columns=["Subject","Planned Hours"])
            st.table(alloc_table)
            st.markdown("### 7-Day Plan")
            for day, blocks in timetable.items():
                st.markdown(f"**{day}**")
                for s,h in blocks.items():
                    st.write(f"- {s}: {h} hrs")
            # store last allocation to session state for dashboard insights
            st.session_state["last_alloc"] = alloc
            st.session_state["last_total_hours"] = total_hours

# --- Summarizer Tab ---
with tabs[2]:
    st.header("📘 Topic Summarizer / Concept Notes (Demo AI)")
    topic = st.text_input("Enter a topic to summarize:","Backpropagation")
    if st.button("🪄 Generate Notes"):
        if topic.strip():
            with st.spinner("Generating notes..."):
                summary = demo_summarize(topic.strip())
                st.markdown(f"### Summary for **{topic.strip()}**")
                st.markdown(summary)
        else:
            st.error("Please enter a topic.")

# --- YouTube Recommender Tab ---
with tabs[3]:
    st.header("🎥 Smart Doubt Solver — YouTube Recommendations")
    subject_choice = st.selectbox("Select subject:", options=SUBJECTS if SUBJECTS else ["(no subjects)"])
    yt_topic = st.text_input("Enter the topic/concept you have a doubt about:","Backpropagation")
    if st.button("🔍 Find YouTube Videos"):
        if yt_topic.strip():
            query = f"{yt_topic.strip()} {subject_choice}".strip()
            search_url = f"https://www.youtube.com/results?search_query={query.replace(' ','+')}"
            st.success(f"Top learning videos for **{query}**:")
            st.markdown(f"[▶️ Open YouTube search results for **{query}**]({search_url})")
            st.info("Tip: click the link and open the top 3-5 results — look for short explainers and channels with clear visuals.")
        else:
            st.error("Enter a topic to search for.")

# --- Dashboard Tab ---
with tabs[4]:
    st.header("📊 AI Visualization Dashboard")
    alloc = st.session_state.get("last_alloc", {s: BASELINE.get(s,0) for s in SUBJECTS})
    total = sum(alloc.values()) or 1
    if SUBJECTS:
        # Pie chart of allocation
        fig1, ax1 = plt.subplots(figsize=(5,4))
        labels = list(alloc.keys())
        sizes = [alloc[s] for s in labels]
        ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax1.axis('equal')
        st.pyplot(fig1)
        # Bar chart of hours
        fig2, ax2 = plt.subplots(figsize=(6,3))
        ax2.bar(labels, sizes)
        ax2.set_ylabel("Planned Hours")
        st.pyplot(fig2)
        # AI Insights (demo)
        st.markdown("### 🤖 AI Insights")
        insights = ai_insights(SUBJECTS, BASELINE, alloc)
        for ins in insights:
            st.write(ins)
    else:
        st.info("Add subjects to see dashboard visualizations.")

# --- About Tab ---
with tabs[5]:
    st.header("ℹ️ About this App")
    st.markdown("""
    **Smart Study Planner — AI Edition**

    Features:
    - Dynamic subject management (add/edit/remove)
    - AI-styled timetable generator (demo)
    - Topic summarizer / concept note generator (demo)
    - Smart YouTube recommender for quick video help
    - Visualization dashboard with AI-generated insights

    Built for demos and learning. This edition uses offline demo AI logic (no external API keys required).

    **Developer:** Govardhini (you can edit this in app.py)
    """)
