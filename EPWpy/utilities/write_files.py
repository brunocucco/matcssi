import numpy as np
import os
#from os import *

class write_files:
   
    def __init__(self,write):

        self.write=write
    
    def write_scf(self,control={},system={},electrons={},ions={},cell={},name='scf'):
     
        with open(str(name)+'.in','w') as f:

            f.write('&CONTROL\n')

            for key in self.pw_control.keys():
                if(key not in control.keys()):
                    f.write(str(key)+' = '+str(self.pw_control[key]))
                    f.write('\n')
            for key in control.keys():
                    f.write(str(key)+' = '+str(control[key]))
                    f.write('\n')                        

            f.write('/\n')
            f.write('&SYSTEM\n')
            for key in self.pw_system.keys():
                if(key not in system.keys()):
                    if(self.pw_system[key] != None):
                        f.write(str(key)+' = '+str(self.pw_system[key]))
                        f.write('\n')
            for key in system.keys():
                    f.write(str(key)+' = '+str(system[key]))
                    f.write('\n')

            f.write('/\n')

            f.write('&ELECTRONS\n')
            for key in self.pw_electrons.keys():
                if(key not in electrons.keys()):
                    f.write(str(key)+' = '+str(self.pw_electrons[key]))
                    f.write('\n')
            for key in electrons.keys():
                    f.write(str(key)+' = '+str(electrons[key]))
                    f.write('\n') 
            f.write('/\n')

            if(self.iondynamics==True):
                f.write('&IONS\n') 
                for key in self.pw_ions.keys():
                    if(key not in ions.keys()):
                        f.write(str(key)+' = '+str(self.pw_ions[key]))
                        f.write('\n')
                for key in ions.keys():
                        f.write(str(key)+' = '+str(ions[key]))
                        f.write('\n')
                f.write('/\n')
            if(self.celldynamics==True):
                f.write('&CELL\n') 
                for key in self.pw_cell.keys():
                    if(key not in cell.keys()):
                        f.write(str(key)+' = '+str(self.pw_cell[key]))
                        f.write('\n')
                for key in cell.keys():
                        f.write(str(key)+' = '+str(cell[key]))
                        f.write('\n')
                f.write('/\n')
            f.write('ATOMIC_SPECIES\n')
            for i in range(len(self.pw_atomic_species['atomic_species'])):
                f.write(self.pw_atomic_species['atomic_species'][i])
                f.write(' ')                
                f.write(str(self.pw_atomic_species['mass'][i]))
                f.write(' ')                
                f.write(self.pw_atomic_species['pseudo'][i])
                f.write(' ')                
                f.write('\n')
 
            f.write('ATOMIC_POSITIONS ')
            f.write(self.pw_atomic_positions['atomic_position_type'])
            f.write('\n')

            for i in range(len(self.pw_atomic_positions['atoms'])):#self.default_pw_atomic_positions['num']):
                f.write(self.pw_atomic_positions['atoms'][i])
                f.write(' ')
                for j in range(3):
                    f.write(str((self.pw_atomic_positions['atomic_pos'][i,j])))
                    f.write(' ')
                f.write('\n')
            f.write('\n')

            f.write('K_POINTS ')
            f.write(self.pw_kpoints['kpoints_type'])
            if(self.pw_kpoints['kpoints_type']!='automatic'):
                f.write('\n')
                f.write(' ')
                f.write(str(len(self.pw_kpoints['kpoints'])))

            f.write('\n')
            for i in range(len(self.pw_kpoints['kpoints'])):
                for j in range(len(np.array(self.pw_kpoints['kpoints'])[i,:])):
                    f.write(str(np.array(self.pw_kpoints['kpoints'])[i,j]))
                    f.write(' ')
                if(self.pw_kpoints['kpoints_type']=='automatic'):
                    for j in range(3):
                        f.write(str(np.array(self.pw_kpoints['shift'])[i,j]))
                        f.write(' ')

                f.write('\n')
            f.write('\n')
            if(int(self.pw_system['ibrav'])==0):
                f.write('CELL_PARAMETERS ')
                f.write(self.pw_cell_parameters['cell_type']+'\n')
                for i in range(len(np.array(self.pw_cell_parameters['lattice_vector'])[:,0])):
                    for j in range(len(np.array(self.pw_cell_parameters['lattice_vector'])[0,:])):

                        f.write(str(np.array(self.pw_cell_parameters['lattice_vector'])[i,j])+ '  ')
                    f.write('\n')
        f.close()

    def write_ph(self,phonons={},name='ph'):
        prefix=self.prefix.replace('\'','')
        self.ph_params['fildyn']='\''+str(prefix)+'.dyn\''
        with open(str(name)+'.in','w') as f:
            f.write('&inputph\n')
            for key in self.ph_params.keys():
                if(key not in phonons.keys()):
                    f.write(str(key)+' = '+str(self.ph_params[key]))
                    f.write('\n')
            for key in phonons.keys():
                f.write(str(key)+' = '+str(phonons[key]))
                f.write('\n')
            f.write('\n')
            f.write('/\n')
        
        f.close()

    def write_q2r(self,q2r={},name='q2r'):

        with open(str(name)+'.in','w') as f:
            f.write('&input\n')
            for key in q2r.keys():
                    f.write(str(key)+' = '+str(q2r[key]))
                    f.write('\n')
            f.write('/')
            
        f.close()
        
     #### Shashi ####

    def write_bands(self,bands={},name='bands'):
        with open(str(name)+'.in','w') as f:

            f.write('&BANDS\n')
            for key in self.pw_bands.keys():
                if(key not in bands.keys()):
                    f.write(str(key)+' = '+str(self.pw_bands[key]))
                    f.write('\n')
            for key in bands.keys():
                    f.write(str(key)+' = '+str(bands[key]))
                    f.write('\n')
            f.write('/')
            
    def write_nscf2supercond(self,nscf2supercond={},name='nscf2supercond'):
        with open(str(name)+'.in','w') as f:

            f.write('&BANDS\n')
            for key in self.nscf_supercond.keys():
                if(key not in nscf2supercond.keys()):
                    f.write(str(key)+' = '+str(self.nscf_supercond[key]))
                    f.write('\n')
            for key in nscf2supercond.keys():
                    f.write(str(key)+' = '+str(nscf2supercond[key]))
                    f.write('\n')
            f.write('/')

    def write_matdyn(self,matdyn={},name='matdyn'):
        with open(str(name)+'.in','w') as f:

            f.write('&input\n')
            for key in self.matdyn_input.keys():
                if (key not in matdyn.keys()):
                    if(key=='mass'):
                        for i in range(len(self.matdyn_input[key])):
                            f.write('amass('+str(i+1)+') = '+str(self.matdyn_input[key][i]))
                            f.write('\n')
                    else:
                        f.write(str(key)+' = '+str(self.matdyn_input[key]))
                        f.write('\n')
            for key in matdyn.keys():
                    f.write(str(key)+' = '+str(matdyn[key]))
                    f.write('\n')

            f.write('/\n')

            if ('dos' not in matdyn or matdyn['dos'] == '.false.'):
                f.write(str(len(self.matdyn_kpoints['kpoints'])))
                f.write('\n')
                for i in range(len(self.matdyn_kpoints['kpoints'])):
                    for j in range(len(np.array(self.matdyn_kpoints['kpoints'])[i,:])):
                        f.write(str(np.array(self.matdyn_kpoints['kpoints'])[i,j]))
                        f.write(' ')
                    f.write('\n')
        f.close()
        
        
    def write_phdos(self,phdos={},name='phdos'):
        with open(str(name)+'.in','w') as f:
            f.write('&input\n')
            for key in self.phdos_input.keys():
                if (key not in phdos.keys()):
                    if(key=='mass'):
                        for i in range(len(self.phdos_input[key])):
                            f.write('amass('+str(i+1)+') = '+str(self.phdos_input[key][i]))
                            f.write('\n')
                    else:
                        f.write(str(key)+' = '+str(self.phdos_input[key]))
                        f.write('\n')
            for key in phdos.keys():
                    f.write(str(key)+' = '+str(phdos[key]))
                    f.write('\n')

            f.write('/\n')
        f.close()

    def write_dos(self, dos={}, name='dos'):
        with open(str(name)+'.in','w') as f:
            f.write('&dos\n')
            for key in self.dos_input.keys():
                if (key not in dos.keys()):
                    f.write(str(key)+' = '+str(self.dos_input[key]))
                    f.write('\n')
            for key in dos.keys():
                    f.write(str(key)+' = '+str(dos[key]))
                    f.write('\n')

            f.write('/\n')
        f.close()
        
    def write_pdos(self, pdos={}, name='pdos'):
        with open(str(name)+'.in','w') as f:
            f.write('&projwfc\n')
            for key in self.pdos_input.keys():
                if (key not in pdos.keys()):
                    f.write(str(key)+' = '+str(self.pdos_input[key]))
                    f.write('\n')
            for key in pdos.keys():
                    f.write(str(key)+' = '+str(pdos[key]))
                    f.write('\n')

            f.write('/\n')
        f.close()

    ### Bruno ###
    def write_zg(self,zg={},name='zg'):

        with open(str(name)+'.in','w') as f:
            f.write('&input\n')
            for key in self.zg_params.keys():
                if(key not in zg.keys()):
                    f.write(str(key)+' = '+str(self.zg_params[key]))
                    f.write('\n')
            for key in zg.keys():
                    f.write(str(key)+' = '+str(zg[key]))
                    f.write('\n')
            f.write('/')

        f.close()

    def write_eps(self,inputpp={},energy_grid={},name='eps'):
        with open(str(name)+'.in','w') as f:

            f.write('&inputpp\n')
            for key in self.eps_inputpp.keys():
                if(key not in inputpp.keys()):
                    f.write(str(key)+' = '+str(self.eps_inputpp[key]))
                    f.write('\n')
            for key in inputpp.keys():
                    f.write(str(key)+' = '+str(inputpp[key]))
                    f.write('\n')
            f.write('/\n')
            f.write('&energy_grid\n')
            for key in self.eps_energy_grid.keys():
                if(key not in energy_grid.keys()):
                    f.write(str(key)+' = '+str(self.eps_energy_grid[key]))
                    f.write('\n')
            for key in energy_grid.keys():
                    f.write(str(key)+' = '+str(energy_grid[key]))
                    f.write('\n')
            f.write('/')

        f.close()

    def write_epw(self,epwin={},name='epw'):
        with open(str(name)+'.in', 'w') as f:
            f.write('&inputepw')
            f.write('\n')
 
            for key in self.epw_params.keys():
                if(key not in epwin):
                    if(key=='mass'):
                        for i in range(len(self.epw_params[key])):
                            f.write('amass('+str(i+1)+') = '+str(self.epw_params[key][i]))
                            f.write('\n')
                    else:

                        f.write(str(key)+' = '+str(self.epw_params[key]))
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
        f.close()

    def write_wann(self,win={},name='.win'):
        prefix=self.prefix.replace('\'','')#default_pw_system['prefix']
        with open(prefix+'.'+name,'w') as f:
            for key in self.wannier_params.keys():
                if(key == 'projections'):
                    if(self.wannier_params['projections'] !='auto_projections'):
                        f.write('begin projections\n')
                        for proj in self.wannier_params['projections']:
                            for data in (np.array(proj).astype(str)):
                                f.write(str(data)+' ')
                            f.write('\n')
                        f.write('end projections\n')
                    else:
                        f.write('projections = auto_projections')    
                        self.wannier_params['scdm_proj']='.true.'
 
                elif(key == 'atomic_positions'):
                    f.write('begin atoms_frac\n')
                    for i in range(len(self.wannier_params['atomic_positions'][:,0])):
                        f.write(self.pw_atomic_positions['atoms'][i]+' ')
                        for j in range(3):
                            f.write(str(self.wannier_params['atomic_positions'][i,j])+' ')
                        f.write('\n')
                    f.write('end atoms_frac\n\n')
                elif(key == 'kpoints'):
                    f.write('mp_grid : ')
                
                    for nk in self.grid:
                        f.write(str(nk)+' ')
                    f.write('\n')
                    f.write('begin kpoints\n')
                    self.k = np.array(self.k)
                    for l in range(len(self.k[:,0])):
                        for j in self.k[l,:3]:
                            f.write(str(j)+' ')
                        f.write('\n')
                    f.write('end kpoints\n\n')
                elif(key == 'cell_parameters'):
                    f.write('begin unit_cell_cart\n') 
                    for i in range(len(self.wannier_params['cell_parameters'][:,0])):
                        for j in (self.wannier_params['cell_parameters'][i,:]):           
                            f.write(str(j) + ' ')
                        f.write('\n')
                    f.write('end unit_cell_cart\n')
                elif(key == 'string'):
                    for string in self.wannier_params[key]: 
                        f.write(str(string)+'\n')

                else:
                    f.write(str(key)+' = '+str(self.wannier_params[key]))
                f.write('\n')
        f.close()
        with open(prefix+'.pw2wan','w') as f:
            f.write('&inputpp\n')
            f.write('prefix = '+str(self.prefix))
            f.write('\n') 
            for key in self.pw2wann_params:
                f.write(str(key)+' = '+str(self.pw2wann_params[key]))
                f.write('\n')
            f.write('/')

    def write_epsilon(self,epsilonin={}):
        with open('epsilon.inp', 'w') as f:
            for key in self.BGW_epsilon.keys():
                if(key not in epsilonin):
                    f.write(str(key)+' '+str(self.BGW_epsilon[key])+'\n')
            for key in epsilonin.keys():
                    f.write(str(key)+' '+str(epsilonin[key])+'\n')
            f.write('begin qpoints\n')
            for j in range(len(self.GW_ks[:,0])):
                for l in range(3):
                    f.write(' '+str(self.GW_ks[j,l])+'  ')
                if(j==0):
                    f.write('1.0'+' '+'1.0\n')
                else:
                    f.write('1.0'+' '+'0.0\n')
            f.write('end\n')
            
        f.close()
    def write_sigma(self,sigmain={}):
        with open('sigma.inp', 'w') as f:
            for key in self.BGW_sigma.keys():
                if(key not in sigmain):
                    f.write(str(key)+' '+str(self.BGW_sigma[key])+'\n')
            for key in sigmain.keys():
                    f.write(str(key)+' '+str(sigmain[key])+'\n')
            f.write('begin qpoints\n')
            for j in range(len(self.GW_k[:,0])):
                for l in range(3):
                    f.write(' '+str(self.GW_k[j,l])+'  ')
                f.write('1.0'+'\n')
            f.write('end\n')
        f.close()
    def write_pw2bgw(self,pw2bgw={}):
        prefix=self.prefix.replace('\'','')
        with open(str(prefix)+'.pw2bgw','w') as f:
            f.write('&input_pw2bgw\n')
            f.write('prefix = '+str(self.prefix))
            f.write('\n') 
            for key in self.BGW_pw2bgw:
                f.write(str(key)+' = '+str(self.BGW_pw2bgw[key]))
                f.write('\n')
            f.write('/')
        f.close()
    def write_sig2wan(self,sig2wan={}):
        prefix=self.prefix.replace('\'','')
        with open('sig2wan.inp','w') as f:
            f.write('sigma_hp.log\n') 
            for key in self.BGW_sig2wan:
                f.write(str(self.BGW_sig2wan[key]))
                f.write('\n')
            f.write(str(self.prefix)+'.nnkp\n')
            f.write(str(self.prefix)+'.eig\n')
 
        f.close()

