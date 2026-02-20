import os
import json
import logging
from typing import Dict, Optional, Tuple
from pydantic import BaseModel

import chromadb
from chromadb.config import Settings
from swarm.shared.constants import PIPELINE_ROOT, SITE_ROOT

logging.basicConfig(level=logging.INFO, format='%(asctime)s - ImageGraph - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Paths
CHROMA_DB_DIR = os.path.join(PIPELINE_ROOT, "..", "chroma_db", "image_graph")
VAULT_DIR = os.path.join(SITE_ROOT, "assets", "images", "vault")
LEDGER_FILE = os.path.join(PIPELINE_ROOT, "data", "image_ledger.json")

class ImageNode(BaseModel):
    asset_id: str
    file_path: str
    alt_text: str
    semantic_description: str
    topics: list
    source: str
    usage_count: int
    used_in: list

class ImageKnowledgeGraph:
    def __init__(self):
        # Ensure directories exist
        os.makedirs(VAULT_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(LEDGER_FILE), exist_ok=True)
        os.makedirs(CHROMA_DB_DIR, exist_ok=True)

        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        self.collection = self.client.get_or_create_collection(
            name="image_vault",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Load JSON Ledger
        self.ledger = self._load_ledger()

    def _load_ledger(self) -> Dict[str, dict]:
        if os.path.exists(LEDGER_FILE):
            try:
                with open(LEDGER_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load ledger: {e}")
                return {}
        return {}

    def _save_ledger(self):
        try:
            with open(LEDGER_FILE, 'w') as f:
                json.dump(self.ledger, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save ledger: {e}")

    def register_image(self, node: ImageNode):
        """Registers a new image into the IKG (Graph and Ledger)."""
        logger.info(f"Registering new image node: {node.asset_id}")
        
        # Update Ledger
        self.ledger[node.asset_id] = node.dict()
        self._save_ledger()
        
        # Update ChromaDB (Embed the dense semantic description + topics)
        doc_text = f"{node.semantic_description}. Topics: {', '.join(node.topics)}"
        
        self.collection.upsert(
            ids=[node.asset_id],
            documents=[doc_text],
            metadatas=[{
                "file_path": node.file_path,
                "alt_text": node.alt_text,
                "source": node.source
            }]
        )
        logger.info(f"✅ Image {node.asset_id} embedded and stored in IKG.")

    def query_vault(self, text_context: str, threshold: float = 1.0, max_usage: int = 5) -> Optional[dict]:
        """
        Queries the vault for a highly relevant image based on paragraph text.
        Distance threshold in Chroma cosine is usually < 0.3 for a good match.
        """
        if self.collection.count() == 0:
            return None
            
        try:
            results = self.collection.query(
                query_texts=[text_context],
                n_results=3  # get top 3 to check usage limits
            )
            
            if not results['ids'] or not results['ids'][0]:
                return None
                
            for i in range(len(results['ids'][0])):
                asset_id = results['ids'][0][i]
                distance = results['distances'][0][i]
                
                # ChromaDB cosine distance: 0 is exact match, higher is worse.
                # A cosine distance of < 0.25 is very similar.
                if distance > threshold:
                    logger.info(f"Best match distance {distance} exceeded threshold {threshold}. No reuse.")
                    continue
                    
                node_data = self.ledger.get(asset_id)
                if not node_data:
                    continue
                    
                if node_data['usage_count'] < max_usage:
                    logger.info(f"🔄 IKG Match Found! Emitting {asset_id} (Distance: {distance:.3f}, Usage: {node_data['usage_count']}/{max_usage})")
                    return node_data
                    
            return None
        except Exception as e:
            logger.error(f"IKG Query failed: {e}")
            return None

    def increment_usage(self, asset_id: str, slug: str):
        """Updates the tracking metrics when an image is reused."""
        if asset_id in self.ledger:
            self.ledger[asset_id]['usage_count'] += 1
            if slug not in self.ledger[asset_id]['used_in']:
                self.ledger[asset_id]['used_in'].append(slug)
            self._save_ledger()
            logger.info(f"📈 Incremented usage for {asset_id} to {self.ledger[asset_id]['usage_count']}")

if __name__ == "__main__":
    ikg = ImageKnowledgeGraph()
    print(f"Total images in vault: {len(ikg.ledger)}")
