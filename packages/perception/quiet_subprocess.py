# -*- coding: utf-8 -*-
"""Run a helper program without a window appearing — on Windows this is not cosmetic.

    from packages.perception.quiet_subprocess import run

    out = run(["ffmpeg", "-i", path, ...]).stdout

WHY THIS EXISTS, and it is the owner's report rather than a theory. Caching features from the clip
corpus calls ffmpeg twice per clip. At 11,204 clips that is about 22,000 invocations, and each one
opened a console window for a fraction of a second and closed it. The screen flashed continuously and
the typing cursor could not be held long enough to finish a sentence -- the owner's Korean came
through as unassembled jamo because the input focus was being taken away mid-syllable.

I diagnosed that as a display fault and pointed at a disabled integrated GPU. It was not the GPU. It
was every ffmpeg call this project makes.

CREATE_NO_WINDOW is the fix and it only exists on Windows, so it is looked up rather than imported --
the same code has to run where the flag does not exist. Nothing else about the call changes, which is
why this is a wrapper and not a policy: any subprocess anywhere in the perception lane should go
through it, and one that does not will announce itself by flashing.
"""
from __future__ import annotations

import subprocess
import sys

#: 0 everywhere but Windows, where it is CREATE_NO_WINDOW. Looked up so this module imports cleanly
#: on Linux and macOS, where a helper process never had a window to suppress.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0


def run(cmd, **kw):
    """`subprocess.run` with the window suppressed and output captured by default.

    Defaults chosen so the common case -- ask a tool for bytes, get bytes -- needs no arguments, and
    so a caller who forgets `capture_output` does not spray a helper's chatter across the console."""
    kw.setdefault("capture_output", True)
    kw.setdefault("creationflags", NO_WINDOW)
    return subprocess.run(cmd, **kw)


def popen(cmd, **kw):
    """`subprocess.Popen`, same treatment, for the long-running ones."""
    kw.setdefault("creationflags", NO_WINDOW)
    return subprocess.Popen(cmd, **kw)
