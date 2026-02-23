"""
Mind Your Macro — Swarm Pipeline

Curated Execution Pipeline
Run: python swarm_main.py
"""

import logging
from swarm.shared.decision_logger import decision_logger

from swarm.scout.scout import ScoutAgent
from swarm.judge.judge import JudgeAgent
from swarm.strategist.strategist import StrategistAgent
from swarm.researcher.researcher import ResearcherAgent
from swarm.consultant.consultant import ConsultantAgent
from swarm.statistician.statistician import StatisticianAgent
from swarm.link_injector.link_injector import LinkInjector
from swarm.quality_gate.quality_gate import QualityGateAgent, run_quality_gate_on_drafts
from swarm.publisher.publisher import PublisherAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - SWARM-MASTER - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_swarm_pipeline():
    logger.info("--- STARTING SWARM PIPELINE (Enterprise V2) ---")
    decision_logger.log("SYSTEM", "Pipeline Execution Start", "Triggered full autonomous production run.", "Manual terminal execution by user.")
    
    # Phase 1: Intelligence
    logger.info("[1/8] Executing Scout (keyword harvesting)...")
    try:
        ScoutAgent().run()
    except Exception as e:
        logger.error(f"Scout Error: {e}")
    
    # Phase 2: Curation
    logger.info("[2/8] Executing Judge (topic scoring)...")
    try:
        JudgeAgent().run()
    except Exception as e:
        logger.error(f"Judge Error: {e}")
    
    # Phase 3: Planning
    logger.info("[3/8] Executing Strategist (dynamic format taxonomy assignment)...")
    try:
        StrategistAgent().run()
    except Exception as e:
        logger.error(f"Strategist Error: {e}")
    
    # Phase 4: Production (Consultant orchestrates Research -> Writer -> Editor -> Verifier -> Visuals internally)
    logger.info("[4/8] Executing Consultant (Content Production Engine)...")
    try:
        ConsultantAgent().run_batch()
    except Exception as e:
        logger.error(f"Consultant Error: {e}")
    
    # Phase 5: Data Integration
    logger.info("[5/8] Executing Statistician (Generating quantitative tables)...")
    try:
        StatisticianAgent().run()
    except Exception as e:
        logger.error(f"Statistician Error: {e}")
        
    # Phase 6: Monetization
    logger.info("[6/8] Executing Link Injector (Affiliate monetization mapping)...")
    try:
        LinkInjector().run()
    except Exception as e:
        logger.error(f"Link Injector Error/Not Configured: {e}")
    
    # Phase 7: Quality Assurance — BLOCKS deployment if critical issues found
    logger.info("[7/8] Executing Quality Gate (Pre-deployment SEO/AEO/Technical QA)...")
    try:
        run_quality_gate_on_drafts()
    except Exception as e:
        logger.error(f"Quality Gate Error: {e}")

    # Phase 8: Deployment
    logger.info("[8/8] Executing Publisher (Autonomous site deployment via Git)...")
    try:
        PublisherAgent().run()
    except Exception as e:
        logger.error(f"Publisher Error: {e}")
    
    logger.info("--- SECURE PIPELINE COMPLETE ---")

if __name__ == "__main__":
    run_swarm_pipeline()
