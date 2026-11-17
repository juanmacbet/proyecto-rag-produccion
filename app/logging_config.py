import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s"
)

logger = logging.getLogger("rag-api")


def log_event(event, **details):
    log_data = {
        "event": event,
        **details
    }

    logger.info(json.dumps(log_data, ensure_ascii=False))