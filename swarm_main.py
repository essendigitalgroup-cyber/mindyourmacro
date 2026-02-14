"""
Mind Your Macro — Swarm Pipeline

Full 10-agent pipeline (Sniper disabled).
Run: python swarm_main.py
"""

import logging
import time
from swarm.scout.scout import ScoutAgent
from swarm.judge.judge import JudgeAgent
from swarm.strategist.strategist import StrategistAgent
from swarm.researcher.researcher import ResearcherAgent
from swarm.orion.orion import OrionAgent
from swarm.statistician.statistician import StatisticianAgent
from swarm.encoder.encoder import EncoderAgent
from swarm.publisher.publisher import PublisherAgent
from swarm.observer.observer import ObserverAgent
from swarm.diplomat.diplomat import DiplomatAgent
from swarm.closer.closer import CloserAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - SWARM-MASTER - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_swarm_pipeline():
    logger.info("--- STARTING SWARM PIPELINE (10 agents) ---")
    
    # Phase 1: Intelligence
    logger.info("[1/10] Executing Scout (keyword harvesting)...")
    ScoutAgent().run()
    
    # Phase 2: Curation
    logger.info("[2/10] Executing Judge (topic scoring)...")
    JudgeAgent().run()
    
    # Phase 3: Planning
    logger.info("[3/10] Executing Strategist (brief generation)...")
    StrategistAgent().run()
    
    # Phase 4: Research
    logger.info("[4/10] Executing Researcher (product deep-dive)...")
    ResearcherAgent().run()
    
    # Phase 5: Content Production
    logger.info("[5/10] Executing Orion (draft writing)...")
    OrionAgent().run()
    
    # Phase 6: Data Injection
    logger.info("[6/10] Executing Statistician (table generation)...")
    StatisticianAgent().run()
    
    # Phase 7: Machine Encoding
    logger.info("[7/10] Executing Encoder (agent views)...")
    EncoderAgent().run()
    
    # Phase 8: Publishing
    logger.info("[8/10] Executing Publisher (deploy to _posts + git push)...")
    PublisherAgent().run()
    
    # Phase 9: Outreach
    logger.info("[9/10] Executing Diplomat (backlink prospecting)...")
    DiplomatAgent().run()
    
    # Phase 10: Growth
    logger.info("[10/10] Executing Closer (funnel monitoring)...")
    CloserAgent().run()
    
    # Post-Pipeline: Governance
    logger.info("[POST] Executing Observer (status report)...")
    ObserverAgent().run()
    
    logger.info("--- PIPELINE COMPLETE ---")

if __name__ == "__main__":
    run_swarm_pipeline()
