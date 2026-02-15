
import sys
import os
sys.path.append(os.getcwd())
from pipeline.swarm.consultant.consultant import ConsultantAgent
from pipeline.swarm.memory.state import ArticleState

def test_syntax():
    print("Initializing ConsultantAgent...")
    try:
        agent = ConsultantAgent()
        print("✅ ConsultantAgent initialized.")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return

    print("Testing ArticleState structure...")
    state: ArticleState = {
        "topic": "Test Topic",
        "brief_id": "test_123",
        "sections": [],
        "topics_covered": ["Test Topic"],
        "canonical_facts": "{}",
        "errors": [],
        "metadata": {"intent": "Info", "voice": "Neutral"}
    }
    print("✅ State created.")
    
    # We won't run a full generation (costs money), just verify method signature existence
    import inspect
    sig = inspect.signature(agent.write_report_section)
    print(f"Method signature: {sig}")
    if 'state' in sig.parameters:
        print("✅ write_report_section accepts 'state'.")
    else:
        print("❌ write_report_section MISSING 'state' param.")

    # Check refine_content method
    if hasattr(agent, 'refine_content'):
        print("✅ refine_content method exists.")
    else:
        print("❌ refine_content method MISSING.")

if __name__ == "__main__":
    test_syntax()
