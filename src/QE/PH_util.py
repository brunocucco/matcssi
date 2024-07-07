import numpy as np


class PH_properties:
    """
    This class comprises of PH properties
    attributes
    ..eps :: static dielectric constant
    ..nbnd_energy :: number of bands in a given energy range
    ..lattice_vec :: cell parameters from PW calculation
    ..fermi_level :: fermi level or highest occupied band
    ..atomic_positions :: atomic positions in an array
    ..band_scf :: scf bandstructure array  
    """
    def __init__(self, file: str, 
                       energy_range: float = None
                        ):
        self.file = file
        self.energy_range = energy_range
    
    @property
    def eps_ph(self):
        """
        Returns dielectric matrix from DFPT
        """
        dielectric=get_dielectric_matrix(self.file)
        return(dielectric)

    @property
    def qpoints(self):
        """
        Returns q-points for Ph calculation
        """
        return(get_qpoints(self.file))

def get_dielectric_matrix(ph_file):        
    T = 0
    i = 0
    dielectric = np.zeros((3,3), dtype = float) 
    with open(ph_file, 'r') as f:

        for line in f:

            if ('Dielectric constant in cartesian axis' in line):

                T = 1

            if ((T > 1) & (i < 3) & (len(line.split()) > 0)):
                dielectric[i,:] = np.array(line.split()[1:4]).astype(float)
                i +=1

            T = 2*T 
    f.close()
    return(dielectric)

def get_qpoints(ph_file):

    T = 0
    i = 0
    nqs = 0
    with open(ph_file, 'r') as f:

        for line in f:

            if ('Dynamical matrices for' in line):

                T = 1
            if (T == 2):

                nqs = int(line.split()[1])
                ph_qpoints = np.zeros((nqs,3),dtype=float)

            if ((T > 4) & (i < nqs) & (len(line.split()) > 0)):

                ph_qpoints[i,:3] = np.array(line.split()[1:4]).astype(float)
                i +=1
            T = 2*T
    f.close()
    return(ph_qpoints)
    



 
