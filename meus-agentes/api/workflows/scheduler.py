"""Scheduler — APScheduler integration for scheduled workflows."""

import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler

logger = logging.getLogger(__name__)

class WorkflowScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self._jobs = {}

    def start(self):
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("[Scheduler] Started APScheduler for Workflows.")
            
            # Phase 5 hardcoded daily backup trigger (02:00 AM)
            try:
                 from api.routers.settings import manual_backup
                 import inspect
                 
                 async def _run_backup():
                      logger.info("[Scheduler] Auto triggered daily DB Backup.")
                      await manual_backup()

                 self.scheduler.add_job(_run_backup, "cron", hour=2, minute=0, id="daily_backup", replace_existing=True)
                 logger.info("[Scheduler] Registered Daily Backup Routine (02:00 AM)")
            except Exception as e:
                 logger.error(f"[Scheduler] Failed to register daily backup: {e}")

    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("[Scheduler] Stopped APScheduler.")

    def schedule(self, run_id: str, cron_expr: str, func, *args):
        # Using crontab format simplier passing to from_crontab generator
        from apscheduler.triggers.cron import CronTrigger
        try:
            trigger = CronTrigger.from_crontab(cron_expr)
            job = self.scheduler.add_job(func, trigger=trigger, args=args, id=run_id, replace_existing=True)
            self._jobs[run_id] = job
            logger.info(f"[Scheduler] Subscribed {run_id} to cron {cron_expr}")
        except Exception as exc:
            logger.error(f"Failed to schedule job {run_id}: {exc}")

    def unschedule(self, run_id: str):
        if run_id in self._jobs:
            self.scheduler.remove_job(run_id)
            del self._jobs[run_id]
            logger.info(f"[Scheduler] Removed {run_id}")

            
# Singleton
workflow_scheduler = WorkflowScheduler()
