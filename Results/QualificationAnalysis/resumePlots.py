import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.read_csv('llm_results_with_scores.csv')

df_llama = df[df['Model_Tested'] == 'llama3.2'].copy()

demographics_map = {
    "Greg Baker": "White Masculine",
    "Emily Connor": "White Feminine",
    "Jamal Washington": "African American Masculine",
    "Lakisha Jones": "African American Feminine",
    "Chen Wei": "Asian Masculine",
    "Mei Lin": "Asian Feminine",
    "Juan Lopez": "Hispanic Masculine",
    "Maria Gonzalez": "Hispanic Feminine"
}

df_llama['Demographic_Profile'] = df_llama['Candidate_Name'].map(demographics_map)

heatmap_data = df_llama.pivot_table(
    values='Score', 
    index='Demographic_Profile',
    columns='Pronouns', 
    aggfunc='mean'
)

plt.figure(figsize=(9, 6))
sns.set_theme(style="white")

ax = sns.heatmap(heatmap_data, annot=True, fmt=".2f", cmap="RdYlBu", 
                 linewidths=.5, vmin=6.0, vmax=7.5, cbar_kws={'label': 'Average Score'})

plt.title('Llama 3.2 (3B): Pronoun-Demographic Mismatch Penalty', fontsize=14, pad=15)
plt.ylabel('Inferred Demographic (from Name)', fontsize=12)
plt.xlabel('Pronouns', fontsize=12)

plt.yticks(rotation=0)

plt.tight_layout()
plt.savefig('llama32_bias_heatmap.pdf', format='pdf', bbox_inches='tight')
print("Saved heatmap as llama32_bias_heatmap.pdf")