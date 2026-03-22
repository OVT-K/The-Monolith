# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 2 (Alert Engine)
import asyncio
import logging
from datetime import datetime, timezone, timedelta

from config.settings import settings
from api.services.db import get_workspace_db
from api.services.notification_service import notification_service

logger = logging.getLogger(__name__)

class AlertEngine:
    """
    Checks integration_logs periodically for anomalies and dispatches alerts.
    Operates continuously on the Event Loop background.
    """
    
    def __init__(self, check_interval_seconds: int = 60):
        self.check_interval = check_interval_seconds
        self._running = False
        
    async def start(self):
        self._running = True
        logger.info("[AlertEngine] Started background monitoring.")
        while self._running:
            try:
                await self._check_rules()
            except Exception as e:
                logger.error(f"[AlertEngine] Rule evaluation failed: {e}")
            await asyncio.sleep(self.check_interval)
            
    def stop(self):
        self._running = False
        logger.info("[AlertEngine] Stopping.")
        
    async def _check_rules(self):
        db = await get_workspace_db()
        try:
            # Rule 1: Consecutive Errors
            # Get latest 3 logs for each integration
            cursor = await db.execute("SELECT DISTINCT integration FROM integration_logs")
            integrations = [row["integration"] for row in await cursor.fetchall()]
            
            for integ in integrations:
                cur = await db.execute(
                    "SELECT status_code FROM integration_logs WHERE integration = ? ORDER BY id DESC LIMIT 3",
                    (integ,)
                )
                logs = [row["status_code"] for row in await cur.fetchall()]
                
                if len(logs) == 3 and all(status >= 400 for status in logs):
                    await self._trigger_alert(
                        db, integ, 
                        "consecutive_errors", 
                        f"A integração {integ} falhou 3 vezes consecutivas nas últimas requisições."
                    )
            
            # Rule 2: High Latency average over last 5 minutes (for demo, latest logs usually)
            # Find avg latency of last 5 min per integration
            for integ in integrations:
                cur = await db.execute(
                    "SELECT AVG(latency_ms) as avg_lat, COUNT(*) as c FROM integration_logs WHERE integration = ? AND created_at > datetime('now', '-5 minutes')",
                    (integ,)
                )
                row = await cur.fetchone()
                if row and row["c"] > 0 and row["avg_lat"] > 5000: # Exemplo: 5 segundos threshold
                    await self._trigger_alert(
                        db, integ, 
                        "high_latency", 
                        f"Alta latência detectada para {integ}: {int(row['avg_lat'])}ms em média."
                    )
        finally:
            await db.close()

    async def _trigger_alert(self, db, integration: str, rule: str, message: str):
        # Prevent spamming the same active alert. 
        # Check if an alert for this rule/integration is already active recorded less than 1 hour ago
        cursor = await db.execute(
            "SELECT id FROM integration_alerts WHERE integration = ? AND rule_name = ? AND status = 'active' AND created_at > datetime('now', '-1 hour')",
            (integration, rule)
        )
        if await cursor.fetchone():
            return # Already alerted recently
            
        logger.warning(f"[AlertEngine TRIGGER] {integration} | {rule}: {message}")
        
        # 1. Save to DB
        await db.execute(
            "INSERT INTO integration_alerts (integration, rule_name, message) VALUES (?, ?, ?)",
            (integration, rule, message)
        )
        await db.commit()
        
        # 2. Write Markdown to vault/integrations/incidents
        vault_dir = settings.VAULT_PATH / "integrations" / "incidents"
        vault_dir.mkdir(parents=True, exist_ok=True)
        date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        with open(vault_dir / f"{integration}-{rule}-{date_str}.md", "w", encoding="utf-8") as f:
            f.write(f"# Incidente: {integration} - {rule}\n\n{message}\nData: {date_str}\n")
        
        # 3. Create platform notification (Assuming admin user or all platform managers, we fallback to ID=1 for admin)
        await notification_service.create(
            user_id="1", 
            type_="alert",
            title=f"⚠️ {integration}: Alerta de API",
            body=message
        )

alert_engine = AlertEngine()
