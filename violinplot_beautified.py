
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Read CSV data
df = pd.read_csv("output_grqc.csv", encoding='latin-1')

# Melt to long format for Seaborn
melted_df = pd.melt(df, id_vars=['ID'], value_vars=['NSGA2', 'VC', 'VM', 'EVEA'],
                    var_name='Algorithms', value_name='Seednum')

# Set Seaborn style and context
sns.set(style="whitegrid", context="paper", font_scale=1.2)

# Create figure
plt.figure(figsize=(8, 4.5))  # suitable for single-column in papers

# Plot violin with box and mean line
sns.violinplot(x="Algorithms", y="Seednum", data=melted_df,
               palette="Set2", inner="box", linewidth=1.2, width=0.7)

# Beautify labels and layout
plt.title('Seed Set Size Distribution Across Algorithms', fontsize=14, weight='bold')
plt.xlabel('')
plt.ylabel('Seed Set Size', fontsize=12)
plt.xticks(fontsize=11)
plt.yticks(fontsize=11)
plt.grid(axis='y', linestyle='--', alpha=0.4)

# Save high-quality figure
plt.tight_layout()
plt.savefig("violin_plot_beautified.png", dpi=300)
plt.show()
