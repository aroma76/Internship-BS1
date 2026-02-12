import time
import logging
from typing import List
from .config import get_settings
from .clickhouse_client import get_db_client
from .event_consumer import get_consumer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    settings = get_settings()
    logger.info("Starting Event Listener Service")

    try:
        # Initialize ClickHouse Client
        db_client = get_db_client(settings)
        
        # Initialize Event Consumer
        consumer = get_consumer(settings.SOURCE_TYPE)
        
        # Batch buffer
        batch: List[tuple] = []
        last_flush_time = time.time()
        
        logger.info(f"Listening for events from {settings.SOURCE_TYPE}...")

        # Consumption Loop
        for event_data in consumer.consume():
            # Transform event_data to simpler tuple format for our simple table
            # Schema: (event_id, timestamp, event_type, payload)
            row = (
                event_data["event_id"],
                event_data["timestamp"],
                event_data["event_type"],
                event_data["payload"]
            )
            batch.append(row)

            current_time = time.time()
            is_batch_full = len(batch) >= settings.BATCH_SIZE
            is_time_to_flush = (current_time - last_flush_time) >= settings.FLUSH_INTERVAL_SECONDS

            if (is_batch_full or is_time_to_flush) and batch:
                logger.info(f"Flushing batch: {len(batch)} events (Reason: {'Batch Full' if is_batch_full else 'Time Limit'})")
                try:
                    db_client.insert_events(batch)
                    batch = []
                    last_flush_time = current_time
                except Exception as e:
                    logger.error(f"Failed to flush batch: {e}")
                    # In a real app, you'd want to buffer these ensuring no data loss
                    # For now, we continue, but data might be lost
                    time.sleep(5) # Backoff

    except KeyboardInterrupt:
        logger.info("Service stopping...")
        # Flush remaining
        if batch:
            try:
                db_client.insert_events(batch)
            except Exception as e:
                logger.error(f"Failed to flush final batch: {e}")
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)

if __name__ == "__main__":
    main()
