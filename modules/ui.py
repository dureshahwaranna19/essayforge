import json
from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from modules.ai import RUBRIC

TOPICS = [
    ("Education is the foundation of national development", "Education", "Easy", "Argumentative"),
    ("Climate change is a non-traditional security threat to Pakistan", "Climate", "Medium", "Analytical"),
    ("Democratic continuity and institutional stability in Pakistan", "Governance", "Hard", "Argumentative"),
    ("Economic growth without human development is unsustainable", "Economy", "Medium", "Argumentative"),
    ("Technology: an instrument of empowerment or inequality?", "Technology", "Medium", "Debate"),
    ("Water insecurity and the future of Pakistan", "Climate", "Hard", "Analytical"),
    ("The role of women in national development", "Society", "Easy", "Argumentative"),
    ("Globalization and the changing nature of sovereignty", "International Relations", "Hard", "Analytical"),
    ("Social media: strengthening or weakening democratic discourse?", "Technology", "Medium", "Debate"),
    ("Good governance is more important than abundant resources", "Governance", "Hard", "Philosophical"),
]

def _payloads(store, kind):
    return [x["payload"] for x in store.list(kind)]

def _show_feedback(result):
    score = result.get("overall_score")
    if score is not None:
        st.metric("Estimated training score", f"{score}/100")
    st.info(result.get("score_note", "Training assessment only; not an official examination score."))
    st.subheader("Examiner's verdict")
    st.write(result.get("examiner_verdict", ""))
    for section, title in [
        ("strengths", "What worked"),
        ("priority_weaknesses", "Priority weaknesses"),
        ("grammar_errors", "Grammar and expression"),
        ("argument_analysis", "Argument analysis"),
        ("evidence_issues", "Evidence issues"),
        ("structure_feedback", "Structure"),
        ("rewrite_tasks", "Rewrite assignments"),
        ("next_practice", "Next practice"),
    ]:
        items = result.get(section, [])
        if items:
            st.subheader(title)
            for item in items:
                if isinstance(item, dict):
                    st.markdown("**" + str(item.get("issue", item.get("original", item.get("point", "Observation")))) + "**")
                    st.write(item.get("why_it_hurts", item.get("rule", item.get("analysis", item.get("detail", "")))))
                    if item.get("quoted_text"):
                        st.caption("Your text: " + item["quoted_text"])
                    if item.get("correction"):
                        st.success("Suggested correction: " + item["correction"])
                    if item.get("fix"):
                        st.info("How to fix: " + item["fix"])
                else:
                    st.write("• " + str(item))

def dashboard_page(store):
    st.title("Your learning dashboard")
    essays = _payloads(store, "assessment")
    plans = _payloads(store, "plan")
    tasks = _payloads(store, "task")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Assessments", len(essays))
    c2.metric("Plans saved", len(plans))
    c3.metric("Tasks logged", len(tasks))
    scores = [e.get("result",{}).get("overall_score") for e in essays if isinstance(e.get("result",{}).get("overall_score"), (int,float))]
    c4.metric("Latest score", f"{scores[0]:.1f}/100" if scores else "—")
    st.subheader("Today's one-hour routine")
    routine = [
        ("10 min","Read one editorial; identify its central claim."),
        ("10 min","Extract one argument and one piece of evidence."),
        ("10 min","Grammar or vocabulary practice."),
        ("20 min","Write one paragraph, introduction or outline."),
        ("10 min","Review mistakes and rewrite one weak sentence."),
    ]
    for duration, task in routine:
        st.write(f"**{duration}** — {task}")
    st.subheader("Your current priorities")
    if essays:
        latest = essays[0]["result"]
        for item in latest.get("priority_weaknesses", [])[:3]:
            st.warning(item.get("issue","Review this weakness"))
    else:
        st.info("Submit your first introduction or paragraph in the AI Examiner to establish a baseline.")

def planner_page(store):
    st.title("Study planner")
    st.caption("A one-hour daily plan. Adjust the start date and duration to suit your examination timeline.")
    start = st.date_input("Programme start date", date.today())
    days = st.selectbox("Programme length", [7,14,30,60,90], index=2)
    focus = st.selectbox("Current priority", ["Balanced development","Grammar and expression","Argumentation and critical thinking","Full essay practice"])
    if st.button("Generate study plan", type="primary"):
        plan = {"start":str(start),"days":days,"focus":focus,"daily_minutes":60}
        store.add("plan", plan)
        st.session_state.active_plan = plan
    plan = st.session_state.get("active_plan")
    if not plan:
        saved = _payloads(store,"plan")
        plan = saved[0] if saved else None
    if plan:
        st.subheader(f"{plan['days']}-day programme")
        phases = [
            ("Days 1–7","Sentence accuracy, grammar, vocabulary and paragraph unity"),
            ("Days 8–14","Topic interpretation, thesis statements, introductions and PEEL paragraphs"),
            ("Days 15–21","Outlines, counterarguments, evidence and critical analysis"),
            ("Days 22–30","Full essays, timed writing, revision and reassessment"),
        ]
        for label, desc in phases:
            st.markdown(f"**{label}:** {desc}")
        st.subheader("Daily task tracker")
        task_date = st.date_input("Task date", date.today(), key="task_date")
        task_name = st.selectbox("Task", [
            "Editorial reading and argument extraction","Grammar and sentence practice",
            "Vocabulary in context","Write an introduction","Write a body paragraph",
            "Prepare an essay outline","Revise a previous submission","Timed essay practice",
            "Reflect and update mistake notebook"
        ])
        notes = st.text_area("What did you complete / learn?")
        if st.button("Save completed task"):
            store.add("task", {"date":str(task_date),"task":task_name,"notes":notes,"minutes":60})
            st.success("Task saved.")
    else:
        st.info("Generate your first plan to begin.")

def topics_page(store, coach):
    st.title("Topic library")
    categories = ["All","Pakistan Affairs","Governance","Economy","Education","Climate","International Relations","Technology","Society","Ethics"]
    category = st.selectbox("Category", categories)
    difficulty = st.selectbox("Difficulty", ["Easy","Medium","Hard"])
    if st.button("Generate topics with Groq"):
        try:
            result = coach.generate_topics(category, difficulty, 5)
            for topic in result.get("topics", []):
                store.add("topic", topic)
            st.success("Generated topics saved.")
        except Exception as e:
            st.error(str(e))
    saved = _payloads(store,"topic")
    local = [{"title":t[0],"category":t[1],"difficulty":t[2],"essay_type":t[3],"central_question":"Develop and defend a clear position.","dimensions":[],"preparation_task":"Create a thesis and a six-point outline."} for t in TOPICS]
    combined = saved + local
    for t in combined:
        if category != "All" and t.get("category") != category:
            continue
        if t.get("difficulty") != difficulty:
            continue
        with st.expander(f"{t.get('title','Untitled')} · {t.get('difficulty','') }"):
            st.write("**Type:**",t.get("essay_type",""))
            st.write("**Central question:**",t.get("central_question",""))
            st.write("**Dimensions:**",", ".join(t.get("dimensions",[])))
            st.write("**Preparation task:**",t.get("preparation_task",""))

def examiner_page(store, coach):
    st.title("AI examiner")
    st.caption("Submit your own work first. The examiner will identify weaknesses rather than write the essay for you.")
    task = st.selectbox("What are you submitting?", ["Introduction","Thesis statement","Essay outline","Body paragraph","Complete essay"])
    topic = st.text_input("Essay topic")
    word_hint = {"Introduction":"100–180 words","Thesis statement":"1–3 sentences","Essay outline":"Headings and subheadings","Body paragraph":"120–220 words","Complete essay":"Use the examination's required length"}
    st.caption("Suggested scope: " + word_hint[task])
    submission = st.text_area("Paste your writing", height=300, placeholder="Write independently before requesting feedback...")
    if st.button("Evaluate my work", type="primary", disabled=not submission.strip()):
        with st.spinner("The strict examiner is assessing your submission..."):
            try:
                result = coach.evaluate(submission, task, topic)
                store.add("assessment", {"task":task,"topic":topic,"text":submission,"result":result})
                st.session_state.last_result = result
                st.session_state.last_submission = submission
            except Exception as e:
                st.error(f"Evaluation failed: {e}")
    if st.session_state.get("last_result"):
        _show_feedback(st.session_state.last_result)
        st.download_button("Download assessment JSON", json.dumps(st.session_state.last_result,indent=2), file_name="essayforge_assessment.json", mime="application/json")

def writing_lab_page(store, coach):
    st.title("Writing laboratory")
    mode = st.selectbox("Practice mode", ["Sentence improvement","Introduction practice","Thesis development","PEEL paragraph","Counterargument","Conclusion practice"])
    topic = st.text_input("Topic / issue", key="lab_topic")
    draft = st.text_area("Your attempt", height=220)
    if st.button("Get coaching hints", disabled=not draft.strip()):
        try:
            result = coach.coach_task(mode, topic, draft)
            st.subheader("Diagnosis")
            st.write(result.get("diagnosis",""))
            st.subheader("Questions to think through")
            for q in result.get("questions",[]): st.write("• "+q)
            st.subheader("Hints")
            for h in result.get("hints",[]): st.write("• "+h)
            st.subheader("Your exercise")
            st.info(result.get("exercise",""))
            st.write("**Success criteria:**", result.get("success_criteria",[]))
        except Exception as e:
            st.error(str(e))
    st.caption("The coach gives hints and revision tasks; it should not replace your reasoning.")

def knowledge_page(store):
    st.title("Knowledge and evidence bank")
    with st.form("knowledge_form"):
        topic = st.text_input("Topic / theme")
        claim = st.text_area("Statistic, constitutional provision, case study or argument")
        source = st.text_input("Source / URL")
        year = st.text_input("Publication year or date")
        context = st.text_area("What does this evidence demonstrate?")
        submitted = st.form_submit_button("Save evidence")
    if submitted and claim.strip():
        store.add("evidence", {"topic":topic,"claim":claim,"source":source,"year":year,"context":context})
        st.success("Evidence saved.")
    for item in _payloads(store,"evidence"):
        with st.expander(f"{item.get('topic','General')} · {item.get('year','Date not given')}"):
            st.write(item.get("claim",""))
            st.caption(item.get("source","Source not supplied"))
            st.write(item.get("context",""))

def current_affairs_page(store):
    st.title("Current affairs reading desk")
    st.write("Use this desk to turn reading into arguments. Add an article manually, then answer the questions before asking AI for help.")
    with st.form("article_form"):
        title = st.text_input("Article headline")
        source = st.text_input("Publisher / URL")
        article = st.text_area("Paste a short excerpt or your notes", height=180)
        claim = st.text_area("What is the author's central claim?")
        evidence = st.text_area("What evidence supports it?")
        counter = st.text_area("What is a credible counterargument?")
        saved = st.form_submit_button("Save reading note")
    if saved:
        store.add("reading", {"title":title,"source":source,"article":article,"claim":claim,"evidence":evidence,"counterargument":counter})
        st.success("Reading note saved.")
    for r in _payloads(store,"reading"):
        with st.expander(r.get("title","Untitled reading")):
            st.write("**Claim:**",r.get("claim",""))
            st.write("**Evidence:**",r.get("evidence",""))
            st.write("**Counterargument:**",r.get("counterargument",""))
            st.caption(r.get("source",""))

def simulator_page(store, coach):
    st.title("Examination simulator")
    st.warning("For a genuine simulation, do not use AI or external assistance while writing.")
    topic = st.text_input("Examination topic")
    duration = st.selectbox("Duration (minutes)", [30,60,90,180], index=3)
    target = st.selectbox("Target word count", [500,1000,1500,2500,3000], index=4)
    st.write(f"**Simulation settings:** {duration} minutes · {target:,} words")
    st.caption("Start the timer when you begin. Streamlit reruns can reset browser-side timers; use a separate clock for strict exam conditions.")
    draft = st.text_area("Examination answer", height=360)
    st.write(f"Word count: **{len(draft.split())}** / {target:,}")
    if st.button("Submit examination", disabled=not draft.strip()):
        try:
            result = coach.evaluate(draft, "Complete essay", topic)
            store.add("assessment", {"task":"Exam simulation","topic":topic,"text":draft,"result":result,"duration":duration,"target_words":target})
            st.session_state.last_result = result
            st.success("Examination submitted and assessment saved.")
            _show_feedback(result)
        except Exception as e:
            st.error(str(e))

def analytics_page(store):
    st.title("Progress analytics")
    assessments = _payloads(store,"assessment")
    rows=[]
    for i,a in enumerate(reversed(assessments)):
        score=a.get("result",{}).get("overall_score")
        if isinstance(score,(int,float)):
            rows.append({"Attempt":i+1,"Score":score,"Task":a.get("task","")})
    if rows:
        df=pd.DataFrame(rows)
        st.metric("Average assessment score",f"{df.Score.mean():.1f}/100")
        st.plotly_chart(px.line(df,x="Attempt",y="Score",markers=True,title="Assessment scores over time",range_y=[0,100]),use_container_width=True)
        st.dataframe(df,use_container_width=True,hide_index=True)
    else:
        st.info("Complete assessments to unlock progress charts.")
    tasks=_payloads(store,"task")
    st.metric("Study sessions logged",len(tasks))
    if tasks:
        tdf=pd.DataFrame(tasks)
        st.bar_chart(tdf["task"].value_counts())

def mistakes_page(store):
    st.title("Mistake notebook")
    with st.form("mistake_form"):
        mistake=st.text_input("Mistake / recurring weakness")
        principle=st.text_area("Correct principle")
        example=st.text_area("Your corrected example")
        submit=st.form_submit_button("Save mistake")
    if submit and mistake.strip():
        store.add("mistake",{"mistake":mistake,"principle":principle,"example":example})
        st.success("Saved. Revisit this before your next essay.")
    items=_payloads(store,"mistake")
    if not items:
        st.info("Add recurring mistakes from your feedback. Review them weekly.")
    for m in items:
        with st.expander(m.get("mistake","Mistake")):
            st.write(m.get("principle",""))
            st.success(m.get("example",""))
