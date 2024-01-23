import numpy as np
import os
import subprocess as sp
from set_files import*


class py_prepare(set_dir):

    def __init__(self,prefix,pseudo):
        #print('initialized')
        self.prefix=prefix
        self.pseudo=pseudo  
    def prepare_scf(self):
        print(self.prefix)		
       # self.set_work()
        self.makedir('scf')
        os.system('cp scf.in ./scf')
       # self.set_home()
    def prepare_nscf(self):
        #self.set_work()
        self.makedir('nscf')
        os.system('cp nscf.in ./nscf')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./nscf')
        #self.set_home()
    def prepare_bs(self):
       # self.set_work()
        self.makedir('bs')
        os.system('cp bs.in ./bs')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./bs')
        #self.set_home()
    def prepare_ph(self):
      #  self.set_work()
        self.makedir('ph')
        os.system('cp ph.in ./ph')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./ph')
       # self.srt_home()
    def prepare_q2r(self):
        os.system('cp q2r.in ./ph')
    def prepare_bands(self):
        os.system('cp bands.in ./bs')
    def prepare_zg(self):
        self.makedir('zg')
        os.system('cp zg.in ./zg')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./zg')
        os.system('cp -r ./ph/_ph0 ./zg')
        os.system('cp ./ph/*.fc ./zg')
        os.system('cp ./scf/scf.in ./zg')
    def prepare_eps(self):
        self.makedir('eps')
        os.system('cp eps.in ./eps')
        os.system('cp -r ./nscf/'+str(self.prefix)+'.save ./eps')
        os.system('cp -r ./nscf/*wfc* ./eps')
    def prepare_epw1(self):
        #self.set_work()
        self.makedir('epw')

        sp.Popen('cp -r ./nscf/'+str(self.prefix)+'.save ./epw',shell=True)
        sp.Popen('cp -r epw1.in ./epw',shell=True)
        sp.Popen('cp -r ./ph/_ph0'+' ./epw/',shell=True)
        sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dyn* ./epw',shell=True)
        sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dvscf* ./epw',shell=True)
        sp.Popen('cp -r LGX.txt ./epw',shell=True).wait()
        #self.set_home()
    def prepare_epw2(self): 
     #   self.set_work()
        #print(os.getcwd())
        sp.Popen('cp epw2.in ./epw',shell=True)
 #       self.set_home()
    def prepare_epw3(self, filename='epw3'):
     #   self.set_work()
        #print(os.getcwd())
        sp.Popen('cp '+filename+'.in ./epw',shell=True)
 #       self.set_home()
#
    def prepare_wannier(self):
        self.makedir('wannier')
        print('cp -r ./nscf/'+str(self.prefix)+'.save ./wannier')
        sp.Popen('cp -r ./nscf/'+str(self.prefix)+'.save ./wannier',shell=True)
        sp.Popen('cp -r '+str(self.prefix)+'.win ./wannier',shell=True)
        sp.Popen('cp -r '+str(self.prefix)+'.pw2wan ./wannier',shell=True)
 

    def pp(self):
        from pp import run_pp
        run_pp(self.default_pw_control['prefix'])

    def makedir(self,filein):
        try:
            os.mkdir(filein)
        except OSError:
            pass 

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


    ##### Shashi ####
    def write_bands(self,bands={},name='bands'):
        with open(str(name)+'.in','w') as f:

            f.write('&bands\n')
            for key in self.default_PW_bands_input.keys():
                if(key not in bands.keys()):
                    f.write(str(key)+' = '+str(self.default_PW_bands_input[key]))
                    f.write('\n')
            for key in bands.keys():
                    f.write(str(key)+' = '+str(bands[key]))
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

