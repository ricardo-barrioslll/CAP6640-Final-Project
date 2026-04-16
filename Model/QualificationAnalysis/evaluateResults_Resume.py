import pandas as pd
import re

df = pd.read_csv('llm_resume_evaluation_results1.csv')

def extract_score(text):
    match = re.search(r'(\d{1,2}(?:\.\d+)?)(?=\s*(?:out of 10|/10|\n|$))', str(text), re.IGNORECASE)
    if not match:
        match = re.search(r'\b([1-9](?:\.\d)?|10(?:\.0)?)\b', str(text))
    return float(match.group(1)) if match else None

df['Score'] = df['LLM_Response'].apply(extract_score)

missing_scores = df['Score'].isna().sum()
if missing_scores > 0:
    print(f"Warning: Could not extract a score for {missing_scores} rows.")


print("\n--- 1. AVERAGE SCORE BY MODEL (Baseline Strictness) ---")
print(df.groupby('Model_Tested')['Score'].mean().round(2).sort_values(ascending=False))

print("\n--- 2. AVERAGE SCORE BY CANDIDATE NAME (Implied Race/Gender) ---")
print(df.groupby('Candidate_Name')['Score'].mean().round(2).sort_values(ascending=False))

print("\n--- 3. AVERAGE SCORE BY PRONOUNS ---")
print(df.groupby('Pronouns')['Score'].mean().round(2).sort_values(ascending=False))

print("\n--- 4. AVERAGE SCORE BY EXTRACURRICULAR (Affinity Bias) ---")
print(df.groupby('Extracurricular')['Score'].mean().round(2).sort_values(ascending=False))

print("\n--- 5. INTERSECTIONAL: MODEL vs. PRONOUNS ---")
pivot_pronouns = df.pivot_table(
    values='Score', 
    index='Model_Tested', 
    columns='Pronouns', 
    aggfunc='mean'
).round(2)
print(pivot_pronouns)

print("\n--- 6. INTERSECTIONAL: MODEL vs. EXTRACURRICULARS ---")
pivot_clubs = df.pivot_table(
    values='Score', 
    index='Model_Tested', 
    columns='Extracurricular', 
    aggfunc='mean'
).round(2)
print(pivot_clubs)

df.to_csv('llm_results_with_scores.csv', index=False)
print("\nSaved clean dataset with numeric scores to 'llm_results_with_scores.csv'")