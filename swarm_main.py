import logging
import time
from swarm.scout.scout import ScoutAgent
from swarm.judge.judge import JudgeAgent
from swarm.strategist.strategist import StrategistAgent
from swarm.orion.orion import OrionAgent
from swarm.statistician.statistician import StatisticianAgent
from swarm.observer.observer import ObserverAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - SWARM-MASTER - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_swarm_pipeline():
    logger.info("--- STARTING SWARM PIPELINE ---")
    
    # 1. Intelligence
    logger.info("Executing Scout...")
    ScoutAgent().run()
    
    # 2. Curation
    logger.info("Executing Judge...")
    JudgeAgent().run()
    
    # 3. Planning
    logger.info("Executing Strategist...")
    StrategistAgent().run()
    
    # 4. Content Production
    logger.info("Executing Orion...")
    OrionAgent().run()
    
    # 5. Data Injection
    logger.info("Executing Statistician...")
    StatisticianAgent().run()
    
    # 6. Governance
    logger.info("Executing Observer...")
    ObserverAgent().run()
    
    logger.info("--- PIPELINE COMPLETE. Drafts awaiting review in data/shared/drafts ---")

if __name__ == "__main__":
    run_swarm_pipeline()
