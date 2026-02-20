import os
import time
from datetime import datetime
from swarm.shared.constants import PIPELINE_ROOT

class DecisionLogger:
    """
    Centralized markdown logger for all AI Agent decisions throughout the pipeline.
    """
    _instance = None
    _log_file = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DecisionLogger, cls).__new__(cls)
            cls._initialize()
        return cls._instance

    @classmethod
    def _initialize(cls):
        reports_dir = os.path.join(PIPELINE_ROOT, "reports", "decision_logs")
        os.makedirs(reports_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        cls._log_file = os.path.join(reports_dir, f"production_decisions_{timestamp}.md")
        
        with open(cls._log_file, "w") as f:
            f.write(f"# 🧠 AI Swarm Decision Log\n")
            f.write(f"**Run Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")

    def log(self, agent_name: str, action: str, decision: str, rationale: str = ""):
        """
        Appends a decision log entry to the markdown file.
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"### 🤖 [{timestamp}] {agent_name}: {action}\n"
        entry += f"- **Decision:** {decision}\n"
        if rationale:
            entry += f"- **Rationale:** {rationale}\n"
        entry += "\n"
        
        with open(self._log_file, "a") as f:
            f.write(entry)
            
        print(f"📝 Logged decision for {agent_name}: {action}")

# Global instance for easy import
decision_logger = DecisionLogger()
