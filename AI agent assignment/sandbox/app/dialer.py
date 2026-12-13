import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
CONFIG=Path(__file__).resolve().parents[1]/"config"/"compliance.json"
class ComplianceWindowError(Exception): pass
def place_outbound_call(agent_id, customer_phone, at=None):
    """Simulation only; never places a real call."""
    cfg=json.loads(CONFIG.read_text())["telecalling_policy"]
    now=(at or datetime.now(ZoneInfo("Asia/Kolkata"))).astimezone(ZoneInfo("Asia/Kolkata"))
    start=datetime.strptime(cfg["allowed_start_ist"],"%H:%M").time()
    end=datetime.strptime(cfg["allowed_end_ist"],"%H:%M").time()
    if cfg["strict_block_after_hours"] and not start<=now.time()<end:
        raise ComplianceWindowError(f"Blocked at {now:%H:%M} IST; demo window {cfg['allowed_start_ist']}-{cfg['allowed_end_ist']}")
    return {"status":"simulated_allowed","agent_id":agent_id,"customer_phone":customer_phone}
