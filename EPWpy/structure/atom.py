"""
This package defines site objects where atoms reside in the structure.
"""

from __future__ import annotations

__author__ = "Viet-Anh Ha"
__copyright__ = "Copyright 2024, EPWpy project"
__version__ = "1.0"
__maintainer__ = "Sabyasashi Tiwari, Viet-Anh Ha"
__maintainer_email__="haviet.anh52@gmail.com"
__status__ = "Production"
__date__ = "April 24, 2024"


import json
import numpy as np
import numpy.linalg as nplin
from numpy.typing import ArrayLike
from pathlib import Path
from enum import Enum, unique

from EPWpy.structure.lattice import Lattice
from EPWpy.utilities.constants import Consts, Units

constants = Consts()
eps10 = constants.eps10

with open(Path(__file__).absolute().parent/"periodic_table.json", encoding="utf-8") as f:
    p_tab = json.load(f)
    
@unique
class Znum(Enum):
    """This maps element names to Z number"""
    H = 1
    He = 2
    Li = 3
    Be = 4
    B = 5
    C = 6
    N = 7
    O = 8
    F = 9
    Ne = 10
    Na = 11
    Mg = 12
    Al = 13
    Si = 14
    P = 15
    S = 16
    Cl = 17
    Ar = 18
    K = 19
    Ca = 20
    Sc = 21
    Ti = 22
    V = 23
    Cr = 24
    Mn = 25
    Fe = 26
    Co = 27
    Ni = 28
    Cu = 29
    Zn = 30
    Ga = 31
    Ge = 32
    As = 33
    Se = 34
    Br = 35
    Kr = 36
    Rb = 37
    Sr = 38
    Y = 39
    Zr = 40
    Nb = 41
    Mo = 42
    Tc = 43
    Ru = 44
    Rh = 45
    Pd = 46
    Ag = 47
    Cd = 48
    In = 49
    Sn = 50
    Sb = 51
    Te = 52
    I = 53
    Xe = 54
    Cs = 55
    Ba = 56
    La = 57
    Ce = 58
    Pr = 59
    Nd = 60
    Pm = 61
    Sm = 62
    Eu = 63
    Gd = 64
    Tb = 65
    Dy = 66
    Ho = 67
    Er = 68
    Tm = 69
    Yb = 70
    Lu = 71
    Hf = 72
    Ta = 73
    W = 74 
    Re = 75
    Os = 76
    Ir = 77
    Pt = 78
    Au = 79
    Hg = 80
    Tl = 81
    Pb = 82
    Bi = 83
    Po = 84
    At = 85
    Rn = 86
    Fr = 87
    Ra = 88
    Ac = 89
    Th = 90
    Pa = 91
    U = 92
    Np = 93
    Pu = 94
    Am = 95
    Cm = 96
    Bk = 97
    Cf = 98
    Es = 99
    Fm = 100
    Md = 101
    No = 102
    
class Element:
    """This class define element in periodic table and their property"""
    
    def __init__(self, atom_symbol: str) -> None:
        """
        Args:
            symbol (str): e.g. Si, V,...
        Attributes:
            Z - atomic number
            mass - atomic mass (atomic mass unit)
            oxi_states - possible oxidation states
            isotope - all possible isotopes
        """
        atom_symbol = str(atom_symbol)
        avail_elements = [el for el in p_tab.keys() if el.lower() != "comments"]
        if atom_symbol not in avail_elements:
            raise ValueError("Data for element %s is not available"%atom_symbol)
        atom_data = p_tab[atom_symbol]
        self.data = atom_data

    @property
    def name(self) -> str:
        """Return name of element, e.g. Silicon"""
        return self.data["name"]

    @property
    def Z(self) -> int:
        """Return Z number of element, e.g. Si: 14"""
        return self.data["Znum"]

    @property
    def mass(self) -> float:
        """Return atomic weight of element, e.g. Si: 28.085"""
        return self.data["mass"]

    @property
    def symbol(self) -> str:
        """Return atomic symbol of element, e.g. Si"""
        return self.data["symbol"]

    @property
    def formula(self) -> str:
        """Return molecular formula, e.g. Si, Br2"""
        return self.data["formula"]

    @property
    def oxidation_states(self) -> list:
        """Return list of all possible oxidation states"""
        return self.data["oxi_states"]

    @property
    def isotopes(self) -> list:
        """Return list of all known isotopes"""
        return self.data["isotopes"]

    @property
    def stable_isotopes(self) -> list:
        """Return list of stable isotopes"""
        return self.data["stable_isotopes"]

    @property
    def isotopic_abundances(self) -> list:
        """Return list of abundant isotopes and corresponding percentage
        e.g. for Silicon [(28, 92.2297), (29, 4.6832), (30, 3.0872)]"""
        abundant_list = []
        data = self.data["isotopic_abundances"]
        for isotope in data.keys():
            abundant_list.append([isotope, data[isotope]])
        return abundant_list

    @property
    def phase(self) -> str:
        """Return phase state of elements in standard condition"""
        return self.data["phase"]

    @property
    def density(self) -> float:
        """Return density of element g/cm^-3 for solid/liquid; g/l for gas"""
        return self.data["density"]

    @property
    def econfig(self) -> str:
        """Return electronic configuration"""
        return self.data["electron_config"]

    @property
    def econfig_semantic(self) -> str:
        """Return semantic electronic configuration"""
        return self.data["electron_config_semantic"]

    @property
    def enegativity(self) -> float:
        """Return electronic negativity"""
        return self.data["electronegativity_pauling"]

    @property
    def classifiation(self) -> dict:
        """Return a dict containing classification in periodic table"""
        return {"period": self.data["period"], 
                "group": self.data["group"], 
                "block": self.data["block"]}

class Site(Element):
    """This class defines the atom sites. This will define what element on site
    as well as its coordinates and properties"""
    
    def __init__(self, atom: Element | str, 
                 cart_coords: ArrayLike, 
                 unit_ang: bool = True,
                 properties: dict | None = None) -> None:
        """Create a non-periodic Site
        Args:
            atom: Either Element type or string type "Si"
            cart_coords: Cartesian coordinates of atom
            unit_ang: if True "Angstrom" else "Bohr"
            properties: Dictionary contain properties of site
            {"magmom": [x,y,z], "occupation_number": 1}
        """
        if isinstance(atom, Element): 
            atom_symbol = atom.symbol
        else:
            atom_symbol = str(atom)

        super().__init__(atom_symbol)

        if len(cart_coords) != 3:
            raise ValueError("Cartesian coordinates must have 3 components")

        self.cart_coords = np.array(cart_coords)
        self.unit_ang = unit_ang 
        self.properties = properties
    
    @property
    def occupation_number(self) -> float:
        """Return occupation number of site"""
        if self.properties:
            sup_props = self.properties.keys()
            if "occupation_number" in sup_props:
                return self.properties["occupation_number"]
            else:
                return 1.0
        else:
            return 1.0

    @property
    def magmom(self) -> ArrayLike:
        """Return magnetic moment of site"""
        if self.properties:
            sup_props = self.properties.keys()
            if "magmom" in sup_props:
                return self.properties["magmom"]
            else:
                return None
        else:
            return None

    def replicate_site_with_shift(self, shift: ArrayLike) -> ArrayLike:
        """Move site by a vector shift [x, y, z]
        the unit of shift must be decided by self.unit_ang"""
        if len(shift) != 3:
            raise ValueError("shift vector must be 3-dimensional")
        else:
            shift = np.array(shift)
            if nplin.norm(shift) < eps10:
                print("shift vector = ZERO! Site is replicated in the same position")

        atom_symbol = self.symbol
        cart_coords = self.cart_coords + shift
        unit_ang = self.unit_ang 
        properties = self.properties

        return Site(atom=atom_symbol,
                    cart_coords=cart_coords,
                    unit_ang=unit_ang,
                    properties=properties)

class Periodic_Site(Site):
    """This class defines a periodic site which is embeded in a lattice"""

    def __init__(self, site: Site, lattice: Lattice) -> None:
        """Create a periodic Site
           Args:
               site: Site object
               lattice: Lattice object
        """
        if not isinstance(site, Site): raise ValueError("site must be Site type")
        if not isinstance(lattice, Lattice): raise ValueError("lattice must be Lattice type")

        atom = site.symbol
        cart_coords = site.cart_coords
        unit_ang = site.unit_ang
        prop = site.properties

        if lattice.unit in ["angstrom^-1", "bohr^-1"]:
            raise ValueError("the lattice is reciprocal while required real lattice")
        if unit_ang:
            if lattice.unit == "bohr":
                print("Coordinate of site is in Angstrom")
                print("The unit of lattice length is in Bohr! Regenerate lattice in Angstrom.")
                matrix = lattice.matrix * Units.Bohr2Ang
                lattice = Lattice(matrix, unit="angstrom")
        else:
            if lattice.unit == "angstrom":
                print("Coordinate of site is in Bohr")
                print("The unit of lattice length is in Angstrom! Regenerate lattice in Bohr.")
                matrix = lattice.matrix * Units.Ang2Bohr
                lattice = Lattice(matrix, unit="bohr")
        
        super().__init__(
                atom=atom, 
                cart_coords=cart_coords, 
                unit_ang=unit_ang, 
                properties=prop)

        self.lattice = lattice

    @property
    def frac_coords(self) -> ArrayLike:
        """Return fractional coordinates of site"""
        matrix_trans = self.lattice.matrix_transpose
        fcoords = np.matmul(nplin.inv(matrix_trans), self.cart_coords)

        return fcoords  

    def translated_sites(self,
                         lower: ArrayLike = [0, 0, 0],
                         upper: ArrayLike = [0, 0, 0]) -> ArrayLike:
        """Translate a lattice site in a range of shifted vectors 
        from lower [f_a, f_b, f_c] to upper [f_a', f_b', f_c']
        in fractional coordinate. Each number in 3-dimensional array 
        indicates directions along lattice vectors. 
        Return a list of sites which are images.
        By default: site is translated by ZERO vector"""

        matrix_trans = self.lattice.matrix_transpose
        list_of_sites = []
        for ii in range(lower[0], upper[0]+1):
            for jj in range(lower[1], upper[1]+1):
                for kk in range(lower[2], upper[2]+1):
                    fcoords = np.array([ii, jj, kk])
                    shift = np.matmul(matrix_trans, fcoords)
                    trans_site = self.replicate_site_with_shift(shift=shift)
                    periodic_trans_site = Periodic_Site(trans_site, self.lattice)
                    list_of_sites.append(periodic_trans_site)

        return list_of_sites

    def __repr__(self) -> str:
        """Print detailed information about periodic site"""
        cart = [round(el, 6) for el in self.cart_coords]
        frac = [round(el, 6) for el in self.frac_coords]
        info = [
        f"PeriodicSite: {' '.join(map(repr, [self.symbol, frac, cart]))}"
        ]

        return "\n".join(info)

    def __str__(self) -> str:
        """Print information about periodic site"""
        frac = [self.symbol] + [str(round(el, 6)) for el in self.frac_coords]

        return " ".join(el for el in frac)
