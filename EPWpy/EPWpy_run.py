import numpy as np
import os
import subprocess as sp


class py_run:
    def __init__(self,procs,env,code):
        self.procs=procs
        self.env=env
        self.code=code
        self.serial=False

    def run_scf(self,folder='./scf',name='scf'):
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        os.chdir(folder)
        
        print("running scf with "+str(nk)+' k and '+str(nt)+" tasks")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
 
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
        if(self.serial):
            p1.wait()

    def run_nscf(self,folder='./nscf',name='nscf'):
        namein = name+'.in'
        nameout = name+'.out'
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        os.chdir(str(folder))       
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
 
        print("running nscf with "+str(nk)+' k and '+str(nt)+" tasks")
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
        if(self.serial):
            p1.wait()
 
    def run_bs(self,folder='./bs',name='bs'):
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        os.chdir(str(folder))
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
        print("running bands with "+str(nk)+' k and '+str(nt)+" tasks")
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
 
    def run_ph(self,folder='./ph',name='ph'):
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        os.chdir(folder)
        print("running ph with "+str(nk)+' k and '+str(nt)+" tasks")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='ph.x -pd .true. -nk '+str(nk)+' -nt '+str(nt)+' -in '
 
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
 
    def run_epw1(self,folder='./epw',name='epw1'):
        nk=int(self.procs)
        os.chdir(folder)
        print("running epw with "+str(nk)+' k and ')
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
 
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

    def run_epw2(self,folder='./epw',name='epw2'):
        nk=int(self.procs)
        os.chdir(folder)
        print("running epw with "+str(nk)+' k and ')

        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
 
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
 
    def run_epw3(self,folder='./epw',name='epw3'):
        nk=int(self.procs)
        os.chdir(folder)
        print("running epw with "+str(nk)+' k and ')
 
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
 
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

    # Bruno addition#
    def run_zg(self,folder='./zg',name = 'zg'):
        os.chdir(folder)
        print("running ZG")
        #sp.Popen('tail -f zg.out',shell=True)
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='zg.x -in '

        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()


    def run_q2r(self,folder='./ph', name='q2r'):
        os.chdir(folder)
        print("running q2r")

        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='q2r.x -in '
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()



    def run_eps(self,folder='./eps',name='eps'):
        os.chdir(folder)
        print("running dielectric function calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epsilon_gaus.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

        #sp.Popen('tail -f eps.out',shell=True)
    ############
    #### Shashi ######
    def run_nscf_tetra(self,folder='./nscf_tetra',name='nscf'):
        namein = name+'.in'
        nameout = name+'.out'
        nt,nk=self.set_processors(self.procs)
        nt=int(nt)
        nk=int(nk)
        os.chdir(str(folder))       
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='pw.x -nk '+str(nk)+' -nt '+str(nt)+' -in '
 
        print("running nscf with "+str(nk)+' k and '+str(nt)+" tasks")
        if (self.env !='mpirun'):
            p1=self.runner()

        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
        if(self.serial):
            p1.wait()
    
    def run_bands(self,folder='./bs',name='bands'):
        os.chdir(folder)
        print("running post-proc bands")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='bands.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

    def run_matdyn(self,folder='./ph',name='matdyn'):
        os.chdir(folder)
        print("running phonon bands calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='matdyn.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()

    def run_dos(self, type_run='nscf_tetra', folder='./nscf_tetra',name='dos'):
        if type_run=='nscf':
            folder = './nscf'
        else:
            folder = './nscf_tetra'
        os.chdir(folder)
        print("running electron DOS calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='dos.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
            
    def run_pdos(self, type_run='nscf_tetra', folder='./nscf_tetra',name='pdos'):
        if type_run=='nscf':
            folder = './nscf'
        else:
            folder = './nscf_tetra'
        os.chdir(folder)
        print("running electron PDOS calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='projwfc.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
            
    def run_fbw(self,folder='./fbw',name='fbw'):
        nk=int(self.procs)
        os.chdir(folder)
        print("running FBW calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
            
    def run_fbw_mu(self,folder='./fbw_mu',name='fbw_mu'):
        nk=int(self.procs)
        os.chdir(folder)
        print("running FBW+mu calculation")
        self.filein=name+'.in'
        self.fileout=name+'.out'
        self.util='epw.x -nk '+str(nk)+' -in '
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
            
       ################  

    def run_wannier(self,folder='./wannier',name='win'):
        os.chdir(folder)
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
        self.util='pw2wannier90.x -in'
        self.runner()
        self.filein=name
        self.util='wannier90.x'
        self.runner()
        self.serial=serial

    def run_pw2bgw(self,folder=' ',name=None):
        os.chdir(folder)
        if(name !=None):
            pw2bgw=name
        else:
            pw2bgw=self.prefix
        print("running pw2bgw")
        self.filein=pw2bgw+'.pw2bgw'
        self.fileout=pw2bgw+'.out'
        self.util='pw2bgw.x -in'
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+self.procs
            p1=self.runner()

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
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
  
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
        if (self.env !='mpirun'):
            p1=self.runner()
        else:
            self.env=str(self.env)+' -np '+str(self.procs)
            p1=self.runner()
 
    def runner(self):
        
        print(self.env+' '+self.code+'/'+self.util+' '+self.filein+' > '+self.fileout)
        p1=sp.Popen(self.env+' '+self.code+'/'+self.util+' '+self.filein+' > '+self.fileout,shell=True)

        if(self.serial):
            p1.wait()
        return(p1)

    def set_processors(self,procs):
        if(np.sqrt(procs)%2==0):
            return(np.sqrt(procs),np.sqrt(procs))
        else:
            return(1,procs)					



