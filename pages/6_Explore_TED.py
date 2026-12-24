import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _fresh; _fresh.refresh()  # reload our modules if their files changed
from components.boot import boot
from app_pages.explore_ted import render
boot("Explore TED"); render()
