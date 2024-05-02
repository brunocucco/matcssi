"""
This package defines structure object
"""

from __future__ import annotations

__author__ = "Viet-Anh Ha"
__copyright__ = "Copyright 2024, EPWpy project"
__version__ = "1.0"
__maintainer__ = "Sabyasashi Tiwari, Viet-Anh Ha"
__maintainer_email__="haviet.anh52@gmail.com"
__status__ = "Production"
__date__ = "April 24, 2024"

import numpy as np
import numpy.linalg as nplin
from numpy.typing import ArrayLike
from collections.abc import Sequence
from typing import Literal
from collections import Counter

from EPWpy.structure.lattice import Lattice
from EPWpy.structure.atom import Element, Site, Periodic_Site
from EPWpy.utilities.constants import Consts, Units

constants = Consts()
eps10 = constants.eps10

struct_formats = Literal["cif", "poscar", "json", ""]

class Structure:
    """This class will define periodic structure
    """

    def __init__(self,
                 lattice: Lattice | ArrayLike,
                 set_sites: Sequence[Periodic_Site] | Sequence[str],
                 set_coords: Sequence[ArrayLike],
                 coords_in_cart: bool = False,
                 charge: float = 0.0,
                 properties: dict | None = None
                 ) -> None:
        """
        Args:
            lattice either Lattice object or 3x3 array for cell vectors
            [[a_x, a_y, a_z], [b_x, b_y, b_z], [c_x, c_y, c_z]]
            set_sites: a list of Periodic_Site or element symbol
            set_coords: a list of coordinates for sites in set_sites
            coords_in_cart: if True coordinates in set_coords is in Cartesian
                            else in fractional coordinates
            charge: charge of structure (+) for hole and (-) for electron
            properties: dictionary contains properties of structure
        """
        if not isinstance(lattice, Lattice): lattice = Lattice(lattice)
        self.lattice = lattice
        
        matrix_trans = self.lattice.matrix_transpose
        if not coords_in_cart:
            set_coords = [np.matmul(matrix_trans, coord) for coord in set_coords]

        list_sites = []
        for idx, site in enumerate(set_sites):
            if isinstance(site, Periodic_Site):
                list_sites.append(site)
            else:
                site_ = Site(atom=site, cart_coords=set_coords[idx])
                site_periodic = Periodic_Site(site_, self.lattice)
                list_sites.append(site_periodic)
        
        self.sites = list_sites
        self.charge = charge
        self.properties = properties

    @property
    def frac_coords(self) -> list[float]:
        """Return list of fractional coordinates of sites in structure"""
        return [site.frac_coords for site in self.sites]

    @property
    def cart_coords(self) -> list[float]:
        """Return list of Cartesian coordinates of sites in structure"""
        return [site.cart_coords for site in self.sites]
    
    @property
    def symbols(self) -> str:
        """Return list of element symbols"""
        return [site.symbol for site in self.sites]

    @property
    def formula(self) -> str:
        """Return formula"""
        symbols = self.symbols
        dict_formula = dict(Counter(symbols))

        return get_formula(dict_formula)

    @property
    def reduced_formula(self) -> str:
        """Return reduced formula"""
        symbols = self.symbols
        dict_formula = dict(Counter(symbols))

        return get_reduced_formula(dict_formula)

    @property
    def num_types_atoms(self) -> int:
        """Return number of types of atom in structure"""
        symbols = self.symbols
        dict_formula = dict(Counter(symbols))
        return len(dict_formula.keys())

    @property
    def num_sites(self) -> int:
        """Return number of sites in structure"""
        return len(self.sites)

    def remove_site(self) -> Structure:
        pass

    def add_site(self) -> Structure:
        pass

    def replace_site(self) -> Structure:
        pass
   
    def remove_site_property(self) -> Structure:
        pass

    def make_supercell(self) -> Structure:
        pass

    def get_primitive_cell(self) -> Structure:
        pass

    def get_conventional_cell(self) -> Structure:
        pass

    def save_file(self, filename: str, file_format: struct_formats) -> None:
        """Save structure object to file"""
        pass

    @staticmethod
    def from_file(filename="") -> Structure:
        """Create structure object from file"""
        pass

    @classmethod
    def from_dict(cls, structure_dict: dict) -> Structure:
        pass

    def __repr__(self) -> str:
        """Print detailed information about structure"""
        info = [
        "Structure infomation:",
        f"Full formula:    {self.formula}",
        f"Reduced formula: {self.reduced_formula}",
        repr(self.lattice),
        f"No. of sites:    {self.num_sites}",
        ]
        for site in self.sites:
            info.append(repr(site))

        return "\n".join(info)

    def __str__(self) -> str:
        """Print information about structure"""
        info = [
        f"Full formula:    {self.formula}",
        f"Reduced formula: {self.reduced_formula}",
        repr(self.lattice),
        f"No. of sites:    {self.num_sites}",
        ]
        for site in self.sites:
            info.append(repr(site))

        return "\n".join(info)


def get_formula(dictionary_formula: dict) -> str:
    """Return formula"""
    keys = list(dictionary_formula.keys())
    values = list(dictionary_formula.values())
    
    if len(keys) == 1:
        return keys[0] + str(values[0])
    else:
        ntype = len(keys)
        for ii in range(ntype-1):
            elem_i = Element(keys[ii])
            for jj in range(ii+1, ntype):
                elem_j = Element(keys[jj])
                if elem_i.enegativity > elem_j.enegativity:
                    exch = keys[ii]
                    keys[ii] = keys[jj]
                    keys[jj] = exch

        formula = ""
        for symbol in keys:
            if dictionary_formula[symbol] == 1:
                formula += symbol
            else:
                formula += symbol + str(dictionary_formula[symbol])
        return formula
                    
def get_reduced_formula(dictionary_formula: dict) -> str:
    """Return reduced formula"""
    keys = list(dictionary_formula.keys())
    values = list(dictionary_formula.values())

    if len(keys) == 1:
        return keys[0]
    else:
        ntype = len(keys)
        for ii in range(ntype-1):
            elem_i = Element(keys[ii])
            for jj in range(ii+1, ntype):
                elem_j = Element(keys[jj])
                if elem_i.enegativity > elem_j.enegativity:
                    exch = keys[ii]
                    keys[ii] = keys[jj]
                    keys[jj] = exch

        gcd = np.gcd.reduce(values)
        formula = ""
        for symbol in keys:
            val = int(round(dictionary_formula[symbol]/gcd))
            if val == 1:
                formula += symbol
            else:
                formula += symbol + str(val)
        return formula
