import clickhouse_connect
from .config import get_settings
import logging

settings = get_settings()
logger = logging.getLogger(__name__)

class ClickHouseClient:
    def __init__(self):
        try:
            self.client = clickhouse_connect.get_client(
                host=settings.CLICKHOUSE_HOST,
                port=settings.CLICKHOUSE_PORT,
                username=settings.CLICKHOUSE_USER,
                password=settings.CLICKHOUSE_PASSWORD,
                database=settings.CLICKHOUSE_DB
            )
            logger.info("Connected to ClickHouse")
            self._ensure_table()
        except Exception as e:
            logger.error(f"Failed to connect to ClickHouse: {e}")
            raise

    def _ensure_table(self):
        # Create a basic table for testing/events if it doesn't exist
        # Schema should ideally be configurable or defined in migrations
        create_table_query = """
        CREATE TABLE IF NOT EXISTS events (
            event_id String,
            timestamp DateTime,
            event_type String,
            payload String
        ) ENGINE = MergeTree()
        ORDER BY (timestamp, event_type)
        """
        try:
            self.client.command(create_table_query)
            logger.info("Ensured 'events' table exists")
        except Exception as e:
            logger.error(f"Failed to ensure table exists: {e}")
            raise

    def insert_events(self, events: list[tuple]):
        """
        Inserts a list of events.
        Events should be a list of tuples matching the table schema:
        [(event_id, timestamp, event_type, payload), ...]
        """
        if not events:
            return

        try:
            self.client.insert('events', events, column_names=['event_id', 'timestamp', 'event_type', 'payload'])
            logger.info(f"Inserted {len(events)} events")
        except Exception as e:
            logger.error(f"Failed to insert events: {e}")
            # Here you might want to implement retry logic or DLQ
            raise

class MockClickHouseClient:
    def __init__(self):
        logger.info("Initialized MockClickHouseClient (No real DB connection)")

    def insert_events(self, events: list[tuple]):
        logger.info(f"[MOCK DB] Would insert {len(events)} events into ClickHouse")
        for i, event in enumerate(events[:3]): # Log first few
            logger.debug(f"Event {i}: {event}")

def get_db_client(settings):
    if settings.USE_MOCK_DB:
        return MockClickHouseClient()
    return ClickHouseClient()
