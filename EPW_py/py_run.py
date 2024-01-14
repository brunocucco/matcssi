import numpy as np
import os
import subprocess as sp

class py_run:
	def __init__(self,procs,env,code):
		self.procs=procs
		self.env=env
		self.code=code
		
	def run_scf(self,folder='./scf'):
                nt,nk=self.set_processors(self.procs)
                nt=int(nt)
                nk=int(nk)
                os.chdir(folder)
                print("running scf with "+str(nk)+' k and '+str(nt)+" tasks")
                print(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input scf.in > scf.out')
                sp.Popen(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input scf.in > scf.out',
                shell=True)
                sp.Popen('tail -f scf.out',shell=True)
	def run_nscf(self,folder='./nscf'):

		nt,nk=self.set_processors(self.procs)
		nt=int(nt)
		nk=int(nk)
		os.chdir(str(folder))
		print("running nscf with "+str(nk)+' k and '+str(nt)+" tasks")
		print(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input nscf.in > nscf.out | tail -f nscf.out')
		sp.Popen(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input nscf.in > nscf.out | tail -f nscf.out',
                shell=True)
	def run_bs(self,folder='./bs'):

		nt,nk=self.set_processors(self.procs)
		nt=int(nt)
		nk=int(nk)
		os.chdir(str(folder))
		print("running bands with "+str(nk)+' k and '+str(nt)+" tasks")
		print(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input bs.in > bs.out | tail -f bs.out')
		sp.Popen(self.env+' '+str(self.code)+'/pw.x -nk '+str(nk)+' -nt '+str(nt)+' -input bs.in > bs.out | tail -f bs.out',
                shell=True)
		
	def run_ph(self,folder='./ph'):

		nt,nk=self.set_processors(self.procs)
		nt=int(nt)
		nk=int(nk)
		os.chdir(folder)
		print("running ph with "+str(nk)+' k and '+str(nt)+" tasks")
		print(self.env+' '+str(self.code)+'/ph.x -nk '+str(nk)+' -nt '+str(nt)+' -pd .true. -input ph.in > ph.out | tail -f ph.out')
		sp.Popen(self.env+' '+str(self.code)+'/ph.x -nk '+str(nk)+' -nt '+str(nt)+' -pd .true. -input ph.in > ph.out | tail -f ph.out',
                shell=True)
	
	def run_epw1(self,folder='./epw'):

		nk=int(self.procs)
		os.chdir(folder)
		print("running epw with "+str(nk)+' k and ')
		print(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input epw1.in > epw1.out | tail -f epw1.out')
		sp.Popen(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input epw1.in > epw1.out | tail -f epw1.out',
                shell=True)
	def run_epw2(self,folder='./epw'):

		nk=int(self.procs)
		os.chdir(folder)
		print("running epw with "+str(nk)+' k and ')
		print(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input epw2.in > epw2.out | tail -f epw2.out')
		sp.Popen(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input epw2.in > epw2.out | tail -f epw2.out',
                shell=True)
	def run_epw3(self,folder='./epw',filename='epw3'):

		nk=int(self.procs)
		os.chdir(folder)
		print("running epw with "+str(nk)+' k and ')
		print(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input '+filename+'.in > '+filename+'.out | tail -f '+filename+'.out')
		sp.Popen(self.env+' '+str(self.code)+'/epw.x -nk '+str(nk)+' -input '+filename+'.in > '+filename+'.out | tail -f '+filename+'.out',
		shell=True)
		        
        ### Bruno ###
	def run_zg(self,folder='./zg'):
		os.chdir(folder)
		print("running ZG")
		print(self.env+' '+str(self.code)+'/ZG.x -in zg.in > zg.out')
		sp.Popen(self.env+' '+str(self.code)+'/ZG.x -in zg.in > zg.out',
		shell=True)
		sp.Popen('tail -f zg.out',shell=True)

	def run_q2r(self,folder='./ph',filename='q2r'):
		os.chdir(folder)
		print("running q2r")
		print(self.env+' '+str(self.code)+'/q2r.x -in '+filename+'.in > '+filename+'.out')
		sp.Popen(self.env+' '+str(self.code)+'/q2r.x -in '+filename+'.in > '+filename+'.out',
		shell=True)

        ############

	def set_processors(self,procs):

		if(np.sqrt(procs)%2==0):

			return(np.sqrt(procs),np.sqrt(procs))
		else:
			return(1,procs)					
