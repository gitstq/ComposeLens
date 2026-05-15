#!/usr/bin/env python3
"""
ComposeLens - Lightweight Docker Compose Intelligent Analysis & Visualization Engine
轻量级Docker Compose智能分析与可视化引擎

Entry point script
"""

import sys
from composelens.cli import main

if __name__ == "__main__":
    sys.exit(main())
