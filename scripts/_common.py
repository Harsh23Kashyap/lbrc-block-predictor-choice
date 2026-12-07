import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
