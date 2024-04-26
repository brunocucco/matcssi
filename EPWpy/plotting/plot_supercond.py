import numpy as np
import matplotlib.pyplot as plt
import re
import fnmatch
import os

from utilities.constants import CM2MEV

def get_fermi(prefix):
    pattern = "Fermi | highest"
    with open(f"./{prefix}/scf/scf.out") as text_file:
        for line in text_file:
            if re.search(pattern, line):
                print(line)
                ef = None
                for i in range(12, 15):  # Try slices 12, 13, and 14
                    try:
                        ef = float(line.split(' ')[i])
                        break  # Exit the loop if successful
                    except IndexError:
                        pass  # Continue to the next slice if IndexError occurs
                    except ValueError:
                        ef = None  # Handle the case where the value cannot be converted to float
                if ef is not None:
                    return ef  # Return the value if successfully extracted

def get_sym_points(prefix):
    points=[]
    with open(f"./{prefix}/bs/bands.out") as text_file:
        for line in text_file:
            if re.search("coordinate", line):
                #get last entry and remove trailing \n at end
                #print(line.split(' ')[-1].strip())
                points.append(float(line.split(' ')[-1].strip()))
    return(points)

def band_plot(prefix, xticks):
    fig, (bnd, dos) = plt.subplots(1, 2, sharey=True, \
            gridspec_kw={'width_ratios':[4, 1]})
    fig.subplots_adjust(wspace=0)

    # Load data from bands.dat.gnu
    bandData = np.loadtxt(f'./{prefix.lower()}/bs/bands.dat.gnu')
    k = np.unique(bandData[:, 0])
    bands = np.reshape(bandData[:, 1], (-1, len(k)))

    dosData = np.loadtxt(f'./{prefix.lower()}/nscf/{prefix.lower()}.dos')
    energy = dosData[:, 0]
    density = dosData[:, 1]

    ef = get_fermi(prefix)

    # Plot band structure
    for band in range(len(bands)):
        bnd.plot(k, bands[band, :]-ef, c='b')

    # Plot dotted line at Fermi energy
    bnd.axhline(0, c='red', ls=':')   

    # Add the x and y-axis labels
    bnd.set_ylabel('Energy$-$E$_F$ (eV)')

    # Label high-symmetry points
    bnd.set_xticks(get_sym_points(prefix), xticks)
    bnd.grid(visible=True, axis='x')
    bnd.set_xlim(0, k[-1])
    bnd.set_ylim (-15, 15)

    # Plot DOS
    dos.plot(density, energy - ef, c='b')

    # Set axis limits
    windowFactor = 1.05
    dos.set_xlim(0, np.max(density) * windowFactor)

    # Plot dotted line at Fermi energy
    dos.axhline(0, c='red', ls=':')   

    dos.set_xticks([])
    dos.set_xlabel('DOS')

    # Save figure to PDF
    plt.savefig(f"./{prefix}_bands.pdf")

    # Show figure
    plt.show()
    plt.close()

def phonon_plot(prefix, xticks):
    fig, (phonon, dos) = plt.subplots(1, 2, sharey=True, \
            gridspec_kw={'width_ratios':[4, 1]})
    fig.subplots_adjust(wspace=0)

    # Load data from file
    ## Note:  Band energies have unit cm^-1 in these files
    phononData = np.loadtxt(f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp')
    qPoints = phononData[:, 0]
    bands = phononData[:, 1:] * CM2MEV

    dosData = np.loadtxt(f'./{prefix.lower()}/ph/{prefix.lower()}.dos')
    frequency = dosData[:, 0] * CM2MEV
    density = dosData[:, 1]

    # Plot phonon dispersion
    for band in range(len(bands[0])):
        phonon.plot(qPoints, bands[:, band], c='b')

    # Set the axis limits
    windowFactor = 1.05
    phonon.set_xlim(0, qPoints[-1])
    phonon.set_ylim(np.min(bands) * windowFactor, np.max(bands) * windowFactor)

    # Add the y-axis label
    phonon.set_ylabel('$\omega$ (meV)')

    # Label high-symmetry points
    phonon.set_xticks(get_sym_points(prefix), xticks)
    phonon.grid(visible=True, axis='x')
    if phonon.get_ylim()[0] != 0 :
        phonon.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        dos.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)

    # Plot DOS
    dos.plot(density, frequency, c='b')

    # Set axis limits
    dos.set_xlim(0, np.max(density) * windowFactor)

    dos.set_xticks([])
    dos.set_xlabel('DOS')


    # Save figure to PDF
    plt.savefig(f"./{prefix}_phonons.pdf")

    # Show figure
    plt.show()
    plt.close()

#### Isotropic gap (real and imaginary)
def gap_iso_real_imag(prefix, temp=0.3, font=12):
    ##load data
    imag_iso=np.loadtxt(f'./{prefix}/epw/{prefix}.imag_iso_00{temp}0', skiprows=1)*1000
    imag_pade=np.loadtxt(f'./{prefix}/epw/{prefix}.pade_iso_00{temp}0', skiprows=1)*1000
    #imag_acon=np.loadtxt(f'./{prefix}/epw/{prefix}.acon_iso_000.30', skiprows=1)*1000

    fig = plt.figure(figsize=(14.5, 5.0))
    ax1 = fig.add_subplot(1,2,1)
    ax2 = fig.add_subplot(1,2,2)

    #plot gap along imaginary axis
    #plt.plot(imag_iso[:,0],imag_iso[:,1])
    ax1.plot(imag_iso[:,0],imag_iso[:,2],color='k')
    ax1.set_title(f'Gap conv. along Im. axis at T = {temp} K',fontsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.tick_params(axis="y", labelsize=font)

    ax1.set_ylabel('$\Delta$ [meV]',fontsize=font)
    ax1.set_xlabel('$\omega$ [meV]',fontsize=font)

    ax2.plot(imag_pade[:,0],imag_pade[:,3],color='k')
    ax2.plot(imag_pade[:,0],imag_pade[:,4],color='r')

    #ax2.plot(imag_acon[:,0],imag_acon[:,3],color='crimson',linestyle='--')
    #ax2.plot(imag_acon[:,0],imag_acon[:,4],color='royalblue',linestyle='--')

    ax2.legend(['Re($\Delta$): Pade approx.','Im($\Delta$): Pade approx.',
                'Re($\Delta$): Analytic cont.','Im($\Delta$): Analytic cont.'],fontsize=font-2.0)
    ax2.set_ylabel('$\Delta$ [meV]',fontsize=font)
    ax2.set_xlabel('$\omega$ [meV]',fontsize=font)
    ax2.tick_params(axis="y", labelsize=font)
    ax2.tick_params(axis="x", labelsize=font)
    ax2.set_title(f'Gap conv. using Pade approx. at T = {temp} K',fontsize=font)
    
    ax2.set_xlabel('$\omega$ [meV]',fontsize=font)
    plt.tight_layout()
    plt.savefig(f"./{prefix}_iso_gap_real_imag.pdf")
    plt.show()
    
#### Isotropic gap (Imaginary)
def gap_iso_imag(prefix, font=12):
    ##load data
    imag_iso=np.loadtxt(f'./{prefix}/epw/{prefix}.imag_iso_000.30', skiprows=1)*1000
    
    fig = plt.figure(figsize=(5.5, 4.0))
    ax1 = fig.add_subplot(1,1,1)

    #plot gap along imaginary axis
    #plt.plot(imag_iso[:,0],imag_iso[:,1])
    ax1.plot(imag_iso[:,0],imag_iso[:,2])
    ax1.tick_params(axis="x", labelsize=font)
    ax1.tick_params(axis="y", labelsize=font)

    ax1.set_ylabel('$\Delta$ [meV]',fontsize=font)
    ax1.set_xlabel('$\omega$ [meV]',fontsize=font)
    plt.tight_layout()
    plt.savefig(f"./{prefix}_iso_gap_imag.pdf")
    plt.show()
    
#### Isotropic gap (Imaginary, real and ) vs. temeprature

def gap_iso_real_imag_temp(prefix, home, tempmax, font=12):
    #dirctory
    #dir_list = os.listdir(f'./{prefix}/epw/')
    os.chdir(home)
    os.chdir(f'./{prefix}/epw')
    dir_list = os.listdir(os.getcwd())
    #dir_list = os.listdir(filepath)
    #print(dir_list)
    gap0_imag = []
    gap0_pade = []
    #gap0_acon = []
    for i in range(len(dir_list)):
        if fnmatch.fnmatch(dir_list[i], "*.imag_iso*"):
            gap0_imag.append(dir_list[i])
            #print(gap0_imag)
            gap0_imag = sorted(gap0_imag)
        if fnmatch.fnmatch(dir_list[i], "*.pade_iso*"):
            gap0_pade.append(dir_list[i])
            gap0_pade = sorted(gap0_pade)
#         if fnmatch.fnmatch(dir_list[i], "*.acon_iso*"):
#             gap0_acon.append(dir_list[i])
#             gap0_acon = sorted(gap0_acon)
    #print(gap0_imag)
    #print(gap0_pade)
    #print(gap0_acon)
    imag_delta = np.zeros(len(gap0_imag))
    pade_delta = np.zeros(len(gap0_pade))
    #acon_delta = np.zeros(len(gap0_acon))
    
    for i in range(len(gap0_imag)):
        dummy, dummy, imag_delta[i] = np.loadtxt(gap0_imag[i],unpack=True, skiprows=1, max_rows=1)
        imag_delta[i] = imag_delta[i]*1000 #Convert to meV
        #
    for i in range(len(gap0_pade)):
        dummy, dummy, dummy, pade_delta[i], dummy = np.loadtxt(gap0_pade[i],unpack=True, skiprows=1, max_rows=1)
        pade_delta[i] = pade_delta[i]*1000 #Convert to meV
        #
#     for i in range(len(gap0_acon)):
#         dummy, dummy, dummy, acon_delta[i], dummy = np.loadtxt(gap0_acon[i],unpack=True, skiprows=1, max_rows=1)
#         acon_delta[i] = acon_delta[i]*1000 #Convert to meV
        #
    # print(imag_delta)
    # print(pade_delta)
    # print(acon_delta)
    imag_temp = []
    pade_temp = []
    #acon_temp = []
    
    for fname in gap0_imag:
        res =  re.findall("imag_iso_(\S+)",fname)
        if not res: continue
        imag_temp.append(float(res[0]))
    #print(imag_temp)
    #
    for fname in gap0_pade:
        res =  re.findall("pade_iso_(\S+)",fname)
        if not res: continue
        pade_temp.append(float(res[0]))
    #print(pade_temp)
    #
#     for fname in gap0_acon:
#         res =  re.findall("acon_iso_(\S+)",fname)
#         if not res: continue
#         acon_temp.append(float(res[0]))
    #print(acon_temp)
    ##Plot    
    fig = plt.figure(figsize=(4.5, 3.5))
    ax1 = fig.add_subplot(1,1,1)
    ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
    ax1.set_xlabel('Temeperature (K)', fontsize=font)
    ax1.set_xlim(0,tempmax)
    ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.plot(imag_temp, imag_delta, linestyle = '-', marker='o', c='k', label='Im. axis')
    ax1.plot(pade_temp, pade_delta, linestyle = '--', marker='o', c='r', label='Pade approx.')
    ax1.legend()
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_iso_gap_real_imag_vs_Temp.pdf")
    plt.show()
    
#### Isotropic gap (Imaginary, real and ) vs. temeprature

def gap_iso_imag_temp(prefix, home, tempmax, font=12):
    #dirctory
    os.chdir(home)
    os.chdir(f'./{prefix}/epw')
    dir_list = os.listdir(os.getcwd())
    #dir_list = os.listdir(f'./{prefix}/epw')
    gap0_imag = []
    
    for i in range(len(dir_list)):
        if fnmatch.fnmatch(dir_list[i], "*.imag_iso*"):
            gap0_imag.append(dir_list[i])
            gap0_imag = sorted(gap0_imag)
        
    #print(gap0_imag)
    
    imag_delta = np.zeros(len(gap0_imag))
    
    for i in range(len(gap0_imag)):
        dummy, dummy, imag_delta[i] = np.loadtxt(gap0_imag[i],unpack=True, skiprows=1, max_rows=1)
        imag_delta[i] = imag_delta[i]*1000 #Convert to meV
        #
    # print(imag_delta)
   
    imag_temp = []
    pade_temp = []
    acon_temp = []
    
    for fname in gap0_imag:
        res =  re.findall("imag_iso_(\S+)",fname)
        if not res: continue
        imag_temp.append(float(res[0]))
    #print(imag_temp)
    
    ##Plot
    fig = plt.figure(figsize=(4.5, 3.5))
    ax1 = fig.add_subplot(1,1,1)
    ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
    ax1.set_xlabel('Temeperature (K)', fontsize=font)
    ax1.set_xlim(0,tempmax)
    ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.plot(imag_temp, imag_delta, linestyle = '-', marker='o', c='k', label='Im. axis')
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_iso_gap_imag_vs_Temp.pdf")
    plt.show()
    
def max_eig_temp(prefix, home, filename, font=12):
    os.chdir(home)
    #os.chdir(f'./{prefix}/epw')

    with open(f'./{prefix}/epw/{filename}','r') as f: 
        lines = f.readlines()
        for index, line in enumerate(lines):
            if "eigenvalue  " in line:
                temp_vs_eig_lines=lines[index+2:index+17]
    temp_vs_maxeigen = np.zeros((len(temp_vs_eig_lines),2))
    for i in range(len(temp_vs_eig_lines)):
        temp_vs_maxeigen[i][0] = float(temp_vs_eig_lines[i][9:17])
        temp_vs_maxeigen[i][1] = float(temp_vs_eig_lines[i][21:32])
    #print(temp_vs_maxeigen)
    fig = plt.figure(figsize=(5.5, 4.0))
    ax1 = fig.add_subplot(1,1,1)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_xlabel('Temeperature (K)', fontsize=font)
    ax1.set_ylabel('Max. Eigenvalue', fontsize=font)
    ax1.set_ylim(0,max(temp_vs_maxeigen[:,0])+0.5)
    ax1.set_ylim(0,max(temp_vs_maxeigen[:,1])+0.5)
    ax1.axhline(1, c='k', ls=':')   
    ax1.plot(temp_vs_maxeigen[:,0], temp_vs_maxeigen[:,1],marker='o')
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_max_eig_value_vs_Temp.pdf")
    plt.show()
    
    
##anisotropic plots #####

def plot_lambda(prefix, home, font=12):
    os.chdir(home)
    lam, rho = np.loadtxt(f"./{prefix}/epw/{prefix}.lambda_pairs", unpack=True, skiprows=1)
    lam_pair = np.column_stack((lam,rho))

    lam, rho = np.loadtxt(f"./{prefix}/epw/{prefix}.lambda_k_pairs", unpack=True, skiprows=1)
    lam_k_pair = np.column_stack((lam,rho))

    fig = plt.figure(figsize=(10.5, 4.5))
    ax1 = fig.add_subplot(1,2,1)
    ax2 = fig.add_subplot(1,2,2)

    ax1.plot(lam_pair[:,0], lam_pair[:,1], c='k', label=r'$\rho(\lambda_{nk, mk+q})$')
    ax1.fill(lam_pair[:,0], lam_pair[:,1], 'gray', alpha=0.5)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.set_xlim(0,max(lam_pair[:,0]))
    ax1.set_ylim(0,max(lam_pair[:,1]))
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_yticks(())
    #ax1.set_ylabel('$\Delta$ [meV]',fontsize=font)
    ax1.set_xlabel(r'$\lambda_{nk, mk+q}$',fontsize=font)

    ax2.plot(lam_k_pair[:,0], lam_k_pair[:,1], c='k', label=r'$\rho(\lambda_{nk})$')
    ax2.fill(lam_k_pair[:,0], lam_k_pair[:,1], 'gray', alpha=0.5)
    ax2.set_xlim(0,max(lam_k_pair[:,0]))
    ax2.set_ylim(0,max(lam_k_pair[:,1]))
    ax2.tick_params(axis="y", labelsize=font)
    ax2.tick_params(axis="x", labelsize=font)
    ax2.set_xlabel(r'$\lambda_{nk}$', fontsize=font)
    ax2.set_yticks(())
    plt.tight_layout()
    plt.savefig(f"./{prefix}_lambda_pairs.pdf")
    plt.show()
    
### a2f plot ###
def plot_a2f(prefix, home, font=12):
    os.chdir(home)
    #dataset
    #a2f = np.loadtxt(f"./{prefix}/epw/{prefix}.a2f", skiprows=1, max_rows=500, usecols=(0,1,11))
    a2f = np.loadtxt(f"./{prefix}/epw/{prefix}.a2f", skiprows=1, max_rows=500, usecols=(0,1,11))

    fig = plt.figure(figsize=(4.5, 3.5))
    ax1 = fig.add_subplot(1,1,1)

    ax1.set_xlabel(r'$\omega$ (meV)')
    ax1.set_xlim(0,max(a2f[:,0]))
    ax1.set_ylim(0,max(a2f[:,1])+0.25)
    ax1.plot(a2f[:,0], a2f[:,1], color='k', label=r'$\alpha^2F(\omega)$')
    ax1.plot(a2f[:,0], a2f[:,2], color='r', label=r'$\lambda$')
#     ax1.plot(a2f[:,0], a2f[:,1], color='k', label=r'$\alpha^2F(\omega)$')
#     ax1.plot(a2f[:,0], a2f[:,2], color='r', label=r'$\lambda$')
    ax1.legend()
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_a2f_plot.pdf")
    plt.show()
    
    
##anisotropic gap
def gap_conv_aniso_real_imag(prefix, home, temp=10, font=12):
    os.chdir(home)
    fig = plt.figure(figsize=(10.5, 4.0))
    
    ax1 = fig.add_subplot(1,2,1)
    ax2 = fig.add_subplot(1,2,2)
    

    imag_gap_aniso = np.loadtxt(f"./{prefix}/epw/{prefix}.imag_aniso_0{temp}.00", skiprows=1, usecols=(0,3))
    imag_gap_aniso = imag_gap_aniso*1000

    real_gap_pade_aniso = np.loadtxt(f"./{prefix}/epw/{prefix}.pade_aniso_0{temp}.00", skiprows=1, usecols=(0,4))
    real_gap_pade_aniso = real_gap_pade_aniso*1000

    ax1.set_ylabel(r'$\Delta_{nk}$ (meV)',fontsize=font)
    ax1.set_xlabel(r'i$\omega$ [meV]',fontsize=font)
    ax1.set_xlim(0,max(imag_gap_aniso[:,0]))
    ax1.set_ylim(-2,max(imag_gap_aniso[:,1])+3)
    ax1.plot(imag_gap_aniso[:,0], imag_gap_aniso[:,1],',')
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_title(f"Gap convergence at T = {temp} K")

    ax2.tick_params(axis="y", labelsize=font)
    ax2.tick_params(axis="x", labelsize=font)
    ax2.set_ylabel(r'$\Delta_{nk}$ (meV)',fontsize=font)
    ax2.set_xlabel(r'$\omega$ [meV]',fontsize=font)
    ax2.set_xlim(0,max(real_gap_pade_aniso[:,0]))
    ax2.set_ylim(-100,100)
    ax2.plot(real_gap_pade_aniso[:,0], real_gap_pade_aniso[:,1], ',')

    ax2.set_title(f"Gap convergence at T = {temp} K")
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_gap_conv_re_im.pdf")
    plt.show()

##anisotropic gap
def gap_conv_aniso_imag(prefix, home, temp=10, font=12):
    os.chdir(home)
    fig = plt.figure(figsize=(6.5, 4.0))
    
    ax1 = fig.add_subplot(1,2,1)  

    imag_gap_aniso = np.loadtxt(f"./{prefix}/epw/{prefix}.imag_aniso_0{temp}.00", skiprows=1, usecols=(0,3))
    imag_gap_aniso = imag_gap_aniso*1000
    ax1.set_ylabel(r'$\Delta_{nk}$ (meV)',fontsize=font)
    ax1.set_xlabel(r'i$\omega$ [meV]',fontsize=font)
    ax1.set_xlim(0,max(imag_gap_aniso[:,0]))
    ax1.set_ylim(-2,max(imag_gap_aniso[:,1])+3)
    ax1.plot(imag_gap_aniso[:,0], imag_gap_aniso[:,1],',')
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_title(f"Gap convergence at T = {temp} K")

    plt.tight_layout()
    plt.savefig(f"./{prefix}_gap_conv_re_im.pdf")
    plt.show()
    
#### Gap vs. Temperature #####
def gap_aniso_temp(prefix, home, tempmax=30, font=12):
    #directory path
    os.chdir(home)
    os.chdir(f'./{prefix}/epw')
    dir_list = os.listdir(os.getcwd())

    gap0_aniso_files = []
    for i in range(len(dir_list)):
        if fnmatch.fnmatch(dir_list[i], "*.imag_aniso_gap0*") and len(dir_list[i]) == 27:
            gap0_aniso_files.append(dir_list[i])
            gap0_aniso_files = sorted(gap0_aniso_files)
    dict_files={}
    for i in range(len(gap0_aniso_files)):
        dict_files[gap0_aniso_files[i]] = np.loadtxt(gap0_aniso_files[i], skiprows=1)

    fig = plt.figure(figsize=(5.0, 4.0))
    ax1 = fig.add_subplot(111)
    
    for i in range(len(gap0_aniso_files)):
        ax1.plot(dict_files[gap0_aniso_files[i]][:,0], dict_files[gap0_aniso_files[i]][:,1], color='blue')

    ax1.set_xlabel('Temeperature (K)', fontsize=font)
    ax1.set_xlim(0,tempmax)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
    ax1.set_ylim(0,15)
    #ax1.annotate(r'$\pi$', (7.5, 3), fontsize=font)
    #ax1.annotate(r'$\sigma$', (7.5, 10), fontsize=font)

    #plt.title('Superconducting Gap vs. Temperature', fontsize=font)
    plt.tight_layout()
    plt.savefig(f"./{prefix}_gap_aniso_vs_temp.pdf")
    plt.show()
    
## Quasiparticle DOS
def plot_qpdos(prefix, home, filename ='epw1.out', temp=10, font=12):
    #directory path
    os.chdir(home)
    ## data file 
    qdos = np.loadtxt(f"./{prefix}/epw/{prefix}.qdos_010.00", skiprows=1)

    with open(f'./{prefix}/epw/{filename}','r') as f:
        lines = f.readlines()
        itera = 0
        for index, line in enumerate(lines):
            if "DOS" in line and itera == 0:
                DOS_value=lines[index]
                itera = itera + 1

    DOS_value = float(DOS_value[-22:-5])

    fig = plt.figure(figsize=(4.5, 4.0))
    ax1 = fig.add_subplot(111)

    ax1.set_xlabel(r'$\omega$ (meV)', fontsize=font)
    #ax1.set_xlim(0,max(qdos[:,0])*1000*0.2)
    #ax1.set_xticks(fontsize=font)
    ax1.set_xlim(0,15)
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    ax1.set_ylabel(r'$N_s(\omega)/N_F$', fontsize=font)
    ax1.plot(qdos[:,0]*1000, qdos[:,1]/DOS_value, color='k')

    plt.tight_layout()
    plt.savefig(f"./{prefix}_Qpdos_{temp}.pdf")
    plt.show()
