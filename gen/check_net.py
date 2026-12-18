import sys; sys.path.insert(0,'gen')
import xml.etree.ElementTree as ET
from design import COMPONENTS
t=ET.parse(sys.argv[1]); got={}
for net in t.iter('net'):
    name=net.get('name').lstrip('/')
    for n in net.iter('node'): got[(n.get('ref'),n.get('pin'))]=name
bad=0
for ref,_,_,_,nets in COMPONENTS:
    for pin,net in nets.items():
        if net is None: continue
        g=got.get((ref,pin),'?')
        if g!=net: bad+=1; print('MISMATCH',ref,pin,'want',net,'got',g)
print('checked pins, mismatches:',bad)
