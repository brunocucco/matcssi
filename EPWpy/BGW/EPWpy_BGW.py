import numpy as np
import subprocess as sp
from utilities.set_files import *
from utilities.write_files import *
from default import *
from utilities.k_gen import *

class py_BGW(set_dir, write_files):
    """This is the class that interacts with BerkeleyGW"""
    def __init__(self,structure):

         self.inp=structure
       
    def GW(self,GW={}):

        self.prepare_GW()
        self.default_BGW_init=default_BGW_init
        self.default_BGW_pw2bgw=default_BGW_pw2bgw
        self.default_BGW_sig2wan=default_BGW_sig2wan
        self.default_BGW_epsilon=default_BGW_epsilon
        self.default_BGW_sigma=default_BGW_sigma
        self.default_BGW_kernel=default_BGW_kernel
        self.default_BGW_absorption=default_BGW_absorption
        self.default_pw_control['calculation']='\'bands\''
        self.prepare_link()
        for key in GW.keys():
            if(key in self.default_BGW_init.keys()):
                self.default_BGW_init[key]=GW[key]         
            

    def epsilon(self,epsilon={},type_calc=1):
        """prepare epsilon calculation"""
        if (type_calc==1):
            print('Preparing ESPRESSO files, else use type_calc=2')
            self.prepare_wfn(kpoints={'grid':self.default_BGW_init['grid_coarse']}) 
            self.prepare_wfnq(kpoints={'grid':self.default_BGW_init['grid_coarse'],
                                       'shift':self.default_BGW_init['shift']}) 
            self.prepare_wfnfi(kpoints={'grid':self.default_BGW_init['grid_fine']}) 
        self.set_work()
        for i in range(len(self.GW_k[:,0])):
            for l in range(3):
                self.GW_k[i,l]="{:.8f}".format(self.GW_k[i,l])
                 
 
        self.write_epsilon()
        sp.Popen('cp -r epsilon.inp GW/epsilon',shell=True)        
        self.set_home()    
    def sigma(self,sigma={}):
        """prepare sigma calculation"""
        self.set_work()
        (self.nk1,self.nk2,self.nk3)=self.default_BGW_init['grid_co']
        for key in sigma.keys():    
            self.default_BGW_sigma[key]=sigma[key]
        self.write_sigma()
        self.default_BGW_sig2wan['nbands']=self.default_BGW_sigma['band_max']-self.default_BGW_sigma['band_min']
        self.default_BGW_sig2wan['ib_start']=self.default_BGW_sigma['band_min']
        self.write_sig2wan()
        sp.Popen('cp -r sigma.inp GW/sigma/',shell=True)
        sp.Popen('cp -r sig2wan.inp GW/sigma/',shell=True)
        self.set_home()
        
    def prepare_wfn(self,kpoints={'grid':[6,6,6]},control={},system={},electrons={},cell={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfn')

        if 'grid' in kpoints.keys():
            (self.nk1,self.nk2,self.nk3)=kpoints['grid']
            self.default_BGW_init['grid_co']=[self.nk1,self.nk2,self.nk3]
        else:
            (self.nk1,self.nk2,self.nk3)=self.default_BGW_init['grid_co']
            
        self.default_pw_kpoints['kpoints']=self.GW_k
        self.default_pw_kpoints['kpoints_type']='crystal'
        self.default_BGW_pw2bgw['wfng_nk1']=nk1
        self.default_BGW_pw2bgw['wfng_nk2']=nk2
        self.default_BGW_pw2bgw['wfng_nk3']=nk3
                        
        self.default_pw_system['nbnd']=self.default_BGW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions={},cell=cell,name='wfn')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	
    def prepare_wfnq(self,kpoints={'grid':[6,6,6],'shift':[0.0,0.0,0.001]},control={},system={},electrons={},cell={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfnq')

        if 'grid' in kpoints.keys():
            (self.nk1,self.nk2,self.nk3)=kpoints['grid']
            self.default_BGW_init['grid_co']=[self.nk1,self.nk2,self.nk3]
        else:
            (self.nk1,self.nk2,self.nk3)=self.default_BGW_init['grid_co']
            kpoints['shift']=self.default_BGW_init['shift']
        
        self.GW_k[0,:3] += np.array(kpoints['shift'])
        self.default_pw_kpoints['kpoints']=np.array(k)
        self.default_pw_kpoints['kpoints'][:,:3] +=np.array(kpoints['shift'])
        self.default_pw_kpoints['kpoints_type']='crystal'
        self.default_BGW_pw2bgw['wfng_nk1']=nk1
        self.default_BGW_pw2bgw['wfng_nk2']=nk2
        self.default_BGW_pw2bgw['wfng_nk3']=nk3
        self.default_BGW_pw2bgw['wfng_dk1']=kpoints['shift'][0]
        self.default_BGW_pw2bgw['wfng_dk2']=kpoints['shift'][1]
        self.default_BGW_pw2bgw['wfng_dk3']=kpoints['shift'][2]
                    
        self.default_pw_system['nbnd']=self.default_BGW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions={},cell=cell,name='wfnq')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	

    def prepare_wfnfi(self,kpoints={'grid':[6,6,6]},control={},system={},electrons={},cell={},pw2bgw={}):
        self.set_work()
        self.changedir('GW/wfnfi')

        if 'grid' in kpoints.keys():
            (self.nk1,self.nk2,self.nk3)=kpoints['grid']
            self.default_BGW_init['grid_fi']=[self.nk1,self.nk2,self.nk3]
        else:
            (self.nk1,self.nk2,self.nk3)=self.default_BGW_init['grid_fi'] 
          
        self.default_pw_kpoints['kpoints']=self.GW_k
        self.default_pw_kpoints['kpoints_type']='crystal'
        self.default_BGW_pw2bgw['wfng_nk1']=nk1
        self.default_BGW_pw2bgw['wfng_nk2']=nk2
        self.default_BGW_pw2bgw['wfng_nk3']=nk3
        self.default_BGW_pw2bgw['wfng_dk1']=0.0
        self.default_BGW_pw2bgw['wfng_dk2']=0.0
        self.default_BGW_pw2bgw['wfng_dk3']=0.0
                    
        self.default_pw_system['nbnd']=self.default_BGW_init['nbnd'] 
        if 'nbnd' in system.keys():
            self.default_BGW_pw2bgw['vxc_diag_nmax']=system['nbnd']

        self.write_scf(control=control,system=system,electrons=electrons,ions={},cell=cell,name='wfnfi')
        self.write_pw2bgw(pw2bgw={})
        self.set_home()	

    def prepare_GW(self):
        self.set_work()
        prefix=self.prefix.replace('\'','')
        self.makedir('GW')
        self.makedir('GW/wfn')
        self.makedir('GW/wfnq')
        self.makedir('GW/wfnfi')
        self.makedir('GW/wfnfiq')
        self.makedir('GW/epsilon')
        self.makedir('GW/sigma')
        self.makedir('GW/kernel')
        self.makedir('GW/absorption')
        self.makedir('GW/sig2wan') 
        try:
            sp.Popen('cp -r ./scf/'+str(prefix)+'.save ./GW/wfn/',shell=True)
            sp.Popen('cp -r ./scf/'+str(prefix)+'.save ./GW/wfnq/',shell=True)
            sp.Popen('cp -r ./scf/'+str(prefix)+'.save ./GW/wfnfi/',shell=True)
            sp.Popen('cp -r ./scf/'+str(prefix)+'.save ./GW/wfnfiq/',shell=True)
        except FileNotFoundError:
            print('No DFT save file found')
            print('Run scf first')
        self.set_home()
    def prepare_link(self):
        self.set_work()
        sp.Popen('ln -s ./GW/wfn/wfn.cplx  ./GW/epsilon/WFN',shell=True)
        sp.Popen('ln -s ./GW/wfnq/wfnq.cplx ./GW/epsilon/WFNq',shell=True)
        sp.Popen('ln -s ./GW/wfn/vxc.dat  ./GW/sigma/vxc.dat',shell=True)
        sp.Popen('ln -s ./GW/wfn/rho.cplx ./GW/sigma/RHO',shell=True)
        sp.Popen('ln -s ./GW/wfn/wfn.cplx ./GW/sigma/WFN_inner',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat ./GW/sigma',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat ./GW/sigma',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat.h5 ./GW/sigma',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat.h5 ./GW/sigma',shell=True)
        sp.Popen('ln -s ./GW/wfn/wfn.cplx ./GW/kernel/WFN_co',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat ./GW/kernel',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat ./GW/kernel',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat.h5 ./GW/kernel',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat.h5 ./GW/kernel',shell=True)
        sp.Popen('ln -s ./GW/wfn/wfn.cplx ./GW/absorption/WFN_co',shell=True)
        sp.Popen('ln -s ./GW/wfnfi/wfn.cplx ./GW/absorption/WFN_fi',shell=True)
        sp.Popen('ln -s ./GW/wfnqfi/wfn.cplx ./GW/absorption/WFNq_fi',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/kernel/bsedmat ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/kernel/bsexmat ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/epsilon/eps0mat.h5 ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/epsilon/epsmat.h5 ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/kernel/bsemat.h5 ./GW/absorption',shell=True)
        sp.Popen('ln -s ./GW/sigma/sigma_hp.log ./GW/sig2wan',shell=True)
        self.set_home()
    @property
    def GW_k(self):
        k=np.zeros((self.nk1*self.nk2*self.nk3,4),dtype=float)
        kx=[1,0,0]
        ky=[0,1,0]
        kz=[0,0,0]
        h=np.linspace(0.0,1,self.nk1,endpoint=False)
        k=np.linspace(0.0,1,self.nk2,endpoint=False)
        l=np.linspace(0.0,1,self.nk3,endpoint=False)
        k=k_mesh(h,k,l,kx,ky,kz)
        return(np.array(k))
