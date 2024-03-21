import numpy as np
#import scipy
import argparse
from EPWpy_run import *
from EPWpy_prepare import *
from EPWpy_analysis import *
from EPWpy_BGW import *
from set_files import *
from default import *
from write_files import *
from utilities.pp import *
from utilities.pw_util import *
from lattice import *
import os
import utilities

class EPWpy(set_dir, write_files, py_analysis, lattice):#(py_prepare,py_run,py_analysis):
    """This code builds input files for quantum espresso and EPW. The default values are provided. """
    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir '+self.system)


	###### Material default inputs ########################################
        self.default_values()
        self.set_values(type_input)
	##############################################################################

    def default_values(self):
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

    def scf(self,control={},system={},electrons={},ions={},cell={},
            kpoints={},cell_parameters={},name='scf'):
        from utilities.k_gen import k_mesh
        self.set_work()
        for key in kpoints.keys():
            if key in self.default_pw_kpoints.keys():
                self.default_pw_kpoints[key]=kpoints[key]
        if 'grid' in kpoints.keys():
            (nk1,nk2,nk3)=kpoints['grid']

            k=np.zeros((nk1*nk2*nk3,4),dtype=float)
            kx=[1,0,0]
            ky=[0,1,0]
            kz=[0,0,0]
            
            h=np.linspace(0.0,1,nk1,endpoint=False)
            k=np.linspace(0.0,1,nk2,endpoint=False)
            l=np.linspace(0.0,1,nk3,endpoint=False)

            k=k_mesh(h,k,l,kx,ky,kz)
            self.default_pw_kpoints['kpoints']=k
        for key in cell_parameters.keys():
            if key in self.default_pw_cell_parameters():
                self.default_pw_cell_parameters[key]=cell_parameters[key]
 
        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name=name)
        self.set_home()	

    def ph(self,phonons={},name='ph'):
        self.set_work()
        self.write_ph(phonons=phonons,name=name)
        self.set_home()
    def epw(self,epwin={},name='epw'): 
        self.set_work()
        self.write_epw(epwin,name)
        self.set_home()
    def nscf(self,control={},system={},electrons={},ions={},cell={},kpoints={},name='nscf'):
        from utilities.k_gen import k_mesh
        self.set_work()        
        self.default_pw_control['calculation']='\'nscf\''
        for key in kpoints.keys():
            if key in self.default_pw_kpoints.keys():
                self.default_pw_kpoints[key]=kpoints[key]
        if 'grid' in kpoints.keys():
            (nk1,nk2,nk3)=kpoints['grid']

            k=np.zeros((nk1*nk2*nk3,4),dtype=float)
            kx=[1,0,0]
            ky=[0,1,0]
            kz=[0,0,0]
            
            h=np.linspace(0.0,1,nk1,endpoint=False)
            k=np.linspace(0.0,1,nk2,endpoint=False)
            l=np.linspace(0.0,1,nk3,endpoint=False)

            k=k_mesh(h,k,l,kx,ky,kz)
            self.k=k
            self.default_pw_kpoints['kpoints']=k
            self.grid=[nk1,nk2,nk3]
        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name=name)
        self.set_home()

    ### Bruno ###
    def q2r(self,q2r={},name='q2r'):
        self.set_work()
        self.write_q2r(q2r=q2r,name=name)
        self.set_home()
    def zg(self,zg={},name='zg'):
        self.set_work()
        self.write_zg(zg=zg,name=name)
        self.set_home()
    def eps(self,inputpp={},energy_grid={},name='eps'):
        self.set_work()
        self.write_eps(inputpp=inputpp,energy_grid=energy_grid,name=name)
        self.set_home()
    #############

    ##### Shashi ####
    def bands(self,bands={},name='bands'):
        self.set_work()
        self.write_bands(bands=bands,name=name)
    def wannier(self,win={},pw2wan={},name='win'):
        self.set_work()
        self.default_pw2wann=default_pw2wann
        self.default_wannier = default_wannier
        self.default_pw2wann['seedname']=self.prefix
        if('noncollin' in self.default_pw_system.keys()):
            self.default_wannier['spinor']='.true.'
        fermi=find_fermi()
        self.default_wannier['dis_win_max']= fermi+10        
        self.default_wannier['dis_win_min'] = fermi-10
        # for future implementation of projections
        #self.default_wannier['projections'][:]=obtain_prijections()
        #
        self.default_wannier['kpoints']=None
        self.default_wannier['projections']='auto_projections'
        self.default_wannier['num_bands']=obtain_bands([self.default_wannier['dis_win_min'],
                                                        self.default_wannier['dis_win_max']]) 
        self.default_wannier['num_wann']=obtain_bands([self.default_wannier['dis_win_min'],
                                                        self.default_wannier['dis_win_max']]) 
        self.default_wannier['atomic_positions']=self.default_pw_atomic_positions['atomic_pos']
        self.default_wannier['cell_parameters']=self.default_pw_cell_parameters['vec']
         #obtain_cell_parameters()*0.529177 #bohr to angstrom
        for key in win.keys():
           self.default_wannier[key]=win[key]
        for key in pw2wan.keys():
           self.default_pw2wann[key]=win[key]


        self.write_wann(win=win,name=name)
        self.set_home()


    def pp(self):

        self.set_work()
        os.chdir('./epw')
        print('current pwd',os.getcwd(),self.default_pw_control['prefix'])
        run_pp(self.default_pw_control['prefix'])
        self.set_home()

    def filkf(self,path=[[0.5,0.0,0.5],
        [0,0,0],[0.5,0.25,0.75],[0,0,0]],length=[10,10,10],name='LGX.txt'):        
        from utilities.k_gen import k_path
        self.set_work()
        K=path 
        kx=[1,0,0]
        ky=[0,1,0]
        kz=[0,0,0]
        leng=length
        K=k_path(K,leng,kx,ky,kz)
        print('generating filkf')
        np.savetxt(name,K,fmt='%1.3f',header=str(sum(length)-1*len(length))+' crystal', comments='')
        self.set_home()

    ### Bruno ###
    def q2r(self,q2r={},name='q2r'):
        self.set_work()
        self.write_q2r(q2r=q2r,name=name)
        self.set_home()
    def zg(self,zg={},name='zg'):
        self.set_work()
        self.write_zg(zg=zg,name=name)
        self.set_home()
    #############

    ###### Shashi #######
    def bands(self,bands={},name='bands'):
        self.set_work()
        self.write_bands(bands=bands,name=name)
        self.set_home()
    #############
    def epsilon_BGW(self,type_run='scf',infile='epw3'):
        self.prep=py_BGW(self)
        self.prep.epsilon()
        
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

    def run(self,procs,type_run='scf',infile='epw3'):
        self.run_QE=py_run(procs,self.env,self.code)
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
            self.pp()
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
         #### Shashi #####
        elif(type_run=='bands'):
            self.set_work()
            self.run_QE.run_bands()
            self.set_home()
        elif(type_run=='wannier'):
            self.set_work()
            self.run_QE.run_wannier(filename=self.prefix)
            self.set_home()



