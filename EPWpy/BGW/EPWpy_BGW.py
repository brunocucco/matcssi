import numpy as np
import subprocess as sp
import os
from utilities.set_files import *
from utilities.write_files import *
from default import *
from utilities.k_gen import *
from utilities.Band import *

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
        self.default_BGW_epsilon['number_bands']=self.nbnd_co
        if(self.nbnd_co == None):
            print('Manually set the number of bands in epsilon')
            self.default_BGW_epsilon['number_bands']=default_BGW_init['nbnd']
        self.default_pw_control['calculation']='\'bands\''
        self.prepare_link()
        for key in GW.keys():
            if(key in self.default_BGW_init.keys()):
                self.default_BGW_init[key]=GW[key]         
            

    def epsilon(self,epsilon={},type_calc=1):
        """prepare epsilon calculation"""
        if (type_calc==1):
            print('Preparing ESPRESSO files, else use type_calc=2')
            self.prepare_wfn(kpoints={'grid':self.default_BGW_init['grid_co']}) 
            self.prepare_wfnq(kpoints={'grid':self.default_BGW_init['grid_co'],
                                       'shift':self.default_BGW_init['shift']}) 
            self.prepare_wfnfi(kpoints={'grid':self.default_BGW_init['grid_fi']}) 
        self.set_work()
        print('shifted grid',self.shift, self.GW_k[0,:3])
        for i in range(len(self.GW_k[:,0])):
            for l in range(3):
                self.GW_k[i,l]="{:.8f}".format(self.GW_k[i,l])
                 
        self.GW_ks=self.GW_k
        self.GW_ks[0,:3] +=self.shift 
        self.write_epsilon(epsilonin=epsilon)
        sp.Popen('cp -r epsilon.inp GW/epsilon',shell=True)        
        self.set_home()    
    def sigma(self,sigma={}):
        """prepare sigma calculation"""
        self.set_work()
        (self.nk1,self.nk2,self.nk3)=self.default_BGW_init['grid_co']
        self.default_BGW_sigma['band_index_min']=1
        self.default_BGW_sigma['band_index_max']=self.default_BGW_epsilon['number_bands']

        for key in sigma.keys():    
            self.default_BGW_sigma[key]=sigma[key]
        self.write_sigma()
        self.default_BGW_sig2wan['nbands']=self.default_BGW_sigma['band_index_max']-self.default_BGW_sigma['band_index_min']
        self.default_BGW_sig2wan['ib_start']=self.default_BGW_sigma['band_index_min']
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
        self.default_BGW_pw2bgw['wfng_nk1']=self.nk1
        self.default_BGW_pw2bgw['wfng_nk2']=self.nk2
        self.default_BGW_pw2bgw['wfng_nk3']=self.nk3
                        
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
        self.shift=np.array(kpoints['shift'])
        self.GW_k[0,:3] += np.array(kpoints['shift'])
        self.default_pw_kpoints['kpoints']=self.GW_k
        self.default_pw_kpoints['kpoints'][:,:3] +=np.array(kpoints['shift'])
        self.default_pw_kpoints['kpoints_type']='crystal'
        self.default_BGW_pw2bgw['wfng_nk1']=self.nk1
        self.default_BGW_pw2bgw['wfng_nk2']=self.nk2
        self.default_BGW_pw2bgw['wfng_nk3']=self.nk3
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
        self.default_BGW_pw2bgw['wfng_nk1']=self.nk1
        self.default_BGW_pw2bgw['wfng_nk2']=self.nk2
        self.default_BGW_pw2bgw['wfng_nk3']=self.nk3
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
        cwd=os.getcwd()
        sp.Popen('ln -s '+cwd+'/GW/wfn/wfn.cplx    '+cwd+'/GW/epsilon/WFN',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfnq/wfn.cplx  '+cwd+'/GW/epsilon/WFNq',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfn/vxc.dat     '+cwd+'/GW/sigma/vxc.dat',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfn/rho.cplx    '+cwd+'/GW/sigma/RHO',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfn/wfn.cplx    '+cwd+'/GW/sigma/WFN_inner',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat '+cwd+'/GW/sigma',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat  '+cwd+'/GW/sigma',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat.h5 '+cwd+'/GW/sigma',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat.h5 '+cwd+'/GW/sigma',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfn/wfn.cplx '+cwd+'/GW/kernel/WFN_co',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat '+cwd+'/GW/kernel',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat '+cwd+'/GW/kernel',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat.h5 '+cwd+'/GW/kernel',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat.h5 '+cwd+'/GW/kernel',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfn/wfn.cplx '+cwd+'/GW/absorption/WFN_co',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfnfi/wfn.cplx '+cwd+'/GW/absorption/WFN_fi',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/wfnqfi/wfn.cplx '+cwd+'/GW/absorption/WFNq_fi',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/kernel/bsedmat '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/kernel/bsexmat '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/eps0mat.h5 '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/epsilon/epsmat.h5 '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/kernel/bsemat.h5 '+cwd+'/GW/absorption',shell=True)
        sp.Popen('ln -s '+cwd+'/GW/sigma/sigma_hp.log '+cwd+'/GW/sig2wan',shell=True)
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
    @property
    def nbnd_co(self):
        self.set_work()
        try:
            Bands=extract_band_scf('GW/wfn/wfn.out')
            return(len(Bands[0,:])-1)
        except FileNotFoundError:
            return(None)
        self.set_home()
