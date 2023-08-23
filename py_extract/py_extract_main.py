import numpy as np
#import scipy
import argparse
from py_run import *
from py_prepare import *
from default import *
from pp import *
import os

class py_input:
    """This code builds input files for quantum espresso and EPW. The default values are provided. """
    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir '+self.system)

	######################################################################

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
        self.default_ph_input=default_ph_input
    def set_values(self,type_input):

	##############################################################################
	# Fill default keys with values provided by user 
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
 
        self.prefix=self.default_pw_control['prefix']
        self.pseudo=self.default_pw_atomic_species['pseudo']

	##############################################################################

    def write_scf(self,control={},system={},electrons={},ions={},cell={},iondynamics=False,celldynamics=False,name='scf'):
        self.iondynamics=iondynamics
        self.celldynamics=celldynamics

        with open(str(name)+'.in','w') as f:
            f.write('&CONTROL\n')
            for key in self.default_pw_control.keys():
                if(key not in control.keys()):
                    f.write(str(key)+' = '+str(self.default_pw_control[key]))
                    f.write('\n')
            for key in control.keys():
                    f.write(str(key)+' = '+str(control[key]))
                    f.write('\n')                        

            f.write('/\n')
            f.write('&SYSTEM\n')
            for key in self.default_pw_system.keys():
                if(key not in system.keys()):
                    f.write(str(key)+' = '+str(self.default_pw_system[key]))
                    f.write('\n')
            for key in system.keys():
                    f.write(str(key)+' = '+str(system[key]))
                    f.write('\n')

            f.write('/\n')

            f.write('&ELECTRONS\n')
            for key in self.default_pw_electrons.keys():
                if(key not in electrons.keys()):
                    f.write(str(key)+' = '+str(self.default_pw_electrons[key]))
                    f.write('\n')
            for key in electrons.keys():
                    f.write(str(key)+' = '+str(electrons[key]))
                    f.write('\n') 
            f.write('/\n')

            if(self.iondynamics==True):
                f.write('&IONS\n') 
                for key in self.default_pw_ions.keys():
                    if(key not in ions.keys()):
                        f.write(str(key)+' = '+str(self.default_pw_ions[key]))
                        f.write('\n')
                for key in ions.keys():
                        f.write(str(key)+' = '+str(ions[key]))
                        f.write('\n')
                f.write('/\n')
            if(self.celldynamics==True):
                f.write('&CELL\n') 
                for key in self.default_pw_cell.keys():
                    if(key not in cell.keys()):
                        f.write(str(key)+' = '+str(self.default_pw_cell[key]))
                        f.write('\n')
                for key in cell.keys():
                        f.write(str(key)+' = '+str(cell[key]))
                        f.write('\n')
                f.write('/\n')
            f.write('ATOMIC_SPECIES\n')
            for i in range(len(self.default_pw_atomic_species['atomic_species'])):
                for key in self.default_pw_atomic_species.keys():
                    f.write(str(self.default_pw_atomic_species[key][i]))
                    f.write(' ')
                f.write('\n')

            f.write('ATOMIC_POSITIONS ')
            f.write(self.default_pw_atomic_positions['type'])
            f.write('\n')

            for i in range(self.default_pw_atomic_positions['num']):
                f.write(self.default_pw_atomic_positions['atoms'][i])
                f.write(' ')
                for j in range(3):
                    f.write(str((self.default_pw_atomic_positions['atomic_pos'][i,j])))
                    f.write(' ')
                f.write('\n')
            f.write('\n')

            f.write('K_POINTS ')
            f.write(self.default_pw_kpoints['type'])
            if(self.default_pw_kpoints['type']!='automatic'):
                f.write('\n')
                f.write(str(len(self.default_pw_kpoints['kpoints'])))

            f.write('\n')
            for i in range(len(self.default_pw_kpoints['kpoints'])):
                for j in range(len(np.array(self.default_pw_kpoints['kpoints'])[i,:])):
                    f.write(str(np.array(self.default_pw_kpoints['kpoints'])[i,j]))
                    f.write(' ')
                if(self.default_pw_kpoints['type']=='automatic'):
                    for j in range(3):
                        f.write(str(np.array(self.default_pw_kpoints['shift'])[i,j]))
                        f.write(' ')

                f.write('\n')
            f.write('\n')
            if(int(self.default_pw_system['ibrav'])==0):
                f.write('CELL_PARAMETERS ')
                f.write(self.default_pw_cell_parameters['type']+'\n')
                for i in range(len(np.array(self.default_pw_cell_parameters['vec'])[:,0])):
                    for j in range(len(np.array(self.default_pw_cell_parameters['vec'])[0,:])):

                        f.write(str(np.array(self.default_pw_cell_parameters['vec'])[i,j])+'\n')
        f.close()

    def write_ph(self,phonons={},name='ph'):
        with open(str(name)+'.in','w') as f:

            f.write('&inputph\n')
            for key in self.default_ph_input.keys():
                if(key not in phonons.keys()):
                    f.write(str(key)+' = '+str(self.default_ph_input[key]))
                    f.write('\n')
            for key in phonons.keys():
                    f.write(str(key)+' = '+str(phonons[key]))
                    f.write('\n')
            f.write('/')
            
        f.close()

    def write_q2r(self,q2r={},name='q2r'):
        with open(str(name)+'.in','w') as f:

            f.write('&input\n')
            for key in q2r.keys():
                    f.write(str(key)+' = '+str(q2r[key]))
                    f.write('\n')
            f.write('/')
            
        f.close()

    def write_epw(self,epwin={},name='epw'):
        with open(str(name)+'.in', 'w') as f:
            f.write('&inputepw')
            f.write('\n')
 
            for key in self.default_epw_input.keys():
                if(key not in epwin):
                    if(key=='mass'):
                        for i in range(len(self.default_epw_input[key])):
                            f.write('amass('+str(i+1)+') = '+str(self.default_epw_input[key][i]))
                            f.write('\n')
                    else:

                        f.write(str(key)+' = '+str(self.default_epw_input[key]))
                        f.write('\n')

            for key in epwin.keys():
                    if(key=='wdata'):
                        for i in range(len(epwin[key])):
                            f.write('wdata('+str(i+1)+') = '+epwin[key][i])
                            f.write('\n')
                    elif(key=='proj'):
                        for i in range(len(epwin[key])):
                            f.write('proj('+str(i+1)+') = '+epwin[key][i])
                            f.write('\n')
                    else:
                        f.write(str(key)+' = '+str(epwin[key]))
                        f.write('\n')
            f.write('/\n')
 

    def scf(self,control={},system={},electrons={},ions={},cell={},
            kpoints={},cell_parameters={},name='scf'):
        from k_gen import k_mesh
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
        from k_gen import k_mesh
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
        self.write_scf(control=control,system=system,electrons=electrons,ions=ions,cell=cell,name=name)
        self.set_home()

    def pp(self):

        self.set_work()
        os.chdir('./epw')
        print('current pwd',os.getcwd(),self.default_pw_control['prefix'])
        run_pp(self.default_pw_control['prefix'])
#	self.set_home()



    def set_home(self):
        os.chdir(self.home)

    def set_work(self):
        os.chdir(self.home+'/'+self.system)
 
    def filkf(self,path=[[0.5,0.0,0.5],
        [0,0,0],[0.5,0.25,0.75],[0,0,0]],length=[10,10,10],name='LGX.txt'):
        
        from k_gen import k_path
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



    def prepare(self,procs,type_run='scf'):
        self.prepare=py_prepare(self.prefix,self.pseudo)
        if(type_run=='scf'):
            self.set_work()
            self.prepare.scf()
            self.set_home()
        elif(type_run=='nscf'):
            self.set_work()
            self.prepare.nscf()
            self.set_home()	
        elif(type_run=='bs'):
            self.set_work()
            self.prepare.bs()
            self.set_home()	
 
        elif(type_run=='ph'):
            self.set_work()
            self.prepare.ph()
            self.set_home()
        elif(type_run=='epw1'):
            self.set_work()
            self.prepare.epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.prepare.epw2()
            self.set_home()


    def run(self,procs,type_run='scf'):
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
            self.run_QE.run_epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.run_QE.run_epw2()
            self.set_home()
