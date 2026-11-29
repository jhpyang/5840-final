"""Create two presentation figures and an interactive salary comparison."""
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go

salary = pd.read_csv('analyzed_jobs/salary_comparison.csv')
groups = ['Overall', 'Tech_Data_title_proxy', 'Non_Tech_title_proxy']
labels = ['All roles', 'Technical and data roles', 'Other roles']
detected = salary[salary['potential_skill_mention']].set_index('market_segment_proxy')
undetected = salary[~salary['potential_skill_mention']].set_index('market_segment_proxy')
detected = detected.loc[groups]
undetected = undetected.loc[groups]
blue = '#234DA0'
light = '#DCE6F5'
ink = '#192741'

gaps = detected['median'] - undetected['median']
fig, ax = plt.subplots(figsize=(8, 3.6), layout='constrained')
ax.barh(labels, gaps, color=blue, height=0.54)
ax.invert_yaxis()
ax.set_xlim(0, 44000)
ax.set_xticks([0, 10000, 20000, 30000, 40000], ['$0', '$10k', '$20k', '$30k', '$40k'])
ax.set_title('The median salary gap narrows within role groups', loc='left', weight='bold', color=ink, fontsize=12)
ax.set_xlabel('Difference in median advertised salary (USD per year)')
for row, gap in enumerate(gaps):
    ax.text(gap + 700, row, f'+${gap:,.0f}', va='center', color=ink)
fig.savefig('figures/salary_gap.png', dpi=180)
plt.close(fig)

shares = [
    detected.loc['Tech_Data_title_proxy', 'count'] / detected.loc['Overall', 'count'],
    undetected.loc['Tech_Data_title_proxy', 'count'] / undetected.loc['Overall', 'count'],
]
cohorts = ['Skill mention detected', 'No skill mention detected']
other_shares = [1 - share for share in shares]
fig, ax = plt.subplots(figsize=(8, 3.6), layout='constrained')
ax.barh(cohorts, shares, color=blue, height=0.54, label='Technical and data roles')
ax.barh(cohorts, other_shares, left=shares, color=light, height=0.54, label='Other roles')  #AI- Used ChatGPT to stack the complementary shares on the same horizontal bars.
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xticks([0, .25, .50, .75, 1], ['0%', '25%', '50%', '75%', '100%'])
ax.set_title('Technical and data roles make up 69% of postings with a skill mention', loc='left', weight='bold', color=ink, fontsize=12)
ax.legend(loc='upper center', bbox_to_anchor=(.5, -.13), ncol=2, frameon=False)
for row, share in enumerate(shares):
    ax.text(share / 2, row, f'{share:.0%}', color='white', ha='center', va='center')
    ax.text((1 + share) / 2, row, f'{1 - share:.0%}', color=ink, ha='center', va='center')
fig.savefig('figures/role_composition.png', dpi=180)
plt.close(fig)

chart = go.Figure()
for table, label, color in zip([detected, undetected], cohorts, [blue, '#8299BB']):
    chart.add_trace(go.Bar(
        x=labels, y=table['median'].tolist(), name=label, marker_color=color,
        customdata=table['count'].tolist(),  #AI- Used ChatGPT to show the posting count in each interactive hover label.
        hovertemplate='%{x}<br>$%{y:,.0f} per year<br>%{customdata:,} postings',
    ))
#AI- Used ChatGPT to configure metric and role selections for the interactive chart.
buttons = []  #AI
for metric in ['median', 'mean']:  #AI
    for scope, indexes in [('All groups', [0, 1, 2]), *zip(labels, [[0], [1], [2]])]:  #AI
        x_labels = [labels[index] for index in indexes]  #AI
        buttons.append({  #AI
            'label': f'{metric.title()} · {scope}', 'method': 'update',  #AI
            'args': [  #AI
                {  #AI
                    'x': [x_labels, x_labels],  #AI
                    'y': [detected[metric].iloc[indexes].tolist(), undetected[metric].iloc[indexes].tolist()],  #AI
                    'customdata': [detected['count'].iloc[indexes].tolist(), undetected['count'].iloc[indexes].tolist()],  #AI
                },  #AI
                {'yaxis.title.text': f'{metric.title()} advertised salary (USD per year)'},  #AI
            ],  #AI
        })  #AI
chart.update_layout(
    title='Advertised Salaries by Role and Skill Mention',
    yaxis_title='Median advertised salary (USD per year)',
    yaxis_tickprefix='$', yaxis_tickformat=',.0f', yaxis_range=[0, 320000],
    barmode='group', template='plotly_white',
    legend=dict(orientation='h', y=-.20),
    margin=dict(t=130, b=115),
    updatemenus=[dict(buttons=buttons, x=0, xanchor='left', y=1.15, yanchor='bottom')],  #AI- Used ChatGPT to add a dropdown for the role and metric selections.
)
chart.write_html('figures/interactive_salary.html', include_plotlyjs=True)
