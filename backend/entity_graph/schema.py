"""
ChronoGraph AI — Neo4j Schema
Initializes database constraints and indexes.
"""
from neo4j import GraphDatabase
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

def initialize_schema():
    """Sets up Neo4j constraints and indices."""
    driver = GraphDatabase.driver(
        settings.neo4j_uri, 
        auth=(settings.neo4j_user, settings.neo4j_password)
    )
    
    constraints = [
        # Entity Constraints
        "CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE",
        "CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE",
        
        # Document Constraints
        "CREATE CONSTRAINT doc_id IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE",
        
        # Community Constraints
        "CREATE CONSTRAINT community_id IF NOT EXISTS FOR (c:Community) REQUIRE c.id IS UNIQUE",
    ]
    
    indices = [
        "CREATE INDEX entity_type_index IF NOT EXISTS FOR (e:Entity) ON (e.type)",
        "CREATE INDEX rel_type_index IF NOT EXISTS FOR ()-[r:RELATED]-() ON (r.type)",
    ]
    
    try:
        with driver.session() as session:
            for cypher in constraints + indices:
                logger.info(f"Executing: {cypher}")
                session.run(cypher)
        logger.info("Neo4j schema initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize Neo4j schema: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    initialize_schema()
