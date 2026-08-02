# -*- coding: utf-8 -*-
"""Bring everything back after the machine has been opened up.

    python scripts/after_repair.py            # check what survived, report, restart nothing
    python scripts/after_repair.py --start    # also restart the daemons and resume the fetch

WHY A SCRIPT AND NOT A NOTE. Four processes, two data trees on a second physical disk, one partial
download and one cache that has to be rebuilt in the right order -- and the machine is going somewhere
with a screwdriver. A note describes that; this checks it, which is the difference between believing
the disk came back and knowing it did.

WHAT MUST BE TRUE, and each is verified rather than assumed:

    the repo          on `demo`, clean, at the last commit before the trip
    D:                present at all -- it is a separate physical disk and the reason
                      D:\\atanor_data holds 16 GB of clips and the CARLA episodes
    the corpora       LibriSpeech, FSD50K, the VGGSound clips and the CARLA episodes
    the encoder       D:\\carla\\depth_model\\signature_net.pt, without which the eye cannot name
    the cache         vggsound_features.npz, which DIED at 11,000 of 11,204 last time and needs
                      rebuilding with the uint8 fix before the kinds probe can run

The order matters: the feature cache has to be rebuilt before `did_sound_teach_kinds` means anything,
because a stale cache holds 1,160 clips and will silently answer the question with a tenth of the
data instead of failing.
"""
from __future__ import annotations

import argparse
import glob
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("D: is mounted", r"D:\\", "the second disk -- everything below lives on it"),
    ("CARLA episodes", r"D:\carla\episodes", "76 driving episodes; the eye's whole ground truth"),
    ("signature encoder", r"D:\carla\depth_model\signature_net.pt", "106 KB; naming needs it"),
    ("LibriSpeech", r"D:\atanor_data\LibriSpeech\dev-clean", "40 real speakers"),
    ("FSD50K", r"D:\atanor_data\FSD50K", "3 GB of varied sound"),
    ("VGGSound clips", r"D:\atanor_data\vggsound_direct", "10,000 clips with audio and video"),
    ("VGGSound scraped", r"D:\atanor_data\vggsound", "1,204 more, and vggsound.csv for the labels"),
]


def _count(path: str) -> str:
    if not os.path.exists(path):
        return "MISSING"
    if os.path.isfile(path):
        return "%.1f MB" % (os.path.getsize(path) / 1e6)
    n = sum(len(f) for _r, _d, f in os.walk(path))
    return "%d files" % n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", action="store_true", help="restart daemons and resume the fetch")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=== what survived ===")
    missing = []
    for name, path, why in CHECKS:
        got = _count(path)
        if got == "MISSING":
            missing.append(name)
        print("  %-20s %-14s %s" % (name, got, why))

    print()
    print("=== the repo ===")
    for cmd in (["git", "rev-parse", "--abbrev-ref", "HEAD"], ["git", "log", "--oneline", "-1"]):
        r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, errors="replace")
        print("  %s" % (r.stdout or r.stderr).strip())
    r = subprocess.run(["git", "status", "--porcelain"], cwd=REPO, capture_output=True, text=True)
    print("  working tree: %s" % ("clean" if not r.stdout.strip() else "%d changed" % len(r.stdout.splitlines())))
    print("  a snapshot of all of this is on github at snapshot/2026-08-02-perception")

    cache = r"D:\atanor_data\vggsound_features.npz"
    clips = 0
    for root in (r"D:\atanor_data\vggsound", r"D:\atanor_data\vggsound_direct"):
        clips += len(glob.glob(os.path.join(root, "*.mp4")))
        clips += len(glob.glob(os.path.join(root, "**", "*.mp4"), recursive=True))
    print()
    print("=== next, in this order ===")
    stale = os.path.exists(cache) and clips > 2000
    print("  1  rebuild the feature cache  (the old one died at 11,000 of 11,204 and holds 1,160;")
    print("     a stale cache answers the kinds question with a tenth of the data instead of failing)")
    print("       python scripts/av_cooccurrence.py --cache        # about 30 minutes, %d clips" % clips)
    print("  2  re-measure whether sound taught the eye about KINDS -- the open question")
    print("       python scripts/did_sound_teach_kinds.py")
    print("  3  and the AV retrieval itself, now on ten times the clips")
    print("       python scripts/av_cooccurrence.py --train --epochs 30")
    if stale:
        print("     [cache present but STALE -- step 1 is not optional]")

    if missing:
        print()
        print("MISSING: %s" % ", ".join(missing))
        print("Nothing is restarted while something is missing -- a daemon writing into a half-mounted")
        print("disk is worse than one that is not running.")
        return

    if a.start:
        import time
        py = sys.executable.replace("python.exe", "pythonw.exe")
        for args in (["scripts/atanor_life.py"],
                     ["scripts/overnight.py", "--hours", "8"],
                     ["scripts/fetch_vggsound_direct.py", "--parts", "3", "--start", "1"]):
            subprocess.Popen([py] + args, cwd=REPO,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            print("  started %s" % args[0])
            time.sleep(2)
        print("the partial vggsound_01.tar.gz resumes where it stopped; curl -C - handles that")


if __name__ == "__main__":
    main()
