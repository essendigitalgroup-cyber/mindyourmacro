"""
Mind Your Macro — Swarm Pipeline

Full 11-agent pipeline (Sniper disabled).
Run: python swarm_main.py
"""

import logging
import time
from swarm.scout.scout import ScoutAgent
from swarm.judge.judge import JudgeAgent
from swarm.strategist.strategist import StrategistAgent
from swarm.researcher.researcher import ResearcherAgent
from swarm.consultant.consultant import ConsultantAgent
from swarm.statistician.statistician import StatisticianAgent
from swarm.inspector.inspector import InspectorAgent
from swarm.encoder.encoder import EncoderAgent
from swarm.publisher.publisher import PublisherAgent
from swarm.observer.observer import ObserverAgent
from swarm.diplomat.diplomat import DiplomatAgent
from swarm.closer.closer import CloserAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - SWARM-MASTER - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_swarm_pipeline():
    logger.info("--- STARTING SWARM PIPELINE (11 agents) ---")
    
    # Phase 1: Intelligence
    logger.info("[1/11] Executing Scout (keyword harvesting)...")
    ScoutAgent().run()
    
    # Phase 2: Curation
    logger.info("[2/11] Executing Judge (topic scoring)...")
    JudgeAgent().run()
    
    # Phase 3: Planning
    logger.info("[3/11] Executing Strategist (brief generation)...")
    StrategistAgent().run()
    
    # Phase 4: Research
    logger.info("[4/11] Executing Researcher (product deep-dive)...")
    ResearcherAgent().run()

    # Phase 5: Context Injection
    logger.info("[5/12] Executing Context Injector (live market data)...")
    from swarm.context_injector.context_injector import ContextInjector
    ContextInjector().run()

    # Phase 5b: News Aggregation
    logger.info("[5b/12] Executing NewsAggregator (RSS headlines)...")
    from swarm.news_aggregator.news_aggregator import NewsAggregatorAgent
    NewsAggregatorAgent().run()
    
    # Phase 5: Content Production
    logger.info("[5/11] Executing Consultant (V2 Article Production)...")
    ConsultantAgent().run_batch()
    
    # Phase 6: Data Injection
    logger.info("[6/11] Executing Statistician (table generation)...")
    StatisticianAgent().run()
    
    # Phase 7: Quality Gate
    logger.info("[7/11] Executing Inspector (metadata validation + FAQPage schema)...")
    InspectorAgent().run()
    
    # Phase 8: Machine Encoding
    logger.info("[8/11] Executing Encoder (agent views)...")
    EncoderAgent().run()

    # Phase 8b: Affiliate Link Injection
    logger.info("[8b/11] Executing LinkInjector (monetization)...")
    from swarm.link_injector.link_injector import LinkInjector
    LinkInjector().run()
    
    # Phase 9: Publishing
    logger.info("[9/11] Executing Publisher (deploy to _posts + git push)...")
    PublisherAgent().run()
    
    # Phase 10: Outreach
    logger.info("[10/11] Executing Diplomat (backlink prospecting)...")
    DiplomatAgent().run()
    
    # Phase 11: Growth
    logger.info("[11/11] Executing Closer (funnel monitoring)...")
    CloserAgent().run()
    
    # Post-Pipeline: Governance
    logger.info("[POST] Executing Observer (status report)...")
    ObserverAgent().run()
    
    logger.info("--- PIPELINE COMPLETE ---")

if __name__ == "__main__":
    run_swarm_pipeline()
