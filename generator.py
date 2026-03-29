#generator.py

import subprocess
import re

def clean_ansi(text):
    return re.sub(r'\x1B\[[0-?]*[ -/]*[@-~]', '', text)

def run_ollama(prompt, model):
    try:
        process = subprocess.Popen(
            ["ollama", "run", model],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        output, error = process.communicate(prompt)

        if process.returncode != 0:
            return error

        return clean_ansi(output).strip()

    except Exception as e:
        return str(e)

# ================= ABSTRACT =================
def generate_abstracts(user_input):
    prompt = f"""
Generate EXACTLY 3 abstracts for the SAME project.

STRICT:
- Same idea
- Only different approaches
- Include algorithms

Format:

Abstract 1:
...
Algorithms: ...

Abstract 2:
...
Algorithms: ...

Abstract 3:
...
Algorithms: ...

Project:
{user_input}
"""
    return run_ollama(prompt, "mistral")

def select_best_abstract(text):
    prompt = f"""
Select best abstract.

Return:
Best Abstract:
...
Algorithms Used:
...
Reason:
...

{text}
"""
    return run_ollama(prompt, "mistral")

# ================= REQUIREMENTS =================
def generate_requirements(abstract, model):
    prompt = f"""
Generate requirements.

STRICT:
- Same idea
- 12-18 Functional
- 6-10 Non-functional

Format:

Functional Requirements:
1. The system shall ...
...

Non-Functional Requirements:
1. The system shall ...
...

Abstract:
{abstract}
"""
    return run_ollama(prompt, model)

# ================= COUNT =================
def count_requirements(text):
    f_text = ""
    n_text = ""

    f_match = re.search(r"Functional Requirements:(.*?)Non-Functional Requirements:", text, re.S | re.I)
    n_match = re.search(r"Non-Functional Requirements:(.*)", text, re.S | re.I)

    if f_match:
        f_text = f_match.group(1)
    if n_match:
        n_text = n_match.group(1)

    f_count = len(re.findall(r"The system shall", f_text, re.I))
    n_count = len(re.findall(r"The system shall", n_text, re.I))

    return f_count, n_count

def evaluate_requirements(text):
    f, n = count_requirements(text)
    score = (f * 5) + (n * 3)
    return {"Functional": f, "Non-Functional": n, "Score": score}


# ================= TEST CASE (FUNCTIONAL ONLY FINAL FIX) =================
def generate_test_cases(requirements, model):

    # Extract ONLY Functional Requirements section
    f_match = re.search(
        r"Functional Requirements:(.*?)Non-Functional Requirements:",
        requirements,
        re.S | re.I
    )

    if not f_match:
        return []

    functional_text = f_match.group(1)

    # Extract each requirement
    req_list = re.findall(r"The system shall (.*)", functional_text)

    all_cases = []

    for req in req_list:

        prompt = f"""
Generate EXACTLY 2 test cases for this FUNCTIONAL requirement.

Requirement:
{req}

STRICT:
- One POSITIVE test case
- One NEGATIVE test case
- Use REALISTIC input values
- Output must be clear and specific
- DO NOT repeat generic words like "valid input"
- Test case must only be relevant to the user input

Format STRICTLY:
Requirement | Type | Input | Expected Output
"""

        output = run_ollama(prompt, model)

        for line in output.split("\n"):
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]

                if len(parts) == 4 and "Requirement" not in parts[0]:
                    all_cases.append(parts)

    return all_cases