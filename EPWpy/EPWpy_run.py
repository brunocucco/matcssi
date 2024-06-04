import numpy as np
import os
import subprocess as sp


class py_run:
    """ This is the run class of EPWpy which provides acces to running QE and BGW"""

    def __init__(self,procs,env,code):
        self.procs=procs
        self.env=env
        self.code=code
        self.serial=True

    def run_scf(self,folder='./scf',name='scf'):
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        self.dir=folder 
        print("running scf with "+str(nk)+' nk and '+str(nt)+" tasks")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
        self.runner()


    def run_nscf(self,folder='./nscf',name='nscf'):
        namein = name+'.in'
        nameout = name+'.out'
        self.dir=folder 
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
        print("running nscf with "+str(nk)+' nk and '+str(nt)+" tasks")
        self.runner()

    def run_bs(self,folder='./bs',name='bs'):
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        self.dir=folder 
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
        print("running bands with "+str(nk)+' nk and '+str(nt)+" tasks")
        self.runner()

    def run_ph(self,folder='./ph',name='ph'):
        """ Runner for phonon """
        self.dir=folder 
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        print("running ph with "+str(nk)+' k and '+str(nt)+" tasks")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='ph.x -pd .true. -nk '+str(nk)+' -nt '+str(nt)+' -in '
        self.runner()

    def run_epw1(self,folder='./epw',name='epw1'):
        """ Runner for epw1 """
        self.dir=folder 
        nk=int(self.procs)
        print("running epw with "+str(nk)+' k')
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
        self.runner()

    def run_epw2(self,folder='./epw',name='epw2'):
        """ Runner for epw2 """
        self.dir=folder 
        nk=int(self.procs)
        print("running epw with "+str(nk)+' k')

        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
        self.runner()
 
    def run_epw3(self,folder='./epw',name='epw3'):
        """ Runner for epw3 """
        self.dir=folder 
        nk=int(self.procs)
        print("running epw with "+str(nk)+' k')
 
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
        self.runner()
    
    def run_zg(self,folder='./zg',name = 'zg'):
        """ Runner for ZG """
        self.dir=folder 
        print("running ZG")
        #sp.Popen('tail -f zg.out',shell=True)
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='zg.x -in '
        self.runner()

    def run_q2r(self,folder='./ph', name='q2r'):
        """ Runner for q2r """
        self.dir=folder 
 
        print("running q2r")

        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='q2r.x -in'
        self.runner()

    def run_eps(self,folder='./eps',name='eps'):
        """ Runner for epsilon """
        self.dir=folder 
        print("running dielectric function calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epsilon_gaus.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

    ############
    #### Shashi & Jack ######
    def run_nscf_tetra(self,folder='./nscf_tetra',name='nscf'):
        namein = name+'.in'
        nameout = name+'.out'
        nt, nk = self.set_processors(self.procs)
        nt = int(nt)
        nk = int(nk)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
 
        print("running nscf with "+str(nk)+' nk and '+str(nt)+" tasks")
        p1 = self.runner()
        if(self.serial):
            p1.wait()
    
    def run_bands(self,folder='./bs',name='bands'):
        """ Runner for bands """
        self.dir = folder 
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'bands.x -in'
        print("running post-proc bands")
        self.runner()
        
    def run_nscf2supercond(self,folder='./nscf',name='nscf2supercond'):
        """ Runner for nscf2supercond """
        self.dir = folder 
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = '../EPW/bin/nscf2supercond.x -in'
        print("running nscf2supercond to extract eigen energies")
        self.runner()

    def run_matdyn(self, folder='./ph', name='matdyn'):
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'matdyn.x -in'
        print("running phonon bands calculation")
        p1 = self.runner()
        
    def run_phdos(self, folder='./ph', name='phdos'):
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'matdyn.x -in'
        print("running phonon dos calculation")
        p1 = self.runner()

    def run_dos(self, type_run='nscf_tetra', folder='./nscf_tetra', name='dos'):
        if type_run == 'nscf':
            folder = './nscf'
        else:
            folder = './nscf_tetra'

        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'dos.x -in'
        print("running electron DOS calculation")
        p1 = self.runner()
            
    def run_pdos(self,type_run='nscf_tetra',folder='./nscf_tetra',name='pdos'):
        if type_run=='nscf':
            folder = './nscf'
        else:
            folder = './nscf_tetra'

        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'projwfc.x -in'
        print("running electron PDOS calculation")
        p1 = self.runner()
            
    def run_fbw(self, folder='./fbw', name='fbw'):
        nk = int(self.procs)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'epw.x -nk '+str(nk)+' -in '
        print("running FBW calculation")
        p1 = self.runner()
            
    def run_fbw_mu(self, folder='./fbw_mu', name='fbw_mu'):
        nk = int(self.procs)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'epw.x -nk '+str(nk)+' -in '
        print("running FBW+mu calculation")
        p1 = self.runner()
        
    def run_epw_outerbands(self, folder='./epw_outerbands', name='epw_outerbands'):
        nk = int(self.procs)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'epw.x -nk '+str(nk)+' -in '
        print("running epw calculation with Coulomb correction")
        p1 = self.runner()
        
    def run_nesting(self, folder='./nesting', name='nesting'):
        nk = int(self.procs)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'epw.x -nk '+str(nk)+' -in '
        print("running nesting function calculation")
        p1 = self.runner()
        
    def run_phselfen(self, folder='./phselfen', name='phselfen'):
        nk = int(self.procs)
        self.dir = folder
        self.filein = name+'.in'
        self.fileout = name+'.out'
        self.util = 'epw.x -nk '+str(nk)+' -in '
        print("running phonon selfenenergy calculation")
        p1 = self.runner()
            
       ################  

    def run_wannier(self,folder='./wannier',name='win'):
        """ Runner for Wannier """
        self.dir=folder 
        name=name.replace('\'','')
        print("running wannier90")

        self.filein=name+'.win'
        self.fileout=name+'.wout'
        self.util='wannier90.x -pp '
        #if (self.env !='mpirun'):
        serial=self.serial
        self.serial=True
        p1=self.runner()
        self.filein=name+'.pw2wan'
        self.fileout=name+'.pw2wan.out'
        self.util='pw2wannier90.x -pd .true. -in'
        self.runner()
        self.filein=name
        self.util='wannier90.x'
        self.runner()
        self.serial=serial
        self.runner()

    def run_pw2bgw(self,folder=' ',name=None):
        """ Runner for pw2BGW """
        self.dir=folder 
 
        if(name !=None):
            pw2bgw=name
        else:
            pw2bgw=self.prefix
        print("running pw2bgw")
        self.filein=pw2bgw+'.pw2bgw'
        self.fileout=pw2bgw+'.out'
        self.util='pw2bgw.x -in'
        self.runner()

    def run_epsilon(self,folder=' ',name=None, flavor='cplx'):

        os.chdir(folder)
        if(name !=None):
            eps_file=name
        else:
            eps_file='epsilon'
        print("running epsilon BGW")

        self.filein=eps_file+'.inp'
        self.fileout=eps_file+'.out'
        self.util='epsilon.'+str(flavor)+'.x -in'
        self.runner()
 
    def run_sigma(self,folder=' ',name=None,flavor='cplx'):
        os.chdir(folder)

        if(name !=None):
            eps_file=name
        else:
            eps_file='sigma'

        print("running sigma BGW")

        self.filein=eps_file+'.inp'
        self.fileout=eps_file+'.out'
        self.util='sigma.'+str(flavor)+'.x -in'
        self.runner()

    def runner(self):
        """ Main runner """
        os.chdir(self.dir)

        cmd = None
        if self.env:
            cmd = f'{self.env} -np {self.procs} {self.code}/{self.util} {self.filein} > {self.fileout}'
        else:
            cmd = f'{self.code}/{self.util} {self.filein} > {self.fileout}'

        print(cmd)
        print(os.getcwd())
        p1=sp.Popen(cmd, shell=True)

        if(self.serial):
            p1.wait()
        return(p1)

    def set_processors(self,procs):
        if(np.sqrt(procs)%2==0):
            return(np.sqrt(procs),np.sqrt(procs))
        else:
            return(1,procs)                    
