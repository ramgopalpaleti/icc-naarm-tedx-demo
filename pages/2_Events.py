import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from components.boot import boot
from app_pages.events import render
boot("Events"); render()
