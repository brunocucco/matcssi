import numpy as np
import subprocess as sp
from set_files import *
from write_files import *
from default import *

class py_BGW(write_files,set_dir):
    """This is the class that interacts with BerkeleyGW"""
    def __init__(self,structure):
        self.inp=structure
        self.home=self.inp.home
        self.system = self.inp.system
#        self.work=self.inp.work
        #self.atom_pos=structure.atom_pos
        self.prepare_GW()
        self.default_GW_init=default_BGW_init
        
    def epsilon(self,epsilon={},type_calc=1):
        """prepare epsilon calculation"""
        if (type_calc==1):
            print('Preparing ESPRESSO files, else use type_calc=2')
            self.prepare_wfn(kpoints={'grid':self.default_BGW_init['grid_coarse']}) 
            self.prepare_wfnq(kpoints={'grid':self.default_BGW_init['grid_coarse'],
                                       'shift':self.degault_BGW_init['shift']}) 
            self.prepare_wfnfi(kpoints={'grid':self.default_BGW_init['grid_fine']}) 
        
            
    def prepare_wfn(self,kpoints={'grid':[6,6,6]},control={},system={},electrons={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfn')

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
            self.default_pw_kpoints['kpoints_type']='crystal'
            self.default_BGW_pw2bgw['wfng_nk1']=grid[0]
            self.default_BGW_pw2bgw['wfng_nk2']=grid[1]
            self.default_BGW_pw2bgw['wfng_nk3']=grid[2]
                        
        self.default_pw_system['nbnd']=self.default_GW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name='wfn.in')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	
    def prepare_wfnq(self,kpoints={'grid':[6,6,6],'shift':[0.0,0.0,0.001]},control={},system={},electrons={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfnq')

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
            self.default_pw_kpoints['kpoints']=k+kpoints['shift']
            self.default_pw_kpoints['kpoints_type']='crystal'
            self.default_BGW_pw2bgw['wfng_nk1']=grid[0]
            self.default_BGW_pw2bgw['wfng_nk2']=grid[1]
            self.default_BGW_pw2bgw['wfng_nk3']=grid[2]
            self.default_BGW_pw2bgw['wfng_dk1']=shift[0]
            self.default_BGW_pw2bgw['wfng_dk2']=shift[1]
            self.default_BGW_pw2bgw['wfng_dk3']=shift[2]
                        
        self.default_pw_system['nbnd']=self.default_GW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name='wfn.in')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	

    def prepare_wfnfi(self,kpoints={'grid':[6,6,6]},control={},system={},electrons={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfnfi')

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
            self.default_pw_kpoints['kpoints_type']='crystal'
            self.default_BGW_pw2bgw['wfng_nk1']=grid[0]
            self.default_BGW_pw2bgw['wfng_nk2']=grid[1]
            self.default_BGW_pw2bgw['wfng_nk3']=grid[2]
                        
        self.default_pw_system['nbnd']=self.default_GW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name='wfn.in')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	

    def prepare_GW(self):
        self.set_work()
 
        self.makedir('GW')
        self.makedir('GW/wfn')
        self.makedir('GW/wfnq')
        self.makedir('GW/wfnfi')
        self.makedir('GW/wfnfiq')
        try:
            sp.Popen('cp -r ./scf/'+str(self.inp.prefix)+'.save GW/wfn/')
            sp.Popen('cp -r ./scf/'+str(self.inp.prefix)+'.save GW/wfnq/')
            sp.Popen('cp -r ./scf/'+str(self.inp.prefix)+'.save GW/wfnfi/')
            sp.Popen('cp -r ./scf/'+str(self.inp.prefix)+'.save GW/wfnfiq/')
        except FileNotFoundError:
            print('No DFT save file found')
            print('Run scf first')
        self.set_home()




	
