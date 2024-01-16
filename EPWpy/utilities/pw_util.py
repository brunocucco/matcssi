import numpy as np


def find_fermi():

    with open('scf/scf.out','r') as f:

        for line in f:
            if 'highest occupied level (ev)' in line:
                fermi=float(line.split()[-1])

                break
    #print(fermi)
    return(fermi)
def obtain_bands(energy_range):
    band=band_scf('nscf/nscf.out')
    tot=0
    print(np.shape(band))
    for i in range(len(band[:,0])):
        if((max(band[i,:]) > energy_range[0]) and (min(band[i,:]) < energy_range[1])):
            tot +=1
    return(tot)   

def obtain_cell_parameters():
    A=np.zeros((3,3),dtype=float)
    with open('scf/scf.out','r') as f:
        for line in f:
            if ' a(1)' in line: 
                print(line.split())
                A[0,:]=np.array(line.split()[3:6]).astype(float)        
            if ' a(2)' in line:
                A[1,:]=np.array(line.split()[3:6]).astype(float)        
            if ' a(3)' in line:
                A[2,:]=np.array(line.split()[3:6]).astype(float)        
            if 'celldm(1)' in line:
                print(line.split())
                a=float(line.split()[1])
        
    print(A*a)
    return(A*a)
 
def band_scf(fname):
    Band=[]
    t=0
    Band_tmp=[]
    dec=1000
    with open(fname,'r') as f:
        AA=[]
        KK=[]
        for line in f:
            L=line.split()
            if(len(L)>2):

                if((L[0]=='Writing')&(L[2]=='to')):
                    dec=1000
            if((len(line.split())>1) & (dec==0)):    

                if(line.split()[0] !='k'):

                    for i in range(len(line.split())):
                        try: 
                            AA.append(float(line.split()[i]))
                        except ValueError:
                            continue

                elif((line.split()[0]=='k') & (len(AA)>0)):
                    Band.append(AA)    
                    AA=[]
                    KK=[]
            L=line.split()
            if(len(L)>2):
                if((L[0]=='End')&(L[2]=='band')):
                    dec=0
    if(len(AA)>0):
        Band.append(AA)
    Band=np.array(Band)
    print(np.shape(Band))
    return(Band)


if __name__=='__main__':
    fermi=find_fermi()
    tot=obtain_bands([5,10])
    obtain_cell_parameters()
    print(tot)
