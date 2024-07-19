from setuptools import setup

with open("README", 'r') as f:
    long_description = f.read()

setup(
   name='EPWpy',
   version='1.0',
   description='Wrapper for EPW',
   license="MIT",
   long_description=long_description,
   author='Sabyasachi Tiwari',
   author_email='sabyasachi.tiwari@austin.utexas.edu',
   package_dir = {'EPWpy' : 'EPWpy',
                  'EPWpy.QE' : 'EPWpy/QE',
                  'EPWpy.BGW' : 'EPWpy/BGW',
                  'EPWpy.utilities' : 'EPWpy/utilities',
                  'EPWpy.default' : 'EPWpy/default',
                  'EPWpy.structure' : 'EPWpy/structure',
                  'EPWpy.error_handling' : 'EPWpy/error_handling',
                  'EPWpy.flow':'EPWpy/flow',
                  'EPWpy.plotting':'EPWpy/plotting',
                  'EPWpy.Abinit':'EPWpy/Abinit'},
   url="https://gitlab.com/epwpy/epwpy.git",
   packages=['EPWpy','EPWpy/QE','EPWpy/BGW','EPWpy/utilities','EPWpy/default','EPWpy/structure',
             'EPWpy/error_handling','EPWpy/flow','EPWpy/plotting','EPWpy/Abinit'],  #same as name
   install_requires=['wheel', 'alive-progress', 'dash','dash-bio'] #external packages as dependencies
#   scripts=[
 #           'scripts/cool',
  #          'scripts/skype',
   #        ]
)



