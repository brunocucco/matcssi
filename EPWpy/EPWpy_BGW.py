import numpy as np
from EPWpy_prepare import *

class py_BGW(write_files,set_dir):
	"This is the class that interacts with BerkeleyGW"

	def __init__(self,structure):

		self.atom_pos=structure.atom_pos
        
    def prepare_GW_init(self):
        self.prepare_GW=py_prepare(


	def prepare_epsilon(self):
		"prepare epsilon calculation"	
			


	
