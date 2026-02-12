from abc import ABC, abstractmethod
import time
import random
import uuid
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class EventConsumer(ABC):
    @abstractmethod
    def consume(self):
        """Yields batches of events or single events"""
        pass

class MockEventConsumer(EventConsumer):
    def __init__(self):
        logger.info("Initialized MockEventConsumer")

    def consume(self):
        """
        Simulates consuming events.
        Yields a single event dict.
        """
        while True:
            # Simulate network latency/arrival rate
            time.sleep(random.uniform(0.1, 0.5))
            
            event = {
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.now(),
                "event_type": random.choice(["click", "view", "purchase", "login"]),
                "payload": json.dumps({"user_id": random.randint(1, 1000), "meta": "test_data"})
            }
            yield event

def get_consumer(source_type: str):
    if source_type.lower() == "mock":
        return MockEventConsumer()
    # Add other consumers here (SQS, Kafka, etc.)
    raise ValueError(f"Unknown source type: {source_type}")
