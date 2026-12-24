import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
WORK=os.environ.get('ENVART','/tmp/claude-0/s/517447042431/scratchpad/envart')
DLT=WORK+'/dl/tex'; DLM=WORK+'/dl/models'; TMP=WORK+'/work'
NAT=ROOT+'/public/assets/nature'; PLA=ROOT+'/public/assets/places'; SHEETS=ROOT+'/assets-src/places/sheets'
for d in (NAT,PLA,SHEETS,TMP): os.makedirs(d,exist_ok=True)
