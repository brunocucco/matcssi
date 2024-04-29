import numpy as np
#import scipy
import argparse
from Logo import plot_logo
from EPWpy_run import *
from EPWpy_prepare import *
from EPWpy_analysis import *
from BGW.EPWpy_BGW import *
from QE.EPWpy_QE import *
from default import *
from utilities.pw_util import *
from structure.lattice import *
from error_handling.error_handler import *
import os
import utilities

class EPWpy(py_BGW, py_QE, py_analysis, job_status, lattice):#(py_prepare,py_run,py_analysis):
    """This code builds input files for quantum espresso and EPW. The default values are provided. """
    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        self.epwpy_logo()
        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir -p '+self.system)


	###### Material default inputs ########################################
        self.default_values()
        self.set_values(type_input)
	##############################################################################
    def epwpy_logo(self):
        plot_logo()


    def default_values(self):
        self.run_serial=False
        self.default_pw_control=default_pw_control
        self.default_pw_system= default_pw_system        
        self.default_pw_electrons=default_pw_electrons
        self.default_pw_ions=default_pw_ions
        self.default_pw_cell=default_pw_cell
        self.iondynamics=iondynamics
        self.celldynamics=celldynamics
        self.default_pw_atomic_species= default_pw_atomic_species
        self.default_pw_atomic_positions=default_pw_atomic_positions
        self.default_pw_kpoints=default_pw_kpoints
        self.default_pw_cell_parameters=default_pw_cell_parameters
        self.default_epw_input=default_epw_input
        self.default_pw_system['nat']=len(default_pw_atomic_positions['atomic_pos'][:,0])
        self.default_pw_system['ntyp']=len(default_pw_atomic_species['atomic_species'])
        self.default_pw_atomic_species['atoms']=self.default_pw_system['nat']
        self.default_ph_input=default_ph_input
	### Bruno ###
        self.default_q2r_input=default_q2r_input
        self.default_zg_input=default_zg_input
        self.default_eps_inputpp=default_eps_inputpp
        self.default_eps_energy_grid=default_eps_energy_grid
	#############
	#### Shashi #######
        self.default_PW_bands_input=default_PW_bands_input
        self.default_matdyn_input=default_matdyn_input
        self.default_matdyn_kpoints=default_matdyn_kpoints
        self.default_dos_input=default_dos_input
        self.default_pdos_input=default_pdos_input
    #############
    def set_values(self,type_input):
	    #""" Fills default keys with values provided by user """
        for key in type_input.keys():
            if key in self.default_pw_control:
                self.default_pw_control[key]=type_input[key]
            if key in self.default_pw_system:
                self.default_pw_system[key]=type_input[key]
            if key in self.default_pw_electrons:
                self.default_pw_electrons[key]=type_input[key]
            if key in self.default_pw_ions:
                self.default_pw_ions[key]=type_input[key]
            if key in self.default_pw_cell:
                self.default_pw_cell[key]=type_input[key]
            if key in self.default_pw_atomic_species:
                self.default_pw_atomic_species[key]=type_input[key]
            if key in self.default_pw_atomic_positions:
                self.default_pw_atomic_positions[key]=type_input[key]
            if key in self.default_pw_kpoints:
                self.default_pw_kpoints[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_ph_input:
                self.default_ph_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_epw_input:
                self.default_epw_input[key]=type_input[key]
 	### Bruno ###
        for key in type_input.keys():
            if key in self.default_q2r_input:
                self.default_q2r_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_zg_input:
                self.default_zg_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_eps_inputpp:
               self.default_eps_inputpp[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_eps_energy_grid:
               self.default_eps_energy_grid[key]=type_input[key]
	#### Shashi #######
        for key in type_input.keys():
            if key in self.default_PW_bands_input:
                self.default_PW_bands_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_matdyn_input:
                self.default_matdyn_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_dos_input:
                self.default_dos_input[key]=type_input[key]
        for key in type_input.keys():
            if key in self.default_pdos_input:
                self.default_pdos_input[key]=type_input[key]

        self.prefix=self.default_pw_control['prefix']
        self.pseudo=self.default_pw_atomic_species['pseudo']

        if 'structure' in type_input.keys():
            self.structure = type_input['structure'] 
 
            self.import_struct(type_input)
	##############################################################################

    def import_struct(self,type_input):
        print('found structure')  
        self.default_pw_system['ibrav'] = 0
        
        atomic_pos,lattice_vec,atoms,atomic_species,natoms, lattice_constant = self.get_atom()
        #print(atomic_pos,atomic_species,natoms,atoms,lattice_vec)
        self.default_pw_system['celldm(1)'] = 1# lattice_constant
        print(np.shape(lattice_vec))
        self.default_pw_system['nat'] = sum(natoms)
        self.default_pw_system['ntyp']=len(natoms)
        self.default_pw_atomic_species['atomic_species']=atomic_species 
        self.default_pw_atomic_positions={'num':default_pw_system['nat'],
                   'atomic_pos':atomic_pos,'atoms':atoms,'atomic_position_type':'crystal'}
        self.default_pw_cell_parameters['vec']= lattice_vec[:,:]*lattice_constant  #[lattice_vec[0,:],lattice_vec[1,:],lattice_vec[2,:]]
        del self.default_pw_system['celldm(1)']
        self.default_pw_cell_parameters['cell_type'] = 'angstrom'
        if(len(self.default_pw_atomic_species['mass']) < len(atomic_species)) :
            print('setting mass to 1')
            self.default_pw_atomic_species['mass']=np.ones(len(atomic_species),1) 
        if 'pseudo_auto' in type_input.keys():
            print('automatically downloading pseudopotential from pseudo dojo')
            self.atomic_species = self.default_pw_atomic_species['atomic_species']
            pseudo, pseudo_dir = self.get_pseudo()
            self.default_pw_control['pseudo_dir']='\''+pseudo_dir+'\''
            self.default_pw_atomic_species['pseudo'] = pseudo
       
    def prepare(self,procs,type_run='scf',infile='epw3'):
        self.prep=py_prepare(self.prefix,self.pseudo)
        if(type_run=='scf'):
            self.set_work()
            self.prep.prepare_scf()
            self.set_home()
        elif(type_run=='nscf'):
            self.set_work()
            self.prep.prepare_nscf()
            self.set_home()	
        elif(type_run=='bs'):
            self.set_work()
            self.prep.prepare_bs()
            self.set_home()	
        elif(type_run=='ph'):
            self.set_work()
            self.prep.prepare_ph()
            self.set_home()
        elif(type_run=='epw1'):
            self.set_work()
            self.prep.prepare_epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.prep.prepare_epw2()
            self.set_home()
        elif(type_run=='epw3'):
            self.set_work()
            self.prep.prepare_epw3(infile)
            self.set_home()
        elif(type_run=='q2r'):
            self.set_work()
            self.prep.prepare_q2r()
            self.set_home()
        elif(type_run=='zg'):
            self.set_work()
            self.prep.prepare_zg()
            self.set_home()
        elif(type_run=='wannier'):
            self.set_work()
            self.prep.prepare_wannier()
            self.set_home()
        elif(type_run=='eps'):
            self.set_work()
            self.prep.prepare_eps()
            self.set_home()
        ### Shashi #####
        elif(type_run=='bands'):
            self.set_work()
            self.prep.prepare_bands()
            self.set_home()
        elif(type_run=='matdyn'):
            self.set_work()
            self.prep.prepare_matdyn()
            self.set_home()
        elif(type_run=='nscf_tetra'):
            self.set_work()
            self.prep.prepare_nscf_tetra()
            self.set_home()
        elif(type_run=='dos'):
            self.set_work()
            self.prep.prepare_dos()
            self.set_home()
        elif(type_run=='pdos'):
            self.set_work()
            self.prep.prepare_pdos()
            self.set_home()
        elif(type_run=='fbw'):
            self.set_work()
            self.prep.prepare_fbw()
            self.set_home()
        elif(type_run=='fbw_mu'):
            self.set_work()
            self.prep.prepare_fbw_mu()
            self.set_home()


    def run(self,procs,type_run='scf',infile='epw3'):
        self.run_QE=py_run(procs,self.env,self.code)
        self.run_QE.serial=self.run_serial
        if(type_run=='scf'):
            self.set_work()
            print(self.pseudo)
            self.run_QE.run_scf()
            self.set_home()
        elif(type_run=='nscf'):
            self.set_work()
            self.run_QE.run_nscf()
            self.set_home()	
        elif(type_run=='bs'):
            self.set_work()
            self.run_QE.run_bs()
            self.set_home()	
        elif(type_run=='ph'):
            self.set_work()
            self.run_QE.run_ph()
            self.set_home()
        elif(type_run=='epw1'):
            self.set_work()
            os.chdir('./epw')
            self.set_work()
            self.run_QE.run_epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.run_QE.run_epw2()
            self.set_home()
        elif(type_run=='epw3'):
            self.set_work()
            self.run_QE.run_epw3(filename=infile)
            self.set_home()
        elif(type_run=='q2r'):
            self.set_work()
            self.run_QE.run_q2r()
            self.set_home()
        elif(type_run=='zg'):
            self.set_work()
            self.run_QE.run_zg()
            self.set_home()
        elif(type_run=='eps'):
            self.set_work()
            self.run_QE.run_eps()
            self.set_home()
         #### Shashi ###############
        elif(type_run=='nscf_tetra'):
            self.set_work()
            self.run_QE.run_nscf_tetra()
            self.set_home()	
        elif(type_run=='bands'):
            self.set_work()
            self.run_QE.run_bands()
            self.set_home()
        elif(type_run=='matdyn'):
            self.set_work()
            self.run_QE.run_matdyn()
            self.set_home()
        elif(type_run=='dos'):
            self.set_work()
            self.run_QE.run_dos()
            self.set_home()
        elif(type_run=='pdos'):
            self.set_work()
            self.run_QE.run_pdos()
            self.set_home()
        elif(type_run=='fbw'):
            self.set_work()
            self.run_QE.run_fbw()
            self.set_home()
        elif(type_run=='fbw_mu'):
            self.set_work()
            self.run_QE.run_fbw_mu()
            self.set_home()
        ############################
        elif(type_run=='wannier'):
            self.set_work()
            self.run_QE.run_wannier(name=self.prefix)
            self.set_home()
        elif(type_run=='GW'):
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfn',name='wfn')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfnq',name='wfnq')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfnfi',name='wfnfi')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
        elif(type_run=='epsilon'):
            self.set_work()
            self.run_QE.run_epsilon(folder='./GW/epsilon',name='epsilon')
            self.set_home()
        elif(type_run=='sigma'):
            self.set_work()
            self.run_QE.run_sigma(folder='./GW/sigma',name='sigma')
            self.set_home()
