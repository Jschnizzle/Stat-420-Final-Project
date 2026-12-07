"""
Download MIMIC-IV v3.1 from PhysioNet with the `physionet` package.

Setup (once):   pip install physionet
Run:            python download_mimic.py            (full download, several GB)
                python download_mimic.py --dry-run  (preview only)

Credentials and the data path are read from your R .Renviron file, so they
live in one place:
    RICU_PHYSIONET_USER, RICU_PHYSIONET_PASS, RICU_DATA_PATH
If RICU_PHYSIONET_PASS is missing, you'll be prompted for your password.
"""
import getpass
import os
import sys
from pathlib import Path

from physionet.download import download, DownloadError

def find_renviron():
    """Locate the user's R .Renviron: R_ENVIRON_USER if set, else the usual
    home-folder spots (on Windows R's home is Documents, often under OneDrive)."""
    if os.environ.get("R_ENVIRON_USER"):
        return Path(os.environ["R_ENVIRON_USER"])
    home = Path.home()
    for cand in (home / "OneDrive" / "Documents" / ".Renviron",
                 home / "Documents" / ".Renviron",
                 home / ".Renviron"):
        if cand.exists():
            return cand
    return home / ".Renviron"


RENVIRON = find_renviron()
DATASET, VERSION = "mimiciv", "3.1"


def read_renviron(path):
    """Parse NAME=value lines (ignores comments, strips optional quotes)."""
    env = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            env[key.strip()] = val.strip().strip("'\"")
    return env


def main():
    renv = read_renviron(RENVIRON)

    user = renv.get("RICU_PHYSIONET_USER") or "jschnizzle"
    pwd = renv.get("RICU_PHYSIONET_PASS") or getpass.getpass(f"PhysioNet password for {user}: ")
    data_path = renv.get("RICU_DATA_PATH")
    if not data_path:
        sys.exit("RICU_DATA_PATH not found in .Renviron")

    # ricu looks for MIMIC-IV in <RICU_DATA_PATH>/miiv
    out_dir = Path(data_path) / "miiv"
    out_dir.mkdir(parents=True, exist_ok=True)

    # The physionet package reads credentials from these env vars
    os.environ["PHYSIONET_USERNAME"] = user
    os.environ["PHYSIONET_PASSWORD"] = pwd

    if "--dry-run" in sys.argv:
        os.execvp("physionet", ["physionet", "download", DATASET,
                                "--version", VERSION, "--output", str(out_dir),
                                "--source", "physionet", "--dry-run"])

    print(f"Downloading {DATASET} v{VERSION} to {out_dir} ...")
    try:
        download(DATASET, version=VERSION, output_dir=str(out_dir), source="physionet")
    except DownloadError as err:
        print("Some files failed (re-run the script to resume):")
        for path, cause in err.failures:
            print(f"  {path}: {cause}")
        sys.exit(1)

    # Show where the hosp/ and icu/ folders ended up (needed for ricu import)
    for d in out_dir.rglob("icu"):
        if d.is_dir():
            print(f"Done. MIMIC-IV tables are in: {d.parent}")
            break


if __name__ == "__main__":
    main()
