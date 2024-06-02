import numpy as np
#import scipy
import os
from utilities.set_files import *
from utilities.constants import *
from utilities.kramers_kronig import *

class py_analysis:
    "analysis routine for EPW_py"
    def __init__(self,data):    
        self.data=data


    @property
    def alpha(self):

        self.set_work()

        try:
            T=self.temp#default_epw_input['temps']
        except ValueError:

            print('key not found')

        if(self.type_run=='indabs'):

            eps=np.loadtxt('epw/epsilon2_indabs_'+str(T)+'K.dat')

        if(self.type_run=='qdabs'):

            eps=np.loadtxt('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat')

        if(self.type_run=='dirabs'):

            eps=np.loadtxt('epw/epsilon2_dirabs_'+str(T)+'K.dat')
 
        alpha=eps[:,0]*eps[:,1]/(hbar*c*self.nr)

        self.set_home()

        return(alpha)
        
    @property
    def eps1(self):
        self.set_work()    
        T=self.temp

        if(self.type_run=='indabs'):
            _,eps_real,_,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K.dat',self.eps0,100)
        if(self.type_run=='qdabs'):
            _,eps_real,_,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat',self.eps0,100)
        if(self.type_run=='dirabs'):                                                                                                
            _,eps_real,_,_=calc_epr_real('epw/epsilon2_dirabs_'+str(T)+'K.dat',self.eps0,100)
        self.set_home()
        return(eps_real)

    @property
    def nr(self,type_run='indabs'):

        self.set_work()

        T=self.temp#default_epw_input['temps']

        if(self.type_run=='indabs'):
            nr,eps_real,_,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K.dat',self.eps0,100)
        if(self.type_run=='qdabs'):
            nr,eps_real,_,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat',self.eps0,100)
        if(self.type_run=='dirabs'):
            nr,eps_real,_,_=calc_epr_real('epw/epsilon2_dirabs_'+str(T)+'K.dat',self.eps0,100)
        self.set_home()

        return(nr)
    @property
    def eps2(self,type_run='indabs'):

        self.set_work()

        T=self.temp#default_epw_input['temps']

        if(self.type_run=='indabs'):
            _,_,eps2,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K.dat',self.eps0,100)
        if(self.type_run=='qdabs'):
            _,_,eps2,_=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat',self.eps0,100)
        if(self.type_run=='dirabs'):
            _,_,eps2,_=calc_epr_real('epw/epsilon2_dirabs_'+str(T)+'K.dat',self.eps0,100)
        self.set_home()

        return(eps2)

    @property
    def omega(self,type_run='indabs'):

        self.set_work()
        T=self.temp#default_epw_input['temps']
        if(self.type_run=='indabs'):
            _,_,_,omega=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K.dat',self.eps0,100)
        if(self.type_run=='qdabs'):
            _,_,_,omega=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat',self.eps0,100)
        if(self.type_run=='dirabs'):
            _,_,_,omega=calc_epr_real('epw/epsilon2_indabs_'+str(T)+'K_'+self.default_epw_input['meshnum']+'.dat',self.eps0,100)
        self.set_home()

        return(omega)

    @property
    def inv_tau(self):
        self.set_work()
        T=self.temp

        inv_tau=np.loadtxt('epw/inv_tau.fmt')
        inv_tau[:,3]=inv_tau[:,3]*13.6
        inv_tau[:,4]=inv_tau[:,4]*20670.6944033

        self.set_work()

        return(inv_tau)
    
    @property
    def abs_calc(self):
        system=self.system
        prefix=self.prefix

        fileimag =str(os.getcwd())+'/'+f"{system}/eps/epsi_{prefix}.dat"
        filereal =str(os.getcwd())+'/'+f"{system}/eps/epsr_{prefix}.dat"
        Ei, xi, yi, zi = np.loadtxt(fileimag, usecols=[0, 1, 2, 3], unpack=True,skiprows=2)
        Er, xr, yr, zr = np.loadtxt(filereal, usecols=[0, 1, 2, 3], unpack=True,skiprows=2)
        Im = (xi+yi+zi)/3
        Re = (xr+yr+zr)/3
        def abs(Er,Im,Re):
            h_cut = 6.58211915561E-16 # eV*s
            c = 299792458 # m/s
            delta = (np.sqrt(Re**2 + Im**2) - Re)#/2
            abs = (np.sqrt(2)/(h_cut*c))*Er*np.sqrt(delta)
            return abs
        output = open(str(os.getcwd())+'/'+f"{system}/eps/abs.dat", 'w')
        for i in range(0,len(Er),1):
            coef = abs(Er[i],Im[i],Re[i])
            print(Er[i],coef,file = output)
        output.close()

    def set_home(self):
        os.chdir(self.home)

    def set_work(self):
        os.chdir(self.home+'/'+self.system)
 
