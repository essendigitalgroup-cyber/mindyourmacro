import os
import csv
import logging
from datetime import datetime

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from swarm.diplomat.diplomat import DiplomatAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - PROSPECTING - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../data/prospects")
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def run_mission():
    diplomat = DiplomatAgent()
    niche = "macroeconomics gold investing blog roundup"
    logger.info(f"Starting prospecting mission for niche: {niche}")
    
    prospects = diplomat.find_prospects(niche)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"macro_prospects_{timestamp}.csv"
    csv_path = os.path.join(OUTPUT_DIR, csv_filename)
    
    with open(csv_path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "URL", "Content", "Contact Email/Info"])
        
        for p in prospects:
            logger.info(f"Analyzing {p['url']}...")
            contact = diplomat.find_contact_email(p['url'])
            writer.writerow([p['title'], p['url'], p['content'], contact])
            
    logger.info(f"Mission complete. CSV saved to: {csv_path}")
    print(f"\nPROSPECTING MISSION SUCCESS\nFile: {csv_path}")

if __name__ == "__main__":
    run_mission()
