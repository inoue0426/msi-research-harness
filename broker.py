"""Trusted host-side broker for one independently reviewed remote script.
Run outside the agent container. Configuration and ledger must be private to operator.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sqlite3
from pathlib import Path

def checked(cfg, req):
    if cfg.get("enabled") is not True:
        raise ValueError("broker disabled")
    for k in ("ssh_alias", "partition", "account"):
        if not re.fullmatch(r"[A-Za-z0-9_.][A-Za-z0-9_.-]*", cfg[k]) or cfg[k].startswith("SET_"):
            raise ValueError("invalid " + k)
    if not re.fullmatch(r"/[A-Za-z0-9_./-]+", cfg["remote_script"]) or ".." in cfg["remote_script"].split("/") or "/ABSOLUTE/" in cfg["remote_script"]:
        raise ValueError("invalid script")
    if set(req) != {"minutes", "gpus", "cpus", "memory_gb"}:
        raise ValueError("invalid request fields")
    for k, lo, cap in (("minutes",1,"max_minutes"),("gpus",0,"max_gpus"),("cpus",1,"max_cpus"),("memory_gb",1,"max_memory_gb")):
        if type(req[k]) is not int or not lo <= req[k] <= cfg[cap]:
            raise ValueError("invalid " + k)
    return req

def ssh(cfg, args):
    return subprocess.run(["ssh","-oBatchMode=yes","-oForwardAgent=no","-oConnectTimeout=15","--",cfg["ssh_alias"],*args],check=True,capture_output=True,text=True,timeout=60).stdout.strip()

def submit(cfg, req, db):
    checked(cfg, req)
    key = hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()
    db.execute("BEGIN IMMEDIATE")
    if db.execute("SELECT 1 FROM jobs WHERE key=?", (key,)).fetchone():
        db.rollback()
        raise ValueError("duplicate request; reconcile ledger manually")
    if db.execute("SELECT count(*) FROM jobs").fetchone()[0] >= cfg["max_submissions"]:
        db.rollback()
        raise ValueError("submission budget exhausted")
    db.execute("INSERT INTO jobs VALUES (?,?)",(key,"pending"))
    db.commit() # reserve before SSH; uncertain failures are never retried automatically
    args=["sbatch","--parsable","--export=NONE","--partition="+cfg["partition"],"--account="+cfg["account"],"--time="+str(req["minutes"]),"--cpus-per-task="+str(req["cpus"]),"--mem="+str(req["memory_gb"])+"G"]
    if req["gpus"]:
        args.append("--gres=gpu:"+str(req["gpus"]))
    result=ssh(cfg,args+[cfg["remote_script"]])
    if not re.fullmatch(r"[0-9]+(?:;[A-Za-z0-9_.-]+)?",result):
        raise ValueError("unexpected submission output; reconcile manually")
    job=result.split(";")[0]
    db.execute("UPDATE jobs SET job=? WHERE key=?",(job,key))
    db.commit()
    return job

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("ledger",type=Path)
    p.add_argument("operation",choices=["submit","status"])
    p.add_argument("request")
    a=p.parse_args()
    cfg=json.loads(a.config.read_text())
    if cfg.get("enabled") is not True:
        p.error("broker disabled")
    with sqlite3.connect(a.ledger) as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (key TEXT PRIMARY KEY, job TEXT NOT NULL)")
        if a.operation=="submit":
            print(submit(cfg,json.loads(Path(a.request).read_text()),db))
        else:
            if not re.fullmatch(r"[0-9]+",a.request) or not db.execute("SELECT 1 FROM jobs WHERE job=?",(a.request,)).fetchone():
                p.error("unknown broker job")
            print(ssh(cfg,["squeue","-h","-j",a.request,"-o","%i,%T,%M"]))

if __name__=="__main__":
    main()
