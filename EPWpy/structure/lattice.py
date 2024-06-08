import numpy as np
import requests
import os
from .position_atoms import *
from utilities.printing import *

class lattice:
    """ 
    lattice class 
    """
    def __init__(self, data):
        self.data = data

    def get_atom(self):
        atom_pos,atom_pos2,lattice_vec,mat,materials,natoms,a = main_extract([0.0,0.0],self.structure,T=1)
        return(atom_pos,lattice_vec,mat,materials,natoms,a)

    def get_pseudo(self,name='pseudo'):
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

    def get_response(self, atoms):
 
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
        else:
            print(f'pseudo found at pseudodojo : {found}')
        return(response)
