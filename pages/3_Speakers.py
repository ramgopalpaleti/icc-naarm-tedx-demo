import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from components.boot import boot
from app_pages.speakers import render
boot("Speakers"); render()
