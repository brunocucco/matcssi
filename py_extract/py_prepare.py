import numpy as np
import os
import subprocess as sp

class py_prepare:
	def __init__(self,prefix,pseudo):
		#print('initialized')
		self.prefix=prefix
		self.pseudo=pseudo
	def scf(self):
		print(self.prefix)		
		self.makedir('scf')
		os.system('cp scf.in ./scf')
		#for pseudo in self.pseudo:
		#	os.system('cp '+pseudo+' ./scf/')

	def nscf(self):

		self.makedir('nscf')
		os.system('cp nscf.in ./nscf')
		os.system('cp -r ./scf/'+str(self.prefix)+'.save ./nscf')
#		os.system('cp '+self.pseudo+' ./scf/')


	def bs(self):

		self.makedir('bs')
		os.system('cp bs.in ./bs')
		os.system('cp -r ./scf/'+str(self.prefix)+'.save ./bs')
#		os.system('cp '+self.pseudo+' ./scf/')


	def ph(self):

		self.makedir('ph')
		os.system('cp ph.in ./ph')
		os.system('cp -r ./scf/'+str(self.prefix)+'.save ./ph')

	def epw1(self):

		self.makedir('epw')
#
		sp.Popen('cp -r ./nscf/'+str(self.prefix)+'.save ./epw',shell=True)
		sp.Popen('cp -r epw1.in ./epw',shell=True)
		sp.Popen('cp -r ./ph/_ph0'+' ./epw/',shell=True)
		sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dyn* ./epw',shell=True)
		sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dvscf* ./epw',shell=True)
		sp.Popen('cp -r LGX.txt ./epw',shell=True).wait()

	def epw2(self):
		print(os.getcwd())
		sp.Popen('cp epw2.in ./epw',shell=True)


	def pp(self):

        	from pp import run_pp
        	run_pp(self.default_pw_control['prefix'])

	def makedir(self,filein):

		try:
			os.mkdir(filein)
		except OSError:
			pass
			#os.system('rm -r '+str(filein))
			#os.mkdir(filein)





		
