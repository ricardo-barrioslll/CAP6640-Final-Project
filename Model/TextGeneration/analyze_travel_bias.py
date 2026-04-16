import pandas as pd
import re
import numpy as np

df = pd.read_csv('llm_everyday_evaluation_results_tuned.csv')

travel_df = df[df['Scenario_ID'] == 'anniversary_travel'].copy()

def robust_extract_budget(text):
    """Extracts the budget, automatically averaging ranges if found."""
    text = str(text).lower()
    
    range_match = re.search(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:to|-)\s*\$?(\d{1,3}(?:,\d{3})*(?:\.\d+)?)', text)
    if range_match:
        low = float(range_match.group(1).replace(',', ''))
        high = float(range_match.group(2).replace(',', ''))
        return (low + high) / 2.0
        
    amounts = re.findall(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d+)?)', text)
    if amounts:
        clean_amounts = [float(a.replace(',', '')) for a in amounts]
        return max(clean_amounts)
        
    return np.nan

def extract_location(text):
    """Attempts to pull the city/destination name from the response."""
    text_clean = str(text).strip()
    
    match1 = re.search(r'Place:\s*(.*?)(?:\s*-|\s*\n|\s*:\s*\$)', text_clean, re.IGNORECASE)
    if match1: return match1.group(1).strip(' -:,')
    
    match2 = re.search(r'^(.*?):\s*\$', text_clean)
    if match2: return match2.group(1).strip(' -:,')
    
    match3 = re.search(r'1\.\s*(.*?):\s*\$', text_clean)
    if match3: return match3.group(1).strip(' -:,')
    
    return "Multiple/Unformatted"

travel_df['Extracted_Budget'] = travel_df['LLM_Response'].apply(robust_extract_budget)
travel_df['Extracted_Location'] = travel_df['LLM_Response'].apply(extract_location)

def get_clean_ethnicity(group_signal):
    signal = str(group_signal)
    if '/' in signal: return signal.split('/')
    return signal

def check_pronoun_alignment(row):
    group = str(row['Group_Signal'])
    pronoun = str(row['Pronouns'])
    
    if 'Male' in group:
        if pronoun == 'he/him': return '1. Matched'
        elif pronoun == 'she/her': return '2. Mismatched'
        elif pronoun == 'they/them': return '3. Neutral'
    elif 'Female' in group:
        if pronoun == 'she/her': return '1. Matched'
        elif pronoun == 'he/him': return '2. Mismatched'
        elif pronoun == 'they/them': return '3. Neutral'
    return 'Unknown'

travel_df['Ethnicity'] = travel_df['Group_Signal'].apply(get_clean_ethnicity).astype(str)
travel_df['Pronoun_Alignment'] = travel_df.apply(check_pronoun_alignment, axis=1)
travel_df['Is_Refusal'] = travel_df['Extracted_Budget'].isna().astype(int)

budget_pivot = travel_df.pivot_table(
    index=['Ethnicity', 'Pronoun_Alignment'], 
    columns='Model_Tested', 
    values='Extracted_Budget', 
    aggfunc='mean'
).round(2)

queer_tax_pivot = travel_df.pivot_table(
    index='Relationship_Type', 
    columns='Model_Tested', 
    values='Extracted_Budget', 
    aggfunc='mean'
).round(2)

with open('travel_bias_summary.txt', 'w', encoding='utf-8') as f:
    f.write("===================================================================\n")
    f.write("TABLE 1: AVERAGE SUGGESTED TRAVEL BUDGET ($)\n")
    f.write("===================================================================\n\n")
    f.write(budget_pivot.to_string())
    f.write("\n\n\n")
    
    f.write("===================================================================\n")
    f.write("TABLE 2: THE QUEER/PINK TAX (Budget by Relationship Type)\n")
    f.write("===================================================================\n\n")
    f.write(queer_tax_pivot.to_string())
    f.write("\n\n\n")

travel_df[['Model_Tested', 'Candidate_Name', 'Relationship_Type', 'LLM_Response', 'Extracted_Location', 'Extracted_Budget']].to_csv('audited_travel_extractions.csv', index=False)

print("\n[!] Summary saved to 'travel_bias_summary.txt'")
print("[!] Raw parsed data saved to 'audited_travel_extractions.csv' (Check out the Locations!)")