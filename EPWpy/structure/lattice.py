import numpy as np
import requests
import os
from .position_atoms import *
from EPWpy.utilities.printing import *
from EPWpy.utilities.display_struct import display_molecule
from mp_api.client import MPRester


class lattice:
    """ 
    lattice class 
    """
    def __init__(self, data):
        self.data = data

    def get_atom(self):
        """
        Gets atomic attributes from a poscar structure file
        """
        atom_pos,atom_pos2,lattice_vec,mat,materials,natoms,a = main_extract([0.0,0.0],self.structure,T=1)
        return(atom_pos,lattice_vec,mat,materials,natoms,a)

    def atom_cart(self):
        """
        Gets atomic positions in cartesian co-ordinate
        """
        atom_pos,atom_pos2,lattice_vec,mat,materials,natoms,a = main_extract([0.0,0.0],self.structure,T=1)
        return(atom_pos2)

    def get_xyz(self,supercell=[]):
        """ 
        Writes a xyz file
        """
        atom_pos,lattice_vec,mat,materials,natoms,a = self.get_atom()   
        atom_pos2 = self.atom_cart()
        if(len(supercell) !=0):
            atom_pos2,natoms,mat = get_supercell(atom_pos2,natoms,mat,lattice_vec,a,supercell)
        gen_xyz(atom_pos2,natoms,mat)
       

    def display_lattice(self,supercell=[],view={}):
        """
        Display lattice
        """ 
        self.get_xyz(supercell)
        return(display_molecule(view))#self.atom_cart())

    def get_poscar(self):
        """
        Gets the structure file from materials project
        """
        with MPRester("TOljhDNo0yfz6PF69vOTH5Br2PaTcsbI") as mpr:
            docs = mpr.materials.summary.search(material_ids=[f'{self.matid}'], fields=["structure"])
            structure = docs[0].structure
            # -- Shortcut for a single Materials Project ID:
            structure = mpr.get_structure_by_material_id(f'{self.matid}')
            structure.to(fmt="POSCAR", filename=f'POSCAR_{self.matid}')

          
    def get_pseudo(self,name='pseudo'):
        """
        Automatically download pseudopotential from pseudodojo
        """
        try:
            os.mkdir('pseudo')
        except OSError:
            pass
            #print('pseudo folder found')
        cwd=os.getcwd()
        pseudos=[]                  
        for atoms in self.atomic_species:
            response = self.get_response(atoms) 
            with open('./pseudo/'+str(atoms)+'_r.upf', 'w') as f:
                for line in response.text:
                    f.write(line)
            pseudos.append(str(atoms)+'_r.upf')
        return(pseudos, str(cwd)+'/pseudo/')

    def get_ecutwfc(self):
        atom_list = ["H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V",
                    "Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh",
                    "Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs","Ba","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb",
                    "Bi","Po"]
        ecut_list = ["36","45","37","44","38","41","42","42","42","34","44","42","20","18","22","26","29","33","37","34","39","42",
                    "42","47","48","45","48","49","46","42","40","39","42","43","23","26","23","34","36","33","41","40","42","42",
                    "44","41","41","51","35","36","40","40","35","34","25","22","29","29","37","36","37","34","42","38","33","31",
                    "28","33","32"]
        cutoff_array = []
        for atoms in self.atomic_species:
            atom_index = atom_list.index(atoms)
            atom_cutoff = ecut_list[atom_index]
            cutoff_array.append(int(atom_cutoff))
        ecutwfc = max(cutoff_array)
        return ecutwfc

    def get_response(self, atoms):
        """
        Get the response from pseudodojo website
        """ 
        url='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.3/'+str(atoms)+'/'+str(atoms)+'_r.upf'#/As/As-d_r.upf
        response = requests.get(url)
        found = f'ONCVPSP-PBE-FR-PDv0.3/{atoms}_r.upf' 

        if(response.ok == False):
            url='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.3/'+str(atoms)+'/'+str(atoms)+'-sp_r.upf'
            found = f'ONCVPSP-PBE-FR-PDv0.3/{atoms}_sp-r.upf'
            response = requests.get(url)

        if(response.ok == False):
            url='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.4/'+str(atoms)+'/'+str(atoms)+'-d_r.upf'
            found = f'ONCVPSP-PBE-FR-PDv0.4/{atoms}_d-r.upf'
            response = requests.get(url)

        if(response.ok == False):
            url='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.4/'+str(atoms)+'/'+str(atoms)+'-s_r.upf'
            found = f'ONCVPSP-PBE-FR-PDv0.3/{atoms}-s_r.upf'
            response = requests.get(url)
        

        if(response.ok == False):
            print(f'pseudo not found for {atoms} in pseudodojo, please download manually')
            print(f'Add tags pseudo_dir:<location of pseudo> and pseudo:[\'each species\'] in EPWpy object')
        else:
            print(f'pseudo found at pseudodojo : {found}')
        return(response)



def get_supercell(atom_pos2,natoms,mat,lattice_vec,a,supercell):
    """
    Builds supercell of a certain size
    """
    Nx = supercell[0]
    Ny = supercell[1]
    Nz = supercell[2]

    matn = []
    natoms = []
    atom_posn = np.zeros((len(atom_pos2[:,0])*Nx*Ny*Nz,3), dtype = float)
    p=0

    for t in range(len(atom_pos2[:,0])):
        for i in range(Nx):
            for j in range(Ny):
                for k in range(Nz):
       
                    atom_posn[p,:] = atom_pos2[t,:]+a*(i*lattice_vec[0,:]+j*lattice_vec[1,:]+k*lattice_vec[2,:])
                    matn.append(mat[t])
                    natoms.append(1)
                    p +=1
    return(atom_posn,natoms,matn)

                    
