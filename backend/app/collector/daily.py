"""Run the TCB price collector once a day, forever. Used by the `collector` service in
docker-compose.yml. Logs failures and keeps going, so one bad day doesn't stop the job."""

import logging
import os
import time
from datetime import datetime, timedelta, timezone

from .run import main as run

DHAKA = timezone(timedelta(hours=6))
RUN_AT_HOUR = int(os.getenv("COLLECT_HOUR", "14"))  # TCB usually publishes by early afternoon
log = logging.getLogger("collector")


def seconds_until_next_run(now: datetime) -> float:
    target = now.replace(hour=RUN_AT_HOUR, minute=0, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds()


def forever():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    while True:
        wait = seconds_until_next_run(datetime.now(DHAKA))
        log.info("Next TCB collection in %.1f hours", wait / 3600)
        time.sleep(wait)
        try:
            run(["tcb"])
        except Exception:  # noqa: BLE001 - keep the loop alive; the error is logged
            log.exception("TCB collection failed")


if __name__ == "__main__":
    forever()
