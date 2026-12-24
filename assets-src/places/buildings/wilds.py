"""wilds.glb: bell settings and lonely places. `python wilds.py name name` builds a test file with only those objects."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib'))
from out import *; from bells_places import BELLS
try: from landmarks import LAND
except ImportError: LAND=[]
ALL=BELLS+LAND
if __name__=='__main__': emit('wilds',[a for a in ALL if a[0] in sys.argv[1:]] if sys.argv[1:] else ALL)
