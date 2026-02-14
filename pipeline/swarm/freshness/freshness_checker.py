
import os
import re
import yaml
import logging
from datetime import datetime, timedelta
from glob import glob

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.constants import POSTS_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - FreshnessChecker - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

STALE_THRESHOLD_DAYS = 90
CURRENT_YEAR = datetime.now().year

class FreshnessCheckerAgent:
    def __init__(self):
        self.report = []

    def parse_front_matter(self, content):
        match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
        if match:
            try:
                return yaml.safe_load(match.group(1))
            except yaml.YAMLError:
                return None
        return None

    def check_freshness(self):
        if not os.path.exists(POSTS_DIR):
            logger.warning(f"Posts directory not found: {POSTS_DIR}")
            return

        posts = glob(os.path.join(POSTS_DIR, "*.md"))
        logger.info(f"Scanning {len(posts)} posts for freshness...")

        for post_path in posts:
            filename = os.path.basename(post_path)
            with open(post_path, "r") as f:
                content = f.read()

            fm = self.parse_front_matter(content)
            if not fm:
                continue

            # Check Date
            date_val = fm.get('updated') or fm.get('date')
            if date_val:
                if isinstance(date_val, str):
                    date_val = datetime.strptime(date_val[:10], "%Y-%m-%d").date()
                elif isinstance(date_val, datetime):
                    date_val = date_val.date()
                
                age = (datetime.now().date() - date_val).days
                if age > STALE_THRESHOLD_DAYS:
                    self.report.append({
                        "file": filename,
                        "issue": f"STALE RECENTLY: {age} days old (Threshold: {STALE_THRESHOLD_DAYS})",
                        "action": "Update stats + date"
                    })

            # Check Stale Years in Text
            # If current year is 2026, flag "2024" and "2023"
            # (2025 might be okay as "last year", but let's flag it for review)
            stale_years = [str(y) for y in range(2020, CURRENT_YEAR - 1)] # 2020...2024
            for year in stale_years:
                if year in content:
                    self.report.append({
                        "file": filename,
                        "issue": f"OUTDATED YEAR: Found '{year}' in text",
                        "action": "Review for accuracy"
                    })

        self.save_report()

    def save_report(self):
        if not self.report:
            logger.info("✅ All posts are fresh!")
            return

        report_path = os.path.join(os.path.dirname(POSTS_DIR), "data/shared/freshness_report.md")
        with open(report_path, "w") as f:
            f.write(f"# Freshness Report ({datetime.now().strftime('%Y-%m-%d')})\n\n")
            f.write(f"Total Issues: {len(self.report)}\n\n")
            f.write("| File | Issue | Recommended Action |\n")
            f.write("|---|---|---|\n")
            for item in self.report:
                f.write(f"| {item['file']} | {item['issue']} | {item['action']} |\n")
        
        logger.info(f"⚠️ Found {len(self.report)} freshness issues. Saved to {report_path}")

if __name__ == "__main__":
    checker = FreshnessCheckerAgent()
    checker.check_freshness()
