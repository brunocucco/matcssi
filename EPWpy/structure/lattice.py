import numpy as np
import requests
import os
from .position_atoms import *

class lattice:
    """ lattice class """
    def __init__(self, data):
        self.data = data

    def get_atom(self):
        atom_pos,atom_pos2,lattice_vec,mat,materials,natoms,a = main_extract([0.0,0.0],self.structure,T=1)
        return(atom_pos,lattice_vec,mat,materials,natoms,a)

    def get_pseudo(self):
        try:
            os.mkdir('pseudo')
        except OSError:
            print('pseudo folder found')
        cwd=os.getcwd()
        print(cwd)
        pseudos=[]                  
        for atoms in self.atomic_species:
            url='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.3/'+str(atoms)+'/'+str(atoms)+'_r.upf'#/As/As-d_r.upf
            response = requests.get(url)
            print('pseudo found on:', response.ok, response.url)
            print(response.headers['Content-Type'])
            #print(response.text)
            #os.system('mv '+str(atoms)+'_r.upf ./pseudo/')
            with open('./pseudo/'+str(atoms)+'_r.upf', 'w') as f:
                for line in response.text:
                    f.write(line)
            pseudos.append(str(atoms)+'_r.upf')
        return(pseudos, str(cwd)+'/pseudo/')

