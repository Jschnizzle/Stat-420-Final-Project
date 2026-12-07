"""
Resume the MIMIC-IV v3.1 download in parallel.

1. Stop the running download with Ctrl-C (partial files are kept).
2. Run:  python download_mimic_parallel.py
         python download_mimic_parallel.py --dry-run   (preview each group)

Each group below runs as its own `physionet download` process into the same
folder. The groups don't overlap, so no two processes touch the same file.
Finished files are verified and kept; partial ones resume over HTTP.
Logs go to logs/<group>.log next to this script.
"""
import os
import subprocess
import sys
from pathlib import Path

from download_mimic import read_renviron, RENVIRON, DATASET, VERSION

# The largest files get their own process; everything else shares one.
BIG = ["*chartevents*", "*labevents*", "*emar*", "*poe*", "*inputevents*"]


def main():
    renv = read_renviron(RENVIRON)
    out_dir = Path(renv["RICU_DATA_PATH"]) / "miiv"
    env = dict(os.environ,
               PHYSIONET_USERNAME=renv["RICU_PHYSIONET_USER"],
               PHYSIONET_PASSWORD=renv["RICU_PHYSIONET_PASS"])

    base = ["physionet", "download", DATASET, "--version", VERSION,
            "--output", str(out_dir), "--source", "physionet"]
    if "--dry-run" in sys.argv:
        base.append("--dry-run")

    groups = {pat.strip("*"): ["--include", pat] for pat in BIG}
    rest = []
    for pat in BIG:
        rest += ["--exclude", pat]
    groups["other"] = rest

    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)

    procs = {}
    for name, args in groups.items():
        log = open(log_dir / f"{name}.log", "w")
        procs[name] = (subprocess.Popen(base + args, env=env, stdout=log,
                                        stderr=subprocess.STDOUT), log)
        print(f"started {name:12s} -> logs/{name}.log")

    print("Waiting for all groups to finish (Ctrl-C stops all; re-run to resume)...")
    failed = []
    try:
        for name, (p, log) in procs.items():
            code = p.wait()
            log.close()
            print(f"{name:12s} {'done' if code == 0 else f'FAILED (exit {code})'}")
            if code != 0:
                failed.append(name)
    except KeyboardInterrupt:
        for p, _ in procs.values():
            p.terminate()
        sys.exit(130)

    if failed:
        sys.exit(f"Re-run to retry: {', '.join(failed)} (see logs/)")
    print(f"All done. Files are under {out_dir}")


if __name__ == "__main__":
    main()
