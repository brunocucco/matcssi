import numpy as np


def find_fermi(file='scf/scf.out'):
    """ Finds fermi level """

    with open(file,'r') as f:

        for line in f:
            if 'highest occupied level (ev)' in line:
                fermi=float(line.split()[-1])

                break
    return(fermi)

def obtain_bands(energy_range,file='nscf/nscf.out'):
    """ Returns total number of bands in energy_range provided """
    band=band_scf(file)
    tot=0
    for i in range(len(band[:,0])):
        if((max(band[i,:]) > energy_range[0]) and (min(band[i,:]) < energy_range[1])):
            tot +=1
    return(tot)   

def obtain_cell_parameters(file='scf/relax.out'):
    """ Returns cell parameters """
    A=np.zeros((3,3),dtype=float)
    with open(file,'r') as f:
        for line in f:
            if ' a(1)' in line: 
                print(line.split())
                A[0,:]=np.array(line.split()[3:6]).astype(float)        
            if ' a(2)' in line:
                A[1,:]=np.array(line.split()[3:6]).astype(float)        
            if ' a(3)' in line:
                A[2,:]=np.array(line.split()[3:6]).astype(float)        
            if 'celldm(1)' in line:
                a=float(line.split()[1])
        
    return(A*a)

def obtain_atomic_positions(natoms,file='nscf/nscf.out'):
    """ Returns atomic positions and species """
    species=[]
    atom_pos=np.zeros((natoms,3),dtype=float)    
    with open(file,'r') as f:
        t = 0
        atomn = 0
        for line in f:
            if (('ATOMIC_POSITIONS' in line) | ((t > 0) & (t < 2))):
                t += 1
                species=[]
            if (t >=2):
                if (atomn < natoms):
                    species.append(line.split()[0])
                    atom_pos[atomn,:]=np.array(line.split()[1:]).astype(float)
                    atomn +=1
                else:
                    t = 0
                    atomn = 0
    return(species,atom_pos)
          
def band_scf(fname):
    """ Returns bandstructure obtained from bands calculation """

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
    return(Band)

def read_scf(filename):
    """ Reads the SCF file """
    atomic_labels = []
    atomic_positions = []
    cell_param = []
    add_param = {}
    reading_positions = False
    reading_cell_parameters = False

    with open(filename, "r") as file:
        for line in file:
            if "ATOMIC_POSITIONS " in line:
                reading_positions = True
            elif "CELL_PARAMETERS " in line:
                reading_cell_parameters = True
            elif reading_positions:
                line = line.strip()
                if line:
                    words = line.split()
                    atomic_label = words[0]
                    positions = np.array([float(w) for w in words[1:]])
                    atomic_labels.append(atomic_label)
                    atomic_positions.append(positions)
            elif reading_cell_parameters:
                line = line.strip()
                if line:
                    words = line.split()
                    cell_param.append([float(w) for w in words])
            else:
                if "nat" in line:
                    nat_value = line.split("=")[1].strip()
                    nat = int(nat_value)
                elif "ntyp" in line:
                    ntyp_value = line.split("=")[1].strip()
                    ntyp = int(ntyp_value)
                elif "ecutwfc" in line:
                    ecutwfc_value = line.split("=")[1].strip()
                    ecutwfc = float(ecutwfc_value)
    add_param["nat"] = nat
    add_param["ntyp"] = ntyp
    add_param["ecutwfc"] = ecutwfc

    return(atomic_labels, np.array(atomic_positions), np.array(cell_param), add_param)


if __name__=='__main__':
   # fermi=find_fermi()
   # tot=obtain_bands([5,10])
   # obtain_cell_parameters()
    species,atom_pos=obtain_atomic_positions(6,'relax.out')
   
    print(species,atom_pos)
