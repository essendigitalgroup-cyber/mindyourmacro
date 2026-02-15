"""
Complete sections 3-6 of The Ultimate Silver Stacking Guide for 2026
"""
import sys
import os
import json
sys.path.insert(0, os.getcwd())
from dotenv import load_dotenv
load_dotenv()

from swarm.researcher.researcher import ResearcherAgent
from swarm.consultant.consultant import ConsultantAgent

# The outline sections
outline = {
    'sections': [
        {
            'title': 'Macroeconomic Trends Impacting Silver Stacking (2026-2035)',
            'description': 'Analyze key macroeconomic factors influencing silver price and investment appeal.'
        },
        {
            'title': 'Silver Supply and Demand Dynamics: A Deep Dive',
            'description': 'Provide a comprehensive analysis of the silver supply chain.'
        },
        {
            'title': 'Key Drivers Fueling Silver Stacking in 2026 and Beyond',
            'description': 'Identify and analyze the primary drivers behind the increasing interest in silver stacking. This includes the growing awareness of silver as a store of value, concerns about fiat currency devaluation, the potential for a financial crisis, and the increasing popularity of precious metals as an alternative investment. Evaluate the impact of social media, online communities, and financial influencers on promoting silver stacking. Assess the role of technological advancements in making silver stacking more accessible and convenient for individual investors.'
        },
        {
            'title': 'Regulatory Landscape and Taxation of Silver Investments',
            'description': 'Examine the regulatory environment surrounding silver investments, including bullion sales taxes, reporting requirements for large transactions, and potential regulations on silver mining and recycling. Analyze the tax implications of silver ownership, including capital gains taxes on profits from selling silver and potential VAT or sales taxes on bullion purchases. Compare and contrast the regulatory frameworks in different countries and regions, highlighting any potential advantages or disadvantages for silver stackers. Discuss the impact of anti-money laundering regulations on silver transactions and the importance of compliance for bullion dealers and investors.'
        },
        {
            'title': 'Competitive Landscape: Bullion Dealers, Refineries, and Storage Providers',
            'description': 'Identify and profile the major players in the silver market, including bullion dealers (online and physical), silver refineries, and secure storage providers. Analyze their market share, pricing strategies, product offerings, and customer service. Evaluate the competitive advantages of different companies, such as reputation, security, storage fees, and access to diverse silver products. Assess the impact of competition on silver prices and the availability of silver products for stackers. Consider the role of smaller niche players in catering to specific segments of the silver stacking market.'
        },
        {
            'title': 'Silver Price Forecast and Stacking Strategies (2026-2035)',
            'description': 'Develop a price forecast for silver over the next decade (2026-2035), considering various factors such as supply and demand dynamics, macroeconomic trends, and geopolitical risks. Present different scenarios (bullish, base case, bearish) and their associated probabilities. Provide actionable stacking strategies for different investor profiles based on risk tolerance, investment goals, and available capital. This includes recommendations on the types of silver to stack (bullion, coins, rounds), the timing of purchases (dollar-cost averaging vs lump-sum investments), and the allocation of silver within a diversified portfolio. Discuss strategies for securely storing silver and managing the risks associated with silver ownership.'
        }
    ]
}

# We already have sections 1 and 2, so we need to write 3-6
topic = 'The Ultimate Silver Stacking Guide for 2026'
researcher = ResearcherAgent()
consultant = ConsultantAgent()

sections_to_write = outline['sections'][2:6]  # Sections 3, 4, 5, 6
written = []

for i, section in enumerate(sections_to_write, start=3):
    print(f'\n=== SECTION {i}: {section["title"]} ===')
    
    # Research this specific section
    print(f'  → Researching...')
    section_context = researcher.research_section(topic, section['title'])
    print(f'  → Research complete: {len(section_context)} chars')
    
    # Write the section
    print(f'  → Writing section...')
    content = consultant.write_report_section(topic, section, section_context)
    print(f'  → Section complete: {len(content)} chars')
    
    written.append({
        'number': i,
        'title': section['title'],
        'content': content
    })

# Save to JSON for pickup
output = {'sections': written}
with open('sections_3_to_6.json', 'w') as f:
    json.dump(output, f, indent=2)

print(f'\n✅ ALL 4 SECTIONS WRITTEN')
print(f'📊 Sections saved to: sections_3_to_6.json')
