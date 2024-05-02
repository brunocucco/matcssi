"""
This package defines lattice objects for unitcell of crystall structure.
"""

from __future__ import annotations

__author__ = "Viet-Anh Ha"
__copyright__ = "Copyright 2024, EPWpy project"
__version__ = "1.0"
__maintainer__ = "Sabyasashi Tiwari, Viet-Anh Ha"
__maintainer_email__="haviet.anh52@gmail.com"
__status__ = "Production"
__date__ = "April 24, 2024"

import os
import requests
import numpy as np
from numpy.linalg import norm
from numpy.typing import ArrayLike

from EPWpy.utilities.constants import Consts
from .position_atoms import *

constants = Consts() 
twopi = constants.twopi
eps10 = constants.eps10

class Lattice():
    """
    Lattice object. This defines a general 3D structural lattice of unitcell
    """

    def __init__(self, 
                 latt_vec: ArrayLike, 
                 unit: str='angstrom') -> None:
        """
        An 3x3 array-like defined three lattice vectors a, b, c. Each row 
        is three Cartesian coordinates of lattice vectors

        Args:
            latt_vec: The following formats are accepted
            1. numpy array( [[1,0,0], [0,1,0], [0,0,1]] )
            2. List [[1,0,0], [0,1,0], [0,0,1]]
            3. Tuple ((1,0,0), (0,1,0), (0,0,1))
            unit: Either Angstrom or Bohr for real lattice, and
                  Either Angstrom^-1 or Bohr^-1 for reciprocal lattice
        """
        matrix = np.array(latt_vec, dtype=np.float64).reshape(3,3)
        self.matrix = matrix
        self.volume = abs(np.dot(matrix[0,:], np.cross(matrix[1,:], matrix[2,:])))
        self.abc = (norm(matrix[0,:]), norm(matrix[1,:]), norm(matrix[2,:]))
        if any([length < eps10 for length in self.abc]):
            raise ValueError("Lattice length cannot be zero.")
        if unit.lower() not in ['angstrom', 'bohr', 'angstrom^-1', 'bohr^-1']:
            raise ValueError("Unit of lattice length is wrong.")
        self.unit = unit.lower()
        self.matrix_transpose = np.transpose(self.matrix)

    @property
    def recip_lattice(self) -> Lattice:
        """Return reciprocal lattice
        a_r = 2pi/V (b x c)"""
        mat, vol = self.matrix, self.volume
        a_r = twopi/vol * np.cross(mat[1,:], mat[2,:])
        b_r = twopi/vol * np.cross(mat[2,:], mat[0,:])
        c_r = twopi/vol * np.cross(mat[0,:], mat[1,:])

        rep_matrix = np.array([a_r, b_r, c_r])

        if self.unit == 'angstrom':
            unit = 'angstrom^-1'
        else:
            unit = 'bohr^-1'

        return Lattice(rep_matrix, unit)
    
    @property
    def recip_lattice_crystallographic(self) -> Lattice:
        """Return crystallographic reciprocal lattice
        a_r = 1/V (b x c)"""
        recip_lattice = self.recip_lattice
        recip_lattice.matrix /= twopi
        recip_lattice.volume /= np.power(twopi,3)
        recip_lattice.abc = tuple(np.array(recip_lattice.abc)/twopi)

        return recip_lattice
   
    @property
    def angles(self) -> tuple:
        """Return angles of lattice (alpha, beta, gamma) in degree
        alpha=(b,c), beta=(c,a), gamma=(a,b)"""
        abc = self.abc
        matrix = self.matrix
        cos_alpha = np.dot(matrix[1,:], matrix[2,:])/abc[1]/abc[2]
        cos_beta = np.dot(matrix[2,:], matrix[0,:])/abc[2]/abc[0]
        cos_gam = np.dot(matrix[0,:], matrix[1,:])/abc[0]/abc[1]
        cos_abg = np.array([cos_alpha, cos_beta, cos_gam])
         
        angles = np.round(np.arccos(cos_abg)*180/np.pi,12)
        return tuple(angles)

    @property
    def angles_rad(self) -> tuple:
        """Return angles of lattice (alpha, beta, gamma) in radiant
        alpha=(b,c), beta=(c,a), gamma=(a,b)"""
        angles = np.array(self.angles)
        return tuple(angles*np.pi/180)

    @classmethod
    def lattice_from_lengths_angles(cls, abc: ArrayLike, 
                                    angles: ArrayLike, 
                                    length_unit: str='Angstrom', 
                                    angle_unit: str='degree'):
        """Initiate a Lattice object from lattice length abc = (|a|, |b|, |c|)
        and angles (alpha, beta, gamma): alpha=(b,c), beta=(c,a), gamma=(a,b)
        args:
            abc: three numbers in 1D numpy array/list/tuple
            angles: three number in 1D numpy array/list/tuple
            length_unit: Either Angstrom/Bohr for real lattice
                         Either Angstrom^-1/Bohr^-1 for repciprocal lattice
            angle_unit: Either degree or radiant
        """
        if any([length < eps10 for length in abc]):
            raise ValueError("Lattice length cannot be zero.")
        if length_unit.lower() not in ['angstrom', 'bohr', 'angstrom^-1', 'bohr^-1']:
            raise ValueError("Unit of lattice length is wrong.")
        if angle_unit.lower() not in ['degree', 'radiant']:
            raise ValueError("Unit of angles is either degree or radiant.")
        else:
            if angle_unit.lower() == 'degree': angles = np.array(angles)*np.pi/180

        if sum(angles) > twopi or sum(angles) < eps10:
            raise ValueError("Sum of 3 angles must be < 360%s and > 0%s"%("\u00B0","\u00B0"))
        if any([el < eps10 for el in angles]):
            raise ValueError("The angles must be > 0%s"%"\u00B0")
        if any([el >= np.pi for el in angles]):
            raise ValueError("The angles must be < 180%s"%"\u00B0")

        a, b, c = abc
        alpha, beta, gam = angles

        s_beta = np.sin(beta)
        c_beta = np.cos(beta)
        c_alpha = np.cos(alpha)
        c_gam = np.cos(gam)

        vec_c = np.array([0., 0., c]) # align c-vector along z-axis 
        vec_a = np.array([a*s_beta, 0., a*c_beta]) # align a-vector in xz-plane
       
        bz = b*c_alpha
        bx = b*(c_gam - c_beta*c_alpha)/s_beta
        by = np.sqrt(np.power(b,2) - np.power(bx,2) - np.power(bz,2))
        vec_b = np.array([bx, by, bz])

        vec_a = [np.round(el,15) for el in vec_a]
        vec_b = [np.round(el,15) for el in vec_b]
        vec_c = [np.round(el,15) for el in vec_c]

        return cls([vec_a, vec_b, vec_c], unit= length_unit.lower())

    def __repr__(self) -> str:
        """Print detailed information about lattice"""
        info = [
        "Lattice",
        f"  Length unit:   {self.unit}",
        f"  abc:           {'  '.join(map(repr, self.abc))}",
        f"  angles:        {'  '.join(map(repr, self.angles))}",
        f"  volume:        {self.volume}",
        f"  a vector:      {'  '.join(map(repr, self.matrix[0]))}",
        f"  b vector:      {'  '.join(map(repr, self.matrix[1]))}",
        f"  c vector:      {'  '.join(map(repr, self.matrix[2]))}",
        ]

        return "\n".join(info)

    def __str__(self) -> str:
        """Print information about lattice"""
        info = [
        f"  Length unit  : {self.unit}",
        f"  {'  '.join(map(repr, self.matrix[0]))}",
        f"  {'  '.join(map(repr, self.matrix[1]))}",
        f"  {'  '.join(map(repr, self.matrix[2]))}",
        ]

        return "\n".join(info)

class lattice:
    def __init__(self, data):
        self.data = data
    def get_atom(self):
        atom_pos,atom_pos2,lattice_vec,mat,materials,natoms,a = main_extract([0.0,0.0],self.structure,T=1)
        return(atom_pos,lattice_vec,mat,materials,natoms,a)
    def get_pseudo(self):
        try:
            os.mkdir('pseudo')
        except OSError:
            print('pseudo folder found')
        cwd=os.getcwd()
        print(cwd)
        pseudos=[]                  
        for atoms in self.atomic_species:
            rl='https://raw.githubusercontent.com/abinit/pseudo_dojo/master/pseudo_dojo/pseudos/ONCVPSP-PBE-FR-PDv0.3/'+str(atoms)+'/'+str(atoms)+'_r.upf'#/As/As-d_r.upf
            response = requests.get(url)
            print('pseudo found on:', response.ok, response.url)
            print(response.headers['Content-Type'])
            #print(response.text)
            #os.system('mv '+str(atoms)+'_r.upf ./pseudo/')
            with open('./pseudo/'+str(atoms)+'_r.upf', 'w') as f:
                for line in response.text:
                    f.write(line)
            pseudos.append(str(atoms)+'_r.upf')
        return(pseudos, str(cwd)+'/pseudo/')

