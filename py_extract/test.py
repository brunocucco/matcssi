import numpy as np
import scipy


thisdict={'name':'Eisen','work':'coder'}
thatdict={'name':'Ramesh', 'work':'research','atom': [[0.1,0.1,0.1],[0.2,0.2,0.2]]}
if( 'name' in thisdict):
    print(thisdict['name'])

A=thatdict.keys()
print(A)
for i in A:
    if(i in thisdict):
        thisdict[i]=thatdict[i]
print(thisdict['name'],thisdict['work'])
print(np.array(thatdict['atom'])[0,:])
