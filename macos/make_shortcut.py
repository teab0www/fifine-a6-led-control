#!/usr/bin/env python3
"""Writes an (unsigned) Apple Shortcut that runs the unmute script.

Usage: make_shortcut.py <install dir> <output .shortcut file>
The installer signs it with `shortcuts sign` and opens it for import.
"""
import plistlib
import sys

dest, out = sys.argv[1], sys.argv[2]
script = f'"{dest}/venv/bin/python" "{dest}/unmute.py" --notify'

shortcut = {
    "WFWorkflowClientVersion": "2302.0.4",
    "WFWorkflowMinimumClientVersion": 900,
    "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowIcon": {
        "WFWorkflowIconStartColor": 4282601983,
        "WFWorkflowIconGlyphNumber": 59511,
    },
    "WFWorkflowImportQuestions": [],
    "WFWorkflowTypes": [],
    "WFWorkflowInputContentItemClasses": [],
    "WFWorkflowActions": [
        {
            "WFWorkflowActionIdentifier": "is.workflow.actions.runshellscript",
            "WFWorkflowActionParameters": {
                "Script": script,
                "Shell": "/bin/zsh",
                "InputMode": "to stdin",
            },
        }
    ],
}

with open(out, "wb") as f:
    plistlib.dump(shortcut, f, fmt=plistlib.FMT_BINARY)
print(out)
