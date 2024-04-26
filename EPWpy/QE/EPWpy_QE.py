import numpy as np
#import scipy
import argparse
from utilities.set_files import *
from default import *
from utilities.write_files import *
from structure.lattice import *
import os
from utilities.k_gen import *
from utilities.epw_pp import *
class py_QE(set_dir, write_files):#(py_prepare,py_run,py_analysis):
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
    ############# Shashi ######
    #def bands(self,bands={},name='bands'):
        #self.set_work()
        #self.write_bands(bands=bands,name=name)
    #def matdyn(self,matdyn={},kpoints={},name='matdyn'):
        #self.set_work()
        #self.write_matdyn(matdyn=matdyn,kpoints={},name=name)
        #self.set_home()
    ###################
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
        run_pp(self.prefix)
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
    #def q2r(self,q2r={},name='q2r'):
        #self.set_work()
        #self.write_q2r(q2r=q2r,name=name)
        #self.set_home()
    #def zg(self,zg={},name='zg'):
        #self.set_work()
        #self.write_zg(zg=zg,name=name)
        #self.set_home()
    #############

    ###### Shashi #######
    def bands(self,bands={},name='bands'):
        self.set_work()
        self.write_bands(bands=bands,name=name)
        self.set_home()

    def matdyn(self,matdyn={},kpoints={},name='matdyn'):
        self.set_work()
        for key in kpoints.keys():
            self.default_matdyn_kpoints[key]=kpoints[key]
        self.write_matdyn(matdyn=matdyn,name=name)
        self.set_home()

    def dos(self,dos={},name='dos'):
        self.set_work()
        self.write_dos(dos=dos, name=name)
        self.set_home()
    #############

 
