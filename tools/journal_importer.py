#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
journal_importer.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 13:28:21

Purpose: Script for importing journal entries from text files to database
"""


import sys
import json
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


from disco2.jsktoolbox.systemtool import CommandLineParser


if __name__ == "__main__":
    sys.exit(0)

# #[EOF]#######################################################################
