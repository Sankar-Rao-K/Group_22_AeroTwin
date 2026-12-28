"""Local SQLite storage for user-submitted PINN metrics; not model verification."""
from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3

REQUIRED_METRICS = ("mae_K","rmse_K","max_abs_K","rel_l2_rise")
ALLOWED_CASES = {"rod_1d","rod_1d_day9","plate_partial_2d","plate_default_2d"}


def _number(value):
    try:
        return type(value) in (int,float) and math.isfinite(value)
    except OverflowError:
        return False


def validate_payload(payload):
    if not isinstance(payload,dict):
        raise ValueError("payload must be an object")
    metrics,history = payload.get("metrics"),payload.get("history")
    if not isinstance(metrics,dict) or not isinstance(history,list) or not 1<=len(history)<=10000:
        raise ValueError("metrics object and 1 to 10000 history records required")
    if metrics.get("case") not in ALLOWED_CASES:
        raise ValueError("unrecognized metrics.case")
    for key in REQUIRED_METRICS:
        if key=="rel_l2_rise" and key in metrics and metrics[key] is None:
            continue
        if not _number(metrics.get(key)) or metrics[key]<0:
            raise ValueError(f"metrics.{key} must be finite and nonnegative")
    for key,minval in (("seed",0),("adam_steps",1)):
        v=metrics.get(key)
        if type(v) is not int or v<minval:
            raise ValueError(f"metrics.{key} must be an integer >= {minval}")
    prior=-1
    for rec in history:
        if not isinstance(rec,dict) or type(rec.get("step")) is not int or rec["step"]<=prior:
            raise ValueError("history steps must be strictly increasing integers")
        if rec["step"]<1 or not _number(rec.get("total")) or rec["total"]<0:
            raise ValueError("history requires positive steps and finite nonnegative total loss")
        prior=rec["step"]
    # Reject non-finite extra values too and cap the stored JSON.
    try:
        serialized=json.dumps({"metrics":metrics,"history":history},allow_nan=False,separators=(",",":"))
    except (TypeError,ValueError,OverflowError) as exc:
        raise ValueError("payload must contain finite JSON data") from exc
    if len(serialized.encode())>2_000_000:
        raise ValueError("payload exceeds 2 MB")
    return serialized


def _summary(metrics):
    """Stable list contract; absent or malformed optional values become null."""
    aligned = metrics.get("aligned")
    if not isinstance(aligned, dict):
        aligned = {}
    def numeric(value):
        return value if _number(value) and value >= 0 else None
    return {
        "variant": metrics.get("variant") if isinstance(metrics.get("variant"), str) else None,
        "status": metrics.get("status") if isinstance(metrics.get("status"), str) else None,
        "seed": metrics.get("seed"),
        "adam_steps": metrics.get("adam_steps"),
        **{key: numeric(metrics.get(key)) for key in
           ("rmse_K", "mae_K", "max_abs_K", "warmed_rmse_K")},
        "aligned_away_rmse_K": numeric(aligned.get("away_rmse_K")),
        "aligned_near_max_abs_K": numeric(aligned.get("near_max_abs_K")),
    }


class RunStore:
    def __init__(self,path):
        self.path=Path(path)

    def connect(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        con=sqlite3.connect(self.path,timeout=5)
        con.row_factory=sqlite3.Row
        con.execute("""CREATE TABLE IF NOT EXISTS pinn_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            case_name TEXT NOT NULL,
            payload TEXT NOT NULL
        )""")
        return con

    def add(self,payload):
        serialized=validate_payload(payload)
        created=datetime.now(timezone.utc).isoformat()
        with closing(self.connect()) as con, con:
            cur=con.execute("INSERT INTO pinn_runs(created_at,case_name,payload) VALUES (?,?,?)",
                            (created,payload["metrics"]["case"],serialized))
            return int(cur.lastrowid)

    def get(self,run_id):
        with closing(self.connect()) as con:
            row=con.execute("SELECT * FROM pinn_runs WHERE id=?",(run_id,)).fetchone()
        if row is None:
            return None
        return {"id":row["id"],"created_at":row["created_at"],"case":row["case_name"],
                "provenance":"unverified_user_submission",**json.loads(row["payload"])}

    def list(self,limit,case=None):
        if case is not None and case not in ALLOWED_CASES:
            raise ValueError("unrecognized case filter")
        sql = "SELECT id,created_at,case_name,payload FROM pinn_runs"
        params = []
        if case is not None:
            sql += " WHERE case_name=?"
            params.append(case)
        sql += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        with closing(self.connect()) as con:
            rows=con.execute(sql,params).fetchall()
        return [{"id":r["id"],"created_at":r["created_at"],"case":r["case_name"],
                 "provenance":"unverified_user_submission",
                 "summary":_summary(json.loads(r["payload"])["metrics"])} for r in rows]
