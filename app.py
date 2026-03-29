#app.py

import streamlit as st
import pandas as pd
import re
from generator import *

st.set_page_config(layout="wide")
st.title("🚀 AI Requirement Engineering Dashboard")

# SESSION INIT (🔥 FIX ADDED HERE)
for key in ["abstracts","best","selected","models","final","test","selected_model"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ================= STEP 1 =================
idea = st.text_area("Enter Project Idea")

if st.button("Generate Abstracts"):
    with st.spinner("Generating Abstracts..."):
        st.session_state.abstracts = generate_abstracts(idea)

# ================= STEP 2 =================
if st.session_state.abstracts:
    st.text_area("Abstracts", st.session_state.abstracts)

    if st.button("Auto Select Best"):
        with st.spinner("Selecting Best..."):
            st.session_state.best = select_best_abstract(st.session_state.abstracts)

if st.session_state.best:
    st.success(st.session_state.best)

    if st.button("Confirm Abstract"):
        st.session_state.selected = st.session_state.best

# ================= STEP 3 =================
if st.session_state.selected:
    if st.button("Generate Requirements"):
        with st.spinner("Generating Requirements..."):
            st.session_state.models = {
                "Mistral": generate_requirements(st.session_state.selected,"mistral"),
                "Llama3": generate_requirements(st.session_state.selected,"llama3"),
                "Gemma": generate_requirements(st.session_state.selected,"gemma")
            }

# ================= STEP 4 =================
if st.session_state.models:

    data = []

    for m, t in st.session_state.models.items():
        st.subheader(m)
        st.text_area("", t, height=200)

        res = evaluate_requirements(t)
        data.append({"Model": m, **res})

    df = pd.DataFrame(data)
    st.dataframe(df)

    best = df.loc[df["Score"].idxmax()]["Model"]
    st.success(f"Best Model: {best}")

    sel = st.radio("Select Model", df["Model"])

    if st.button("Confirm Model"):
        st.session_state.final = st.session_state.models[sel]
        st.session_state.selected_model = sel.lower()   # 🔥 FIX IMPORTANT

# ================= STEP 5 (FINAL FLOWCHART FIX) =================
if st.session_state.final:

    st.text_area("Final Requirements", st.session_state.final)

    st.subheader("Enhanced System Flowchart")

    req_lines = re.findall(r"The system shall (.*)", st.session_state.final)

    # 🔥 GENERIC SMART DECISION (NO WRONG HARD-CODING)
    decision_text = "Is user input valid?"

    for line in req_lines:
        l = line.lower()

        if "login" in l or "authentication" in l:
            decision_text = "Are user credentials valid?"
            break
        elif "register" in l or "signup" in l:
            decision_text = "Is registration data valid?"
            break
        elif "search" in l:
            decision_text = "Is search query valid?"
            break
        elif "upload" in l:
            decision_text = "Is uploaded file valid?"
            break
        elif "payment" in l:
            decision_text = "Is payment successful?"
            break
        elif "input" in l or "data" in l:
            decision_text = "Is input data valid?"
            break

    # SAFE fallback (no nonsense like % 2)
    if not decision_text:
        decision_text = "Is process valid?"

    # Steps
    step1 = req_lines[0] if len(req_lines) > 0 else "Receive User Input"
    step2 = req_lines[1] if len(req_lines) > 1 else "Validate Input Data"
    step3 = req_lines[2] if len(req_lines) > 2 else "Process Request"

    graph = f"""
    digraph G {{
    rankdir=TB;
    node [fontname=Arial, fontsize=10];

    Start [shape=oval];
    Input [label="User Interaction", shape=box];
    Step1 [label="{step1}", shape=box];
    Step2 [label="{step2}", shape=box];
    Decision [label="{decision_text}", shape=diamond];
    Valid [label="Process Valid Request", shape=box];
    Invalid [label="Handle Invalid Input", shape=box];
    Step3 [label="{step3}", shape=box];
    Output [label="Display Results", shape=box];
    End [shape=oval];

    Start -> Input;
    Input -> Step1;
    Step1 -> Step2;
    Step2 -> Decision;

    Decision -> Valid [label="Yes"];
    Decision -> Invalid [label="No"];

    Valid -> Step3;
    Invalid -> Step3;

    Step3 -> Output;
    Output -> End;
    }}
    """

    st.graphviz_chart(graph)

# ================= STEP 6 =================
if st.session_state.final:

    if st.button("Generate Test Cases"):
        with st.spinner("Generating Functional Test Cases..."):

            test_data = generate_test_cases(
                st.session_state.final,
                st.session_state.selected_model
            )

            if test_data:
                df = pd.DataFrame(test_data, columns=[
                    "Requirement","Type","Input","Expected Output"
                ])
                st.session_state.test = df
            else:
                st.session_state.test = "No functional test cases generated"

    if isinstance(st.session_state.test, pd.DataFrame):
        st.dataframe(st.session_state.test, use_container_width=True)
    elif st.session_state.test:
        st.warning(st.session_state.test)