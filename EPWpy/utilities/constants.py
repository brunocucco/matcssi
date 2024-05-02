"""This contains fundamental physical constants"""

from __future__ import annotations


__author__ = "Sabyasashi Tiwari, Viet-Anh Ha"
__copyright__ = "Copyright 2024, EPWpy project"
__version__ = "1.0"
__maintainer__ = "Sabyasashi Tiwari, Viet-Anh Ha"
__maintainer_email__="haviet.anh52@gmail.com"
__status__ = "Production"
__date__ = "April 24, 2024"


from scipy import constants

class Consts:
    """
    Constant object. This contains fundamental constants
    """
    def __init__(self) -> None:
        pass

    @property
    def twopi(self) -> float:
        """2*pi"""
        return 2.*constants.pi

    @property
    def eps10(self) -> float:
        """Very small number 1e-10"""
        return 1.e-10

    @property
    def c(self) -> float:
        """Speed of light in vacuum (m/s)"""
        return constants.c

    @property
    def mu_0(self) -> float:
        """The vacuum magnetic permeability \mu_0 (N.A^-2 = kg.m.s^-2.A^-2)"""
        return constants.mu_0

    @property
    def eps_0(self) -> float:
        """The vacuum electric permeability \epsilon_0 (F.m-1 = kg^-1.m^-3.s^4.A^2)"""
        return constants.epsilon_0
    
    @property
    def h(self) -> float:
        """The Planck constant (J.s = kg.m^2.s^-1)"""
        return constants.h

    @property
    def hbar(self) -> float:
        """The reduced Planck constant h/2\pi (J.s = kg.m^2.s^-1)"""
        return constants.hbar

    @property
    def e(self) -> float:
        """Elementary charge (C)"""
        return constants.e

    @property
    def k(self) -> float:
        """Boltzmann constant (J.K-1 = kg.m^2.s^-2.K^-1)"""
        return constants.k

    @property
    def m_e(self) -> float:
        """Free electron mass (kg)"""
        return constants.m_e

    @property
    def m_p(self) -> float:
        """Free proton mass (kg)"""
        return constants.m_p

    @property
    def m_n(self) -> float:
        """Free neutron mass (kg)"""
        return constants.m_n

class Units:
    """Unit object. This contains neccessary unit"""

    def __init__(self) -> None:
        pass

    @property
    def Ang(self) -> float:
        """Angstrom in m"""
        return 1e-10

    @property
    def Bohr2Ang(self) -> float:
        """Bohr to Angstrom"""
        return 0.529177249

    @property
    def Ang2Bohr(self) -> float:
        """Angstrom to Bohr"""
        return 1./Units().Bohr2Ang

    @property
    def eV(self) -> float:
        """Energy unit in electron.volt (J = kg.m^2.s^-2)"""
        return Consts().e

    @property
    def Ry2eV(self) -> float:
        """Conversion from Ry to eV"""
        return 13.605698066819

    @property
    def Ha2eV(self) -> float:
        """Conversion from Ha to eV"""
        return 2.*Units().Ry2eV

    @property
    def Ha2Ry(self) -> float:
        """Conversion from Ha to Ry"""
        return 2.0

hbar=6.5*10**-16   #in eV-S
q=1.6*10**-19      #in Coulomb
c=3.0*10**-10      #in cm/s
