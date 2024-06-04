import numpy as np
#import scipy
import argparse
from utilities.set_files import *
from default.default import *
from utilities.write_files import *
from structure.lattice import *
import os
from utilities.k_gen import *
from utilities.epw_pp import *
from utilities.PW_util import *

class py_QE(set_dir, write_files):#(py_prepare,py_run,py_analysis):
    """This code builds input files for quantum espresso and EPW. The default values are provided. """

    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        """ Initialization of the py_QE class """

        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir '+self.system)

        self.default_values()
        self.set_values(type_input)

    def scf(self,control={},system={},electrons={},ions={},cell={},
            kpoints={},cell_parameters={},name='scf'):
        """ scf calculation preparation """

        self.set_work()
        for key in kpoints.keys():
            if key in self.pw_kpoints.keys():
                self.pw_kpoints[key]=kpoints[key]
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
            self.pw_kpoints['kpoints']=k
        for key in cell_parameters.keys():
            if key in self.pw_cell_parameters():
                self.pw_cell_parameters[key]=cell_parameters[key]
 
        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name=name)
        self.transfer_file=[name+'.in']
        self.set_home()	

    def ph(self,phonons={},name='ph'):
        """ Phonon calculation preparation """

        self.set_work()
        self.write_ph(phonons=phonons,name=name)
        self.transfer_file=[name+'.in']
        #self.transfer_file=[name+'.save']
        self.set_home()

    def epw(self,epwin={},name='epw'): 
        """ EPW calculation preparation """

        self.set_work()
        self.filkf_file = None
        if ('filkf' in epwin.keys()):
            self.filkf_file=epwin['filkf']
            self.filkf_file=self.filkf_file.replace('\'','') 
        if ('filqf' in epwin.keys()):
            self.filkf_file=epwin['filqf']
            self.filkf_file=self.filkf_file.replace('\'','')

        if self.filkf_file:
            self.transfer_file=[self.filkf_file]
 
        self.write_epw(epwin,name)
        self.set_home()

    def nscf(self,control={},system={},electrons={},ions={},cell={},kpoints={},name='nscf'):
        """ nscf calculation preparation """

        self.set_work()        
        self.pw_control['calculation']='\'nscf\''
        for key in kpoints.keys():
            if key in self.pw_kpoints.keys():
                self.pw_kpoints[key]=kpoints[key]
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
            self.pw_kpoints['kpoints']=k
            self.grid=[nk1,nk2,nk3]
        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name=name)
        self.transfer_file=[]
        self.set_home()

    def q2r(self,q2r={},name='q2r'):
        """ q2r calculation preparation """

        self.set_work()
        self.write_q2r(q2r=q2r,name=name)
        self.transfer_file=[]
        self.set_home()

    def zg(self,zg={},name='zg'):
        """ zg calculation preparation """

        self.set_work()
        self.write_zg(zg=zg,name=name)
        self.transfer_file=[]
        self.set_home()

    def eps(self,inputpp={},energy_grid={},name='eps'):
        """ epsilon from qe preparation """

        self.set_work()
        self.write_eps(inputpp=inputpp,energy_grid=energy_grid,name=name)
        self.transfer_file=[]
        self.set_home()

    def wannier(self,win={},pw2wan={},name='win'):
        self.set_work()
        self.pw2wann_params['seedname']=self.prefix

        if('noncollin' in self.pw_system.keys()):
            self.wannier_params['spinor']='.true.'

        fermi=find_fermi()
        self.wannier_params['dis_win_max'] = fermi+10        
        self.wannier_params['dis_win_min'] = fermi-10
        # for future implementation of projections
        #self.default_wannier['projections'][:]=obtain_projections()
        #
        self.wannier_params['kpoints'] = None
        self.wannier_params['projections'] = 'auto_projections'
        self.wannier_params['num_bands'] = obtain_bands([self.wannier_params['dis_win_min'],
                                                self.wannier_params['dis_win_max']]) 
        self.wannier_params['num_wann'] = obtain_bands([self.wannier_params['dis_win_min'],
                                                self.wannier_params['dis_win_max']]) 
        self.wannier_params['atomic_positions'] = self.pw_atomic_positions['atomic_pos']
        self.wannier_params['cell_parameters'] = self.pw_cell_parameters['lattice_vector']
        for key in win.keys():
           self.wannier_params[key]=win[key]
        for key in pw2wan.keys():
           self.pw2wann_params[key]=win[key]

        self.write_wann(win=win,name=name)
        self.transfer_file=[]
        self.set_home()

    def pp(self):

        self.set_work()
        os.chdir('./epw')
        print('current pwd',os.getcwd(),self.pw_control['prefix'])
        run_pp(self.prefix)
        self.set_home()


    def filkf(self,path=[[0.5,0.0,0.5],
                         [0.0,0.0,0.0],
                         [0.5,0.25,0.75],
                         [0.0,0.0,0.0]],
             length=[10,10,10], name=None):                    
        file = self.filkf_file

        # Give priority to the name passed to the method, if present
        if name:
            file = name

        if not file:
            # No name was given and no filkf tag is present, so generate no file
            return

        K=path 
        leng=length
        K=k_path(K,leng)

        print('generating filkf:', file)
        self.set_work()
        np.savetxt(str(file), K, fmt='%1.3f',
                  header=str(sum(length)-1*len(length))+' crystal', 
                  comments='')
        self.set_home()

    ###### Shashi #######
    def bands(self,bands={},name='bands'):
        self.set_work()
        self.write_bands(bands=bands,name=name)
        self.set_home()
        
    def nscf2supercond(self,nscf2supercond={},name='nscf2supercond'):
        self.set_work()
        self.write_nscf2supercond(nscf2supercond=nscf2supercond,name=name)
        self.set_home()

    def matdyn(self,matdyn={},kpoints={},name='matdyn'):
        self.set_work()
        for key in kpoints.keys():
            self.matdyn_kpoints[key]=kpoints[key]
        self.write_matdyn(matdyn=matdyn,name=name)
        self.set_home()
        
    def phdos(self,phdos={},name='phdos'):
        self.set_work()
        self.write_phdos(phdos=phdos,name=name)
        self.set_home()

    def dos(self,dos={},name='dos'):
        self.set_work()
        self.write_dos(dos=dos, name=name)
        self.set_home()
        
    def pdos(self,pdos={},name='pdos'):
        self.set_work()
        self.write_pdos(pdos=pdos, name=name)
        self.set_home()
    #############
