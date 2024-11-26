import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import re
import fnmatch
import os

from EPWpy.utilities.constants import CM2MEV

def get_fermi(prefix):
    try:
        ef = float(next(line for line in open(f"./{prefix}/scf/scf.out") if "Fermi energy" in line or "highest" in line).split()[-2])
        return ef
    except (FileNotFoundError, StopIteration):
        print(f"Warning: Could not find 'Fermi energy' or 'highest' in ./{prefix}/scf/scf.out")
        return None
    except ValueError:
        print("Warning: Failed to convert extracted value to float.")
        return None

# Extract high-symmetry points from the specified file.
def get_sym_points(prefix, out_file=None):
    """
    Parameters:
    - prefix (str): Prefix for the file.
    - out_file (str): Path to the symmetry point data file.

    Returns:
    - points (list): List of symmetry point coordinates.
    """
    if out_file is None:
        out_file = f"./{prefix}/bs/bands.out"
    points = []
    try:
        with open(out_file) as text_file:
            for line in text_file:
                if re.search("coordinate", line):
                    #get last entry and remove trailing \n at end
                    points.append(float(line.split(' ')[-1].strip()))
    except FileNotFoundError:
        raise FileNotFoundError(f"Symmetry points file '{out_file}' not found.")
    except ValueError:
        raise ValueError(f"Failed to parse symmetry points from '{out_file}'")
    return points

def band_plot(prefix, xticks, band_file=None, sym_file=None, ylim=(-15, 15)):
    """
    Plot the electronic band structure.

    Parameters:
    - prefix (str): Prefix for the file.
    - xticks (list): List of x-axis tick labels for symmetry points.
    - band_file (str): Path to the band structure data file (optional). Default is './<prefix>/bs/bands.dat.gnu'.
    - sym_file (str): Path to the symmetry points file (optional).
    - ylim (tuple): Y-axis limits for the plot.
    """

    # Default data file if not provided
    if band_file is None:
        band_file = f'./{prefix.lower()}/bs/bands.dat.gnu'

    # Load data from the specified file
    bandData = np.loadtxt(band_file)
    k = np.unique(bandData[:, 0])
    bands = np.reshape(bandData[:, 1], (-1, len(k)))
    ef = get_fermi(prefix)

    # Extract symmetry points
    sym_points = get_sym_points(prefix, out_file=sym_file)
    if len(sym_points) != len(xticks):
        raise ValueError("Number of symmetry points does not match number of xticks labels.")

    # Create the plot
    fig, bnd = plt.subplots(figsize=(4.5, 3))

    # Plot band structure
    for band in range(len(bands)):
        bnd.plot(k, bands[band, :] - ef, c='k', lw=0.8)

    # Plot dotted line at Fermi energy
    bnd.axhline(0, c='red', ls=':')

    # Add x and y-axis labels and grid
    bnd.set_ylabel('Energy$-$E$_F$ (eV)')
    bnd.set_xticks(sym_points)
    bnd.set_xticklabels(xticks)
    bnd.grid(visible=True, axis='x')

    # Set plot limits
    bnd.set_xlim(0, k[-1])
    bnd.set_ylim(ylim)
    bnd.yaxis.set_minor_locator(AutoMinorLocator(2))

    # Save the figure
    plt.savefig(f"./{prefix}_band.pdf")
    print(f"Plot saved as: {prefix}_band.pdf")
    # Show the figure
    plt.show()
    plt.close()


def bandos_2plot(prefix, xticks, band_file=None, dos_file=None, sym_file=None, ylim=(-15, 15)):
    """
    Plot the electronic band structure and DOS side-by-side.

    Parameters:
    - prefix (str): Prefix for identifying the project files.
    - xticks (list): List of x-axis tick labels for symmetry points.
    - band_file (str): Path to the band structure data file (optional). Default is './<prefix>/bs/bands.dat.gnu'.
    - dos_file (str): Path to the DOS data file (optional). Default is './<prefix>/<type_run>/<prefix>.dos'.
    - ylim (tuple): Y-axis limits for the plot.
    """

    # Default band file if not provided
    if band_file is None:
        band_file = f'./{prefix.lower()}/bs/bands.dat.gnu'

    # Default DOS file if not provided
    if dos_file is None:
        dos_file = f'./{prefix.lower()}/nscf2/{prefix.lower()}.dos'

    sym_points = get_sym_points(prefix, out_file=sym_file)
    if len(sym_points) != len(xticks):
        raise ValueError("Number of symmetry points does not match number of xticks labels.")
        
    # Load band data
    bandData = np.loadtxt(band_file)
    k = np.unique(bandData[:, 0])
    bands = np.reshape(bandData[:, 1], (-1, len(k)))

    # Load DOS data
    dosData = np.loadtxt(dos_file)
    energy = dosData[:, 0]
    density = dosData[:, 1]

    # Get Fermi energy
    ef = get_fermi(prefix)

    # Create the plot
    fig, (bnd, dos) = plt.subplots(1, 2, sharey=True, gridspec_kw={'width_ratios': [4, 1]}, figsize=(6, 3))
    fig.subplots_adjust(wspace=0.06, hspace=0.06)

    # Plot band structure 
    for band in range(len(bands)):
        bnd.plot(k, bands[band, :] - ef, c='k', lw=0.8)

    # Plot dotted line at Fermi energy
    bnd.axhline(0, c='red', ls=':')

    # Add x and y-axis labels
    bnd.set_ylabel('Energy$-$E$_F$ (eV)')
    bnd.set_xticks(sym_points)
    bnd.set_xticklabels(xticks)
    bnd.grid(visible=True, axis='x')
    bnd.set_xlim(0, k[-1])
    bnd.set_ylim(ylim)
    bnd.yaxis.set_minor_locator(AutoMinorLocator(2))

    # Plot DOS 
    dos.plot(density, energy - ef, c='k', lw=0.8)
    windowFactor = 1.05
    dos.set_xlim(0, np.max(density) * windowFactor)
    dos.yaxis.set_minor_locator(AutoMinorLocator(2))
    dos.axhline(0, c='red', ls=':')
    dos.set_xlabel('DOS \n (States/eV)')

    # Save the figure
    plt.savefig(f"./{prefix}_band_dos.pdf")
    print(f"Plot saved as: {prefix}_band_dos.pdf")
    # Show the figure
    plt.show()
    plt.close()

# Phonon band plot


def phband_plot(prefix, xticks, band_file=None, sym_file=None):
    """
    Plot phonon dispersion curves, supporting multiple file formats (e.g., pb.freq.gp, phband.dat).
    Parameters:
    - prefix (str): Prefix for identifying the project files.
    - xticks (list): List of x-axis tick labels for symmetry points.
    - band_file: Path to the phonon band structure data file.
    - sym_file:high-symmetry coordinates
    """
    try:
        if band_file is None:
            band_file = f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp'
        print(f"Reading data from: {band_file}")
        with open(band_file, 'r') as f:
            first_line = f.readline().strip().split()
            num_columns = len(first_line)

        # Load the data
        data = np.loadtxt(band_file)

        if num_columns > 2:
            q_points = data[:, 0]  # q-points
            bands = data[:, 1:] * CM2MEV  # cm-1 to meV
        else:
            q_points = data[:, 0] 
            bands = data[:, 1].reshape(-1, 1) # meV

        # Identify breaks in q-points to avoid connecting segments
        discontinuities = np.where(np.diff(q_points) < 0)[0] + 1
        segments = np.split(q_points, discontinuities)
        band_segments = [np.split(bands[:, band], discontinuities) for band in range(bands.shape[1])]

        sym_points = get_sym_points(prefix, out_file=sym_file)
        if len(sym_points) != len(xticks):
            raise ValueError("Number of symmetry points does not match number of xticks labels.")

        # Create the plot
        fig, ax = plt.subplots(figsize=(4.5, 3))

        for band in range(bands.shape[1]):
            for i, segment in enumerate(segments):
                ax.plot(segment, band_segments[band][i], c='k', lw=0.8)

        # Set axis limits
        window_factor = 1.05
        ax.set_xlim(0, q_points[-1])
        ax.set_ylim(np.min(bands) * window_factor, np.max(bands) * window_factor)
        ax.yaxis.set_minor_locator(AutoMinorLocator(2))
        
        # Add labels and grid
        ax.set_ylabel(r'$\omega$ (meV)')
        ax.set_xticks(sym_points)
        ax.set_xticklabels(xticks)
        ax.grid(visible=True, axis='x')

        # Add a horizontal line at 0 for negative frequencies
        if np.min(bands) < 0:
            ax.axhline(y=0, color='gray', linestyle='--', linewidth=0.5)

        plt.savefig(f"./{prefix}_phonon_dispersion.pdf")
        print(f"Plot saved as: {prefix}_phonon_dispersion.pdf")
        plt.show()
        plt.close()

    except Exception as e:
        print(f"Error while processing {band_file}: {e}")
        raise


# plot both phonon band and DOS
def phonon_plot(prefix, xticks, band_file=None, dos_file=None):
    """
    - xticks (list): List of x-axis tick labels for symmetry points.
    - band_file (str): Path to the phonon band structure data file (optional). Default is './<prefix>/ph/<prefix>.freq.gp'.
    - dos_file (str): Path to the phonon DOS data file (optional). Default is './<prefix>/ph/<prefix>.dos'.
    """
    # Default file paths if not provided
    if band_file is None:
        band_file = f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp'
    if dos_file is None:
        dos_file = f'./{prefix.lower()}/ph/{prefix.lower()}.dos'

    # Load data from the band and DOS files
    phononData = np.loadtxt(band_file)
    qPoints = phononData[:, 0]
    bands = phononData[:, 1:] * CM2MEV  # Convert to meV

    dosData = np.loadtxt(dos_file)
    frequency = dosData[:, 0] * CM2MEV  # Convert to meV
    density = dosData[:, 1]

    # Set the figure size for consistent height and reduced width
    fig, (phonon, dos) = plt.subplots(1, 2, sharey=True, gridspec_kw={'width_ratios': [4, 1]}, figsize=(6, 3))
    fig.subplots_adjust(wspace=0.08)

    # Plot phonon dispersion
    for band in range(bands.shape[1]):
        phonon.plot(qPoints, bands[:, band], c='k', lw=0.8)  # Consistent color and line width

    # Set axis limits for phonon band plot
    windowFactor = 1.05
    phonon.set_xlim(0, qPoints[-1])
    phonon.set_ylim(np.min(bands) * windowFactor, np.max(bands) * windowFactor)
    phonon.yaxis.set_minor_locator(AutoMinorLocator(2))

    # Add y-axis label and grid
    phonon.set_ylabel(r'$\omega$ (meV)')
    phonon.set_xticks(get_sym_points(prefix), xticks)
    phonon.grid(visible=True, axis='x')

    # Add horizontal line at zero frequency if needed
    if np.min(bands) < 0:
        phonon.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        dos.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)

    # Plot phonon DOS
    dos.plot(density, frequency, c='k', lw=0.8)  # Consistent color and line width

    # Set axis limits for DOS
    dos.set_xlim(0, np.max(density) * windowFactor)
    dos.yaxis.set_minor_locator(AutoMinorLocator(2))

    # Add x-axis label for DOS
    dos.set_xlabel('PhDOS \n (States/meV)')

    # Save the figure
    plt.savefig(f"./{prefix}_phonons.pdf")
    print(f"Plot saved as: {prefix}_phonons.pdf")

    # Show the figure
    plt.show()
    plt.close()

### a2f plot ###
def plot_a2f(prefix, data_file=None, nqsmear=10, font=8):
     # Default file paths if not provided
    if data_file is None:
        data_file = f"./{prefix}/epw/{prefix}.a2f"

    a2f = np.loadtxt(data_file, skiprows=1, max_rows=500)

    fig = plt.figure(figsize=(4.0, 3.0))
    ax1 = fig.add_subplot(1,1,1)

    ax1.set_xlabel(r'$\omega$ (meV)', fontsize=font)
    ax1.set_ylabel(r'$\alpha^2F(\omega)$', fontsize=font)
    ax1.set_xlim(0,max(a2f[:,0]))
    ax1.set_ylim(0,max(a2f[:,nqsmear+1])+0.25)
    ax1.plot(a2f[:,0], a2f[:,1], color='k', lw=0.8, label=r'$\alpha^2F(\omega)$')
    ax1.plot(a2f[:,0], a2f[:,nqsmear+1], color='k', linestyle='--', lw=1, label=r'$\lambda$')
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.legend()
    ax1.tick_params(axis="y", labelsize=font)
    ax1.tick_params(axis="x", labelsize=font)
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_a2f_plot.pdf")
    print(f"Plot saved as: {prefix}_a2f_plot.pdf")
    plt.show()

#### Isotropic gap (real and imaginary) convergence

def gap_iso_real_imag_conv(prefix, temp=0.3, font=8):
    """
    Plot the superconducting gap along the imaginary axis and Pade approximation.

    Parameters:
    - prefix (str): Directory prefix for the project files.
    - temp (float): Temperature for which the gap is calculated (in K).
    - font (int): Font size for plot labels.
    """
    try:
        # Save current working directory
        original_cwd = os.getcwd()

        # Define the EPW directory
        epw_dir = os.path.join(original_cwd, f'./{prefix}/epw')
        if not os.path.isdir(epw_dir):
            raise FileNotFoundError(f"Directory not found: {epw_dir}")

        # Navigate to the EPW directory
        os.chdir(epw_dir)

        # Load data files
        imag_iso_file = f'{prefix}.imag_iso_00{temp}0'
        imag_pade_file = f'{prefix}.pade_iso_00{temp}0'

        if not os.path.isfile(imag_iso_file):
            raise FileNotFoundError(f"File not found: {imag_iso_file}")
        if not os.path.isfile(imag_pade_file):
            raise FileNotFoundError(f"File not found: {imag_pade_file}")

        imag_iso = np.loadtxt(imag_iso_file, skiprows=1) * 1000  # Convert to meV
        imag_pade = np.loadtxt(imag_pade_file, skiprows=1) * 1000  # Convert to meV

        # Plotting
        fig = plt.figure(figsize=(12.5, 4.2))
        ax1 = fig.add_subplot(1, 2, 1)
        ax2 = fig.add_subplot(1, 2, 2)

        # Plot gap along imaginary axis
        ax1.plot(imag_iso[:, 0], imag_iso[:, 2], color='k')
        ax1.set_title(f'Gap conv. along Im. axis at T = {temp} K', fontsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax1.set_ylabel('$\Delta$ [meV]', fontsize=font)
        ax1.set_xlabel('$\omega$ [meV]', fontsize=font)

        # Plot gap using Pade approximation
        ax2.plot(imag_pade[:, 0], imag_pade[:, 3], color='k')
        ax2.plot(imag_pade[:, 0], imag_pade[:, 4], color='r')
        ax2.legend(['Re($\Delta$): Pade approx.', 'Im($\Delta$): Pade approx.'], fontsize=font - 2)
        ax2.set_ylabel('$\Delta$ [meV]', fontsize=font)
        ax2.set_xlabel('$\omega$ [meV]', fontsize=font)
        ax2.tick_params(axis="y", labelsize=font)
        ax2.tick_params(axis="x", labelsize=font)
        ax2.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax2.set_title(f'Gap conv. using Pade approx. at T = {temp} K', fontsize=font)

        # Finalize and save plot
        plt.tight_layout()
        plot_file = os.path.join(original_cwd, f"{prefix}_iso_gap_real_imag.pdf")
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        # Ensure we return to the original working directory
        os.chdir(original_cwd)

    
#### Isotropic gap (Imaginary)

def gap_iso_imag(prefix, temp=0.3, font=8):
    """
    Plot the superconducting gap along the imaginary axis.

    Parameters:
    - prefix (str): Directory prefix for the project files.
    - temp (float): Temperature for which the gap is calculated (in K).
    - font (int): Font size for plot labels.
    """
    try:
        # Save current working directory
        original_cwd = os.getcwd()

        # Define the EPW directory
        epw_dir = os.path.join(original_cwd, f'./{prefix}/epw')
        if not os.path.isdir(epw_dir):
            raise FileNotFoundError(f"Directory not found: {epw_dir}")

        # Navigate to the EPW directory
        os.chdir(epw_dir)

        # Load data
        imag_iso_file = f'{prefix}.imag_iso_00{temp}0'
        if not os.path.isfile(imag_iso_file):
            raise FileNotFoundError(f"File not found: {imag_iso_file}")

        imag_iso = np.loadtxt(imag_iso_file, skiprows=1) * 1000  # Convert to meV

        # Plotting
        fig = plt.figure(figsize=(5.5, 4.0))
        ax1 = fig.add_subplot(1, 1, 1)

        # Plot gap along imaginary axis
        ax1.plot(imag_iso[:, 0], imag_iso[:, 2])
        ax1.tick_params(axis="x", labelsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax1.set_ylabel('$\Delta$ [meV]', fontsize=font)
        ax1.set_xlabel('$\omega$ [meV]', fontsize=font)

        # Save and display the plot
        plt.tight_layout()
        plot_file = os.path.join(original_cwd, f"{prefix}_iso_gap_imag.pdf")
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        # Ensure we return to the original working directory
        os.chdir(original_cwd)

#### Isotropic gap (Imaginary, real and ) vs. temeprature
def gap_iso_real_imag_temp(prefix, tempmax, font=8):
    try:
        # Define the directory
        epw_dir = os.path.join(f'./{prefix}/epw')
        if not os.path.isdir(epw_dir):
            raise FileNotFoundError(f"Directory not found: {epw_dir}")

        # Get the list of relevant files
        gap0_imag = sorted(fnmatch.filter(os.listdir(epw_dir), "*.imag_iso*"))
        gap0_pade = sorted(fnmatch.filter(os.listdir(epw_dir), "*.pade_iso*"))

        if not gap0_imag or not gap0_pade:
            raise FileNotFoundError("No matching files found for imaginary or Pade data.")

        # Initialize arrays for gaps
        imag_delta = np.zeros(len(gap0_imag))
        pade_delta = np.zeros(len(gap0_pade))

        # Process imaginary axis data
        for i, fname in enumerate(gap0_imag):
            file_path = os.path.join(epw_dir, fname)
            try:
                _, _, imag_delta[i] = np.loadtxt(file_path, unpack=True, skiprows=1, max_rows=1)
                imag_delta[i] *= 1000  # Convert to meV
            except Exception as e:
                print(f"Error reading file: {file_path}, {e}")
                continue

        # Process Pade approximation data
        for i, fname in enumerate(gap0_pade):
            file_path = os.path.join(epw_dir, fname)
            try:
                _, _, _, pade_delta[i], _ = np.loadtxt(file_path, unpack=True, skiprows=1, max_rows=1)
                pade_delta[i] *= 1000  # Convert to meV
            except Exception as e:
                print(f"Error reading file: {file_path}, {e}")
                continue

        # Extract temperatures from file names
        imag_temp = [
            float(re.search(r"imag_iso_(\S+)", fname).group(1)) for fname in gap0_imag if re.search(r"imag_iso_(\S+)", fname)
        ]
        pade_temp = [
            float(re.search(r"pade_iso_(\S+)", fname).group(1)) for fname in gap0_pade if re.search(r"pade_iso_(\S+)", fname)
        ]

        # Plot the data
        fig, ax1 = plt.subplots(figsize=(4.5, 3.5))
        ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_xlim(0, tempmax)
        ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.plot(imag_temp, imag_delta, linestyle='-', marker='o', c='k', label='Im. axis')
        ax1.plot(pade_temp, pade_delta, linestyle='--', marker='o', c='r', label='Pade approx.')
        ax1.legend(fontsize=font - 2)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))

        plt.tight_layout()
        plot_file = f"./{prefix}_iso_gap_real_imag_vs_Temp.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")
    
#### Isotropic gap Imaginary vs. temeprature
def gap_iso_imag_temp(prefix, tempmax, font=8):
    """
    Plot the superconducting gap vs. temperature (Imaginary axis only).

    Parameters:
    - prefix (str): Directory prefix for the project files.
    - tempmax (float): Maximum temperature to display on the x-axis.
    - font (int): Font size for plot labels.
    """
    try:
        # Get current working directory to return to later
        original_cwd = os.getcwd()
        
        # Define the EPW directory
        epw_dir = os.path.join(original_cwd, f'./{prefix}/epw')
        if not os.path.isdir(epw_dir):
            raise FileNotFoundError(f"Directory not found: {epw_dir}")

        # Get the list of relevant files
        gap0_imag = sorted(fnmatch.filter(os.listdir(epw_dir), "*.imag_iso*"))
        if not gap0_imag:
            raise FileNotFoundError("No matching files found for imaginary axis data (*.imag_iso*).")

        # Initialize arrays for gaps
        imag_delta = np.zeros(len(gap0_imag))

        # Process imaginary axis data
        for i, fname in enumerate(gap0_imag):
            file_path = os.path.join(epw_dir, fname)
            try:
                _, _, imag_delta[i] = np.loadtxt(file_path, unpack=True, skiprows=1, max_rows=1)
                imag_delta[i] *= 1000  # Convert to meV
            except Exception as e:
                print(f"Error reading file: {file_path}, {e}")
                continue

        # Extract temperatures from file names
        imag_temp = [
            float(re.search(r"imag_iso_(\S+)", fname).group(1)) for fname in gap0_imag if re.search(r"imag_iso_(\S+)", fname)
        ]

        if len(imag_temp) == 0 or len(imag_delta) == 0:
            raise ValueError("No valid temperature or gap data found.")

        # Plot the data
        fig, ax1 = plt.subplots(figsize=(4.5, 3.5))
        ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_xlim(0, tempmax)
        ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.plot(imag_temp, imag_delta, linestyle='-', marker='o', c='k', label='Imag. Axis')
        ax1.legend(fontsize=font - 2)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))

        plt.tight_layout()
        plot_file = os.path.join(original_cwd, f"{prefix}_iso_gap_imag_vs_Temp.pdf")
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        # Ensure we return to the original directory
        os.chdir(original_cwd)

    
 ### FBW gap
def gap_iso_imag_fbw(prefix, tempmax, font=8):
    """
    Plot the superconducting gap vs. temperature (Imaginary axis) for FBW data.

    Parameters:
    - prefix (str): Directory prefix for the project files.
    - tempmax (float): Maximum temperature to display on the x-axis.
    - font (int): Font size for plot labels.
    """
    # Save the current working directory
    original_cwd = os.getcwd()

    try:
        # Define the FBW directory
        fbw_dir = os.path.join(original_cwd, f'./{prefix}/epw')
        if not os.path.isdir(fbw_dir):
            raise FileNotFoundError(f"Directory not found: {fbw_dir}")

        # List relevant files in the FBW directory
        gap0_imag = sorted(fnmatch.filter(os.listdir(fbw_dir), "*.imag_iso*"))
        if not gap0_imag:
            raise FileNotFoundError("No matching files found for imaginary axis data (*.imag_iso*).")

        # Initialize arrays for gaps
        imag_delta = np.zeros(len(gap0_imag))

        # Process imaginary axis data
        for i, fname in enumerate(gap0_imag):
            file_path = os.path.join(fbw_dir, fname)
            try:
                _, _, imag_delta[i], _ = np.loadtxt(file_path, unpack=True, skiprows=1, max_rows=1)
                imag_delta[i] *= 1000  # Convert to meV
            except Exception as e:
                print(f"Error reading file: {file_path}, {e}")
                continue

        # Extract temperatures from file names
        imag_temp = [
            float(re.search(r"imag_iso_(\S+)", fname).group(1)) for fname in gap0_imag if re.search(r"imag_iso_(\S+)", fname)
        ]

        # Plot the data
        fig, ax1 = plt.subplots(figsize=(4.5, 3.5))
        ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_xlim(0, tempmax)
        ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.plot(imag_temp, imag_delta, linestyle='-', marker='o', c='k', label='Imag. Axis')
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))

        plt.tight_layout()
        plot_file = os.path.join(original_cwd, f"{prefix}_iso_FBW_gap_imag_vs_Temp.pdf")
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Ensure we return to the original directory
        os.chdir(original_cwd)

   
 ### FBW-FSR gap comparison

def gap_iso_fsr_and_fbw(prefix, home, tempmax, font=8):
    # Change directory to the specified 'home' directory
    # Change directory to the specified 'home' directory
    os.chdir(home)
    
    # Get list of files in the directories
    dir_fsr = os.listdir(f'./{prefix}/epw')
    dir_fbw = os.listdir(f'./{prefix}/fbw')
    
    # Filter out files with pattern "*.imag_iso*" from FSR and FBW directories
    gap_files_imag_fsr = sorted([file for file in dir_fsr if fnmatch.fnmatch(file, "*.imag_iso*")])
    gap_files_imag_fbw = sorted([file for file in dir_fbw if fnmatch.fnmatch(file, "*.imag_iso*")])
    
    # Initialize arrays to store gap values
    gap_values_fsr = np.zeros(len(gap_files_imag_fsr))
    gap_values_fbw = np.zeros(len(gap_files_imag_fbw))
    
    # Extract gap values from files
    for i, file in enumerate(gap_files_imag_fsr):
        full_path = os.path.join(home, prefix, "epw", file)  # Construct full path
        try:
            _, _, gap_values_fsr[i] = np.loadtxt(full_path, unpack=True, skiprows=1, max_rows=1)
            gap_values_fsr[i] *= 1000  # Convert to meV
        except Exception as e:
            print(f"Error loading file {full_path}: {e}")
        
    for i, file in enumerate(gap_files_imag_fbw):
        full_path = os.path.join(home, prefix, "fbw", file)  # Construct full path
        try:
            _, _, gap_values_fbw[i], _ = np.loadtxt(full_path, unpack=True, skiprows=1, max_rows=1)
            gap_values_fbw[i] *= 1000  # Convert to meV
        except Exception as e:
            print(f"Error loading file {full_path}: {e}")
    
    # Extract temperatures from file names
    imag_temp_fsr = [float(re.findall("imag_iso_(\S+)", fname)[0]) for fname in gap_files_imag_fsr]
    imag_temp_fbw = [float(re.findall("imag_iso_(\S+)", fname)[0]) for fname in gap_files_imag_fbw]
    
    ## Plot
    fig, ax1 = plt.subplots(figsize=(4.5, 3.5))
    ax1.set_title('Superconducting Gap vs. Temperature', fontsize=font)
    ax1.set_xlabel('Temperature (K)', fontsize=font)
    ax1.set_xlim(0, tempmax)   
    
    ax1.set_ylabel(r'$\Delta_0$ (meV)', fontsize=font)
    ax1.tick_params(axis="both", labelsize=font)
    ax1.plot(imag_temp_fsr, gap_values_fsr, linestyle='-', marker='o', c='k', label='FSR')
    ax1.plot(imag_temp_fbw, gap_values_fbw, linestyle='-', marker='*', c='r', label='FBW')
    ax1.legend()
    windowFactor = 1.05
    ax1.set_ylim(0, np.max(gap_values_fsr) * windowFactor)
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_iso_FSR_FBW_gap_vs_Temp.pdf")
    plt.show()


def max_eig_temp(prefix, filename="epw2.out", nstemp=21, font=8):
    """
    Plot maximum eigenvalue vs. temperature from data file.

    Parameters:
    - prefix (str): Directory prefix for project files.
    - filename (str): File containing eigenvalue data. Default is "epw2.out".
    - nstemp (int): Number of temperature points to read. Default is 21.
    - font (int): Font size for plot labels. Default is 12.
    """
    try:
        # Construct file path
        file_path = f"./{prefix}/epw/{filename}"
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        # Read file and extract relevant lines
        with open(file_path, 'r') as f:
            lines = f.readlines()

        temp_vs_eig_lines = []
        for index, line in enumerate(lines):
            if "Temp." in line and "Max." in line:  # Identify the header
                temp_vs_eig_lines = lines[index + 2 : index + 2 + nstemp]  # Extract data lines
                break

        if not temp_vs_eig_lines:
            raise ValueError(f"Could not find 'Temp.' and 'Max.' section in {file_path}")

        # Parse temperature and eigenvalue data
        temp_vs_maxeigen = []
        for line in temp_vs_eig_lines:
            # Skip separator lines or lines with non-numeric data
            parts = line.split()
            if len(parts) < 2 or not parts[0].replace('.', '', 1).isdigit():
                continue
            temp_vs_maxeigen.append([float(parts[0]), float(parts[1])])

        if not temp_vs_maxeigen:
            raise ValueError("No valid temperature and eigenvalue data found.")

        temp_vs_maxeigen = np.array(temp_vs_maxeigen)

        # Plot the data
        fig = plt.figure(figsize=(4.5, 3.0))
        ax1 = fig.add_subplot(1, 1, 1)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_ylabel('Max. Eigenvalue', fontsize=font)
        ax1.set_xlim(0, max(temp_vs_maxeigen[:, 0]) + 0.5)
        ax1.set_ylim(0, max(temp_vs_maxeigen[:, 1]) + 0.5)
        ax1.axhline(1, c='k', ls=':', label='Threshold')
        ax1.plot(temp_vs_maxeigen[:, 0], temp_vs_maxeigen[:, 1], c='k', marker='o', label='Max. Eigenvalue')
        ax1.legend(fontsize=font - 2)

        plt.tight_layout()
        plot_file = f"./{prefix}_max_eig_value_vs_Temp.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")


##### get the q-path for phonon selfenergy and nesting function plot
def get_qpath(prefix, input_file=None, output_file=None, pattern=None):
    """
    Processes the input file to find lines matching the pattern,
    writes them to the output file, appends 1/number_of_lines to each line.

    Parameters:
    - prefix (str): The prefix for the default file names.
    - input_file (str, optional): The path to the input file. Defaults to None.
    - output_file (str, optional): The path to the output file. Defaults to None.
    - pattern (str, optional): The regex pattern to search for. Defaults to None.

    Returns:
    None
    """
    # Set default file paths if not provided
    if input_file is None:
        input_file = f"{prefix}/ph/{prefix}.freq"
    if output_file is None:
        output_file = f"{prefix}/ph/{prefix}_band.kpt"
        
    if pattern is None:
        pattern = r'\s{10}'  # The pattern to grep for (exactly 10 whitespace characters)
    
    # Step 1: Read lines from input_file that contain the pattern
    with open(input_file, 'r') as infile:
        lines = [line for line in infile if re.search(pattern, line)]
    
    # Step 2: Calculate 1/number_of_lines 
    number_of_lines = len(lines)
    if number_of_lines > 0:
        value_to_append = round(1 / number_of_lines, 8)
    else:
        value_to_append = 0  # To handle the case where no lines match the pattern

    # Step 3: Write the header line and the modified lines to the output file
    with open(output_file, 'w') as outfile:
        outfile.write(f"{number_of_lines} Cartesian\n")  # Write the header line
        for line in lines:
            outfile.write(f"{line.strip()} {value_to_append:.8f}\n")  # Write modified lines

    # Step 4: Check if the file was created and modified successfully
    if os.path.exists(output_file):
        print(f"File {output_file} has been created successfully.")
    else:
        print(f"Error: File {output_file} was not created.")

### extract the nesting function from std.out file
def extract_nesting(prefix, input_file=None, output_file=None, pattern=None):
    """
    Generates the prefix.nesting_fn file by extracting lines from epw4.out that
    match the pattern 'Nesting function (q)= ', extracting the 4th field,
    numbering the lines, and writing to pb.nesting_fn.
    """
    # Set default file paths if not provided
    if input_file is None:
        input_file = f"{prefix}/epw/epw3.out"
    if output_file is None:
        output_file = f"{prefix}/epw/{prefix}.nesting_fn"
    if pattern is None:
        pattern = re.compile(r'Nesting function \(q\)= ')  
        
    # Open the output file in write mode
    with open(output_file, 'w') as outfile:
        # Write the header
        outfile.write("#iq Nesting function (q)\n")
        
        # Open the input file and process lines
        with open(input_file, 'r') as infile:
            lines = infile.readlines()
        
        # Filter and process matching lines
        filtered_lines = []
        for line in lines:
            if pattern.search(line):
                # Extract the 4th field
                fields = line.split()
                if len(fields) >= 4:
                    filtered_lines.append(fields[3])
        
        # Write the filtered lines with numbering
        for idx, value in enumerate(filtered_lines, start=1):
            outfile.write(f"{idx} {value}\n")


### plot nesting function ####

def nesting_plot(prefix, xticks, nestData=None, sym_file=None, phononData=None):
    # Load data from file
    ## get the x-coordinates from phonon freq data
    if phononData is None:
        phononData = np.loadtxt(f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp')
    
    qPoints = phononData[:, 0]
    
    if nestData is None or isinstance(nestData, str):
        nest_file = nestData if nestData else f'./{prefix.lower()}/epw/{prefix.lower()}.nesting_fn'
        nestData = np.loadtxt(nest_file, skiprows=1)

    # Validate nestData structure
    if not isinstance(nestData, np.ndarray):
        raise TypeError("nestData must be a NumPy array or a valid file path.")
    if nestData.shape[1] < 2:
        raise ValueError(f"Nesting data file must have at least 2 columns. Found: {nestData.shape[1]}")
    nest = nestData[:, 1] * 0.01
    
    sym_points = get_sym_points(prefix, out_file=sym_file)
    if len(sym_points) != len(xticks):
        raise ValueError("Number of symmetry points does not match number of xticks labels.")
    
    fig = plt.figure(figsize=(4.5, 3.0))
    ax1 = fig.add_subplot(111)

    ax1.plot(qPoints, nest, linestyle='-', marker='o', markersize = 2, c='k') # 0.001 is abribtrary

    # Set the axis limits
    windowFactor = 1.05
    ax1.set_xlim(0, qPoints[-1])
    ax1.set_ylim(0, np.max(nest) * windowFactor)
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.set_ylabel(r'$f_{nest} \,(\mathbf{q})$ (arb. units)')

    # Label high-symmetry points
    ax1.set_xticks(sym_points)
    ax1.set_xticklabels(xticks)
    ax1.grid(visible=True, axis='x')
    if ax1.get_ylim()[0] != 0 :
        ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)

    plot_file = f"./{prefix}_nesting.pdf"
    plt.savefig(plot_file)
    print(f"Plot saved as: {plot_file}")
    plt.show()


### plot lambda function ####

def lambdaq_plot(prefix, xticks, phononData=None, temps=None):
    
    ## get the x-coordinates from phonon freq data
    if phononData is None:
        phononData = np.loadtxt(f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp')
    
    qPoints = phononData[:, 0]
    if temps is None:
        temps = 1
    lamq = np.loadtxt(f'./{prefix.lower()}/phselfen/lambda.phself.{temps}.000K', skiprows=4)
    
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12, 4.0), sharey=True)
    fig.subplots_adjust(wspace=0.08)
    # Set the axis limits
    windowFactor = 1.05

    ax1.plot(qPoints, lamq[:, 1], linestyle='-', c='k') 
    ax1.set_xlim(0, qPoints[-1])
    #ax1.set_ylim(0, np.max(lamq[:, 1]) * windowFactor)
    ax1.set_ylim(0, 1.5)
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.set_ylabel(r'$\lambda_{\mathbf{q}\nu}$')
    ax1.set_title(r'$\nu = 1$')
    # Label high-symmetry points
    ax1.set_xticks(get_sym_points(prefix), xticks)
    ax1.grid(visible=True, axis='x')
    if ax1.get_ylim()[0] != 0 :
        ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        
    ax2.plot(qPoints, lamq[:, 2], linestyle='-', c='k') 
    ax2.set_xlim(0, qPoints[-1])
    ax2.set_title(r'$\nu = 2$')
    # Label high-symmetry points
    ax2.set_xticks(get_sym_points(prefix), xticks)
    ax2.grid(visible=True, axis='x')
    if ax2.get_ylim()[0] != 0 :
        ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        
    ax3.plot(qPoints, lamq[:, 3], linestyle='-', c='k') 
    ax3.set_xlim(0, qPoints[-1])
    ax3.set_title(r'$\nu = 3$')
    # Label high-symmetry points
    ax3.set_xticks(get_sym_points(prefix), xticks)
    ax3.grid(visible=True, axis='x')
    if ax3.get_ylim()[0] != 0 :
        ax3.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
     
    # Save figure to PDF
    plt.savefig(f"./{prefix}_lambdaq.pdf")

    # Show figure
    plt.show()
    plt.close()
    
 ##combined plot nesting and lamda_q
def combined_plot(prefix, xticks, phononData=None, nestData=None, temps=None):
    """
    Generates a combined plot with 2x2 subplots.
    First subplot: Nesting function
    Second, Third, and Fourth subplots: Lambda function for different modes
    """
    if phononData is None:
        phononData = np.loadtxt(f'./{prefix.lower()}/ph/{prefix.lower()}.freq.gp')
    
    qPoints = phononData[:, 0]
    
    if nestData is None:
        nestData = np.loadtxt(f'./{prefix.lower()}/nesting/{prefix.lower()}.nesting_fn', skiprows=1)
    nest = nestData[:, 1] * 0.01

    if temps is None:
        temps = 1
    lamq = np.loadtxt(f'./{prefix.lower()}/phselfen/lambda.phself.{temps}.000K', skiprows=4)
    
    # Create a 2x2 subplot layout
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))

    # Plot the nesting function
    ax1.plot(qPoints, nest, linestyle='-', marker='o', markersize=2, c='k')
    ax1.set_xlim(0, qPoints[-1])
    ax1.set_ylim(0, np.max(nest) * 1.05)
    ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax1.set_ylabel(r'$f_{nest} \,(\mathbf{q})$ (arb. units)')
    ax1.set_xticks(get_sym_points(prefix))
    ax1.set_xticklabels(xticks)
    ax1.grid(visible=True, axis='x')
    if ax1.get_ylim()[0] != 0:
        ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
    ax1.set_title('Nesting Function')

    # Plot the lambda function for mode 1
    ax2.plot(qPoints, lamq[:, 1], linestyle='-', marker='o', markersize=2, c='k')
    ax2.set_xlim(0, qPoints[-1])
    ax2.set_ylim(0, 1.5)
    ax2.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax2.set_ylabel(r'$\lambda_{\mathbf{q}\nu}$')
    ax2.set_xticks(get_sym_points(prefix))
    ax2.set_xticklabels(xticks)
    ax2.grid(visible=True, axis='x')
    if ax2.get_ylim()[0] != 0:
        ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
    ax2.set_title(r'$\nu = 1$')

    # Plot the lambda function for mode 2
    ax3.plot(qPoints, lamq[:, 2], linestyle='-', marker='o', markersize=2, c='k')
    ax3.set_xlim(0, qPoints[-1])
    ax3.set_ylim(0, 1.5)
    ax3.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax3.set_ylabel(r'$\lambda_{\mathbf{q}\nu}$')
    ax3.set_xticks(get_sym_points(prefix))
    ax3.set_xticklabels(xticks)
    ax3.grid(visible=True, axis='x')
    if ax3.get_ylim()[0] != 0:
        ax3.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
    ax3.set_title(r'$\nu = 2$')

    # Plot the lambda function for mode 3
    ax4.plot(qPoints, lamq[:, 3], linestyle='-', marker='o', markersize=2, c='k')
    ax4.set_xlim(0, qPoints[-1])
    ax4.set_ylim(0, 1.5)
    ax4.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax4.set_ylabel(r'$\lambda_{\mathbf{q}\nu}$')
    ax4.set_xticks(get_sym_points(prefix))
    ax4.set_xticklabels(xticks)
    ax4.grid(visible=True, axis='x')
    if ax4.get_ylim()[0] != 0:
        ax4.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
    ax4.set_title(r'$\nu = 3$')

    # Set the title for the entire figure
    #fig.suptitle('Nesting Function and Lambda Function Subplots', fontsize=16)
    
    # Adjust layout to prevent overlap
    plt.tight_layout()
    plt.subplots_adjust(top=0.9)
    
    # Save figure to PDF
    plt.savefig(f"./{prefix}_combined_plot.pdf")

    # Show figure
    plt.show()
    plt.close()
    
    
##anisotropic plots #####

def plot_lambda(prefix, lambda_pairs_file=None, lambda_k_pairs_file=None, font=8):
    """
    Plot lambda pairs and lambda k-pairs data.

    Parameters:
    - prefix (str): Directory prefix for project files.
    - lambda_pairs_file (str): Path to the lambda pairs data file.
    - lambda_k_pairs_file (str): Path to the lambda k-pairs data file.
    - font (int): Font size for plot labels. Default is 10.
    """
    try:
        # Default file paths
        if lambda_pairs_file is None:
            lambda_pairs_file = f"./{prefix}/epw/{prefix}.lambda_pairs"
        if lambda_k_pairs_file is None:
            lambda_k_pairs_file = f"./{prefix}/epw/{prefix}.lambda_k_pairs"

        # Load data from files
        lam, rho, rho_not = np.loadtxt(lambda_pairs_file, unpack=True, skiprows=2)
        lam_pair = np.column_stack((lam, rho))

        lam, rho, rho_not = np.loadtxt(lambda_k_pairs_file, unpack=True, skiprows=2)
        lam_k_pair = np.column_stack((lam, rho))

        # Plotting
        fig = plt.figure(figsize=(7.5, 3.2))
        ax1 = fig.add_subplot(1, 2, 1)
        ax2 = fig.add_subplot(1, 2, 2)

        # Plot lambda pairs
        ax1.plot(lam_pair[:, 0], lam_pair[:, 1], c='k', lw=0.8, alpha=0.8, label=r'$\rho(\lambda_{nk, mk+q})$')
        ax1.fill_between(lam_pair[:, 0], lam_pair[:, 1], color='gray', alpha=0.5)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.set_xlim(0, 6)
        ax1.set_ylim(0, max(lam_pair[:, 1]))
        ax1.set_yticks(())
        ax1.set_xlabel(r'$\lambda_{nk, mk+q}$', fontsize=font)

        # Plot lambda k-pairs
        ax2.plot(lam_k_pair[:, 0], lam_k_pair[:, 1], c='k', lw=0.8, alpha=0.8, label=r'$\rho(\lambda_{nk})$')
        ax2.fill_between(lam_k_pair[:, 0], lam_k_pair[:, 1], color='gray', alpha=0.5)
        ax2.set_xlim(0, max(lam_k_pair[:, 0]))
        ax2.set_ylim(0, max(lam_k_pair[:, 1]))
        ax2.tick_params(axis="x", labelsize=font)
        ax2.tick_params(axis="y", labelsize=font)
        ax2.set_xlabel(r'$\lambda_{nk}$', fontsize=font)
        ax2.set_yticks(())

        plt.tight_layout()
        plot_file = f"./{prefix}_lambda_pairs.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"Error: {e}")


## Combined lambda aniso and isotropic plots

def plot_lambda_aniso_iso(prefix, 
                          lambda_pairs_file=None, 
                          lambda_k_pairs_file=None, 
                          a2f_file=None, 
                          nqsmear=10, 
                          font=8):
    """
    Plot anisotropic and isotropic lambda data.

    Parameters:
    - prefix (str): Prefix for the project directory.
    - lambda_pairs_file (str): File path for lambda pairs data.
    - lambda_k_pairs_file (str): File path for lambda_k pairs data.
    - a2f_file (str): File path for a2F data.
    - nqsmear (int): Smearing parameter index for lambda in a2F. Default is 10.
    - font (int): Font size for plot labels. Default is 10.
    """
    try:
        # Default file paths if none are provided
        if lambda_pairs_file is None:
            lambda_pairs_file = f"./{prefix}/epw/{prefix}.lambda_pairs"
        if lambda_k_pairs_file is None:
            lambda_k_pairs_file = f"./{prefix}/epw/{prefix}.lambda_k_pairs"
        if a2f_file is None:
            a2f_file = f"./{prefix}/epw/{prefix}.a2f"

        # Load data
        lam, rho, _ = np.loadtxt(lambda_pairs_file, unpack=True, skiprows=2)
        lam_pair = np.column_stack((lam, rho))

        lam, rho, _ = np.loadtxt(lambda_k_pairs_file, unpack=True, skiprows=2)
        lam_k_pair = np.column_stack((lam, rho))

        a2f = np.loadtxt(a2f_file, skiprows=1, max_rows=500)

        # Create a 1x3 subplot layout
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.5, 3.0))

        # Plot lambda pairs
        ax1.plot(lam_pair[:, 0], lam_pair[:, 1], c='k', label=r'$\rho(\lambda_{nk, mk+q})$')
        ax1.fill_between(lam_pair[:, 0], lam_pair[:, 1], color='gray', alpha=0.5)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.set_xlim(0, 6)
        ax1.set_ylim(0, max(lam_pair[:, 1]))
        ax1.set_yticks(())
        ax1.set_xlabel(r'$\lambda_{nk, mk+q}$', fontsize=font)
        ax1.set_title(r'$\rho(\lambda_{nk, mk+q})$', fontsize=font)

        # Plot lambda_k pairs
        ax2.plot(lam_k_pair[:, 0], lam_k_pair[:, 1], c='k', label=r'$\rho(\lambda_{nk})$')
        ax2.fill_between(lam_k_pair[:, 0], lam_k_pair[:, 1], color='gray', alpha=0.5)
        ax2.set_xlim(0, max(lam_k_pair[:, 0]))
        ax2.set_ylim(0, max(lam_k_pair[:, 1]))
        ax2.tick_params(axis="y", labelsize=font)
        ax2.tick_params(axis="x", labelsize=font)
        ax2.set_xlabel(r'$\lambda_{nk}$', fontsize=font)
        ax2.set_yticks(())
        ax2.set_title(r'$\rho(\lambda_{nk})$', fontsize=font)

        # Plot alpha2F
        ax3.plot(a2f[:, 0], a2f[:, 1], color='k', label=r'$\alpha^2F(\omega)$')
        ax3.plot(a2f[:, 0], a2f[:, nqsmear + 1], color='k', linestyle='--', label=r'$\lambda$')
        ax3.set_xlabel(r'$\omega$ (meV)', fontsize=font)
        ax3.set_xlim(0, max(a2f[:, 0]))
        ax3.set_ylim(0, max(a2f[:, nqsmear + 1]) + 0.25)
        ax3.legend(fontsize=font - 2)
        ax3.tick_params(axis="y", labelsize=font)
        ax3.tick_params(axis="x", labelsize=font)
        ax3.set_title(r'isotropic $\alpha^2F(\omega)$ and $\lambda$', fontsize=font)

        plt.tight_layout()
        plot_file = f"./{prefix}_aniso_iso_e-ph_coupling.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"Error: {e}")
    
##anisotropic gap
def gap_conv_aniso_imag(prefix, imag_gap_files=None, temp=10, font=8):
    """
    Plot anisotropic gap convergence along the imaginary axis.

    Parameters:
    - prefix (str): Prefix for the project directory.
    - imag_gap_files (str): Optional file path for gap functions data.
    - temp (int): Temperature value. Default is 10.
    - font (int): Font size for plot labels. Default is 8.
    """
    try:
        # Determine the file path for imag_gap_aniso
        if imag_gap_files is None:
            imag_gap_files = f"./{prefix}/epw/{prefix}.imag_aniso_0{temp}.00"
        
        # Load the data
        try:
            imag_gap_aniso = np.loadtxt(imag_gap_files, skiprows=1, usecols=(0, 3)) * 1000  # Convert to meV
        except FileNotFoundError:
            print(f"Error: File not found at {imag_gap_files}")
            return
        except ValueError as e:
            print(f"Error reading the data file: {e}")
            return

        # Plot the data
        fig = plt.figure(figsize=(3.5, 2.5))
        ax1 = fig.add_subplot(1, 1, 1)

        ax1.plot(imag_gap_aniso[:, 0], imag_gap_aniso[:, 1], ',', c='k')
        ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
        ax1.set_xlabel(r'i$\omega$ [meV]', fontsize=font)
        ax1.set_xlim(0, max(imag_gap_aniso[:, 0]))
        ax1.set_ylim(-2, max(imag_gap_aniso[:, 1]) + 3)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax1.set_title(f"Gap convergence at T = {temp} K", fontsize=font)

        # Save the plot
        plt.tight_layout()
        plot_file = f"./{prefix}_aniso_Im_gap_conv.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


def gap_conv_aniso_real_imag(prefix, imag_gap_files=None, real_gap_files=None, temp=10, font=8):
    """
    Plot anisotropic gap convergence along the imaginary and real axis.

    Parameters:
    - prefix (str): Prefix for the project directory.
    - imag_gap_files (str): Optional file path for gap functions data along the imaginary axis.
    - real_gap_files (str): Optional file path for gap functions data along the real axis.
    - temp (int): Temperature value. Default is 10.
    - font (int): Font size for plot labels and ticks. Default is 8.
    """
    try:
        # Set default file paths if not provided
        if imag_gap_files is None:
            imag_gap_files = f"./{prefix}/epw/{prefix}.imag_aniso_0{temp}.00"
        if real_gap_files is None:
            real_gap_files = f"./{prefix}/epw/{prefix}.pade_aniso_0{temp}.00"

        # Load data from files
        try:
            imag_gap_aniso = np.loadtxt(imag_gap_files, skiprows=1, usecols=(0, 3)) * 1000  # Convert to meV
        except FileNotFoundError:
            print(f"Error: Imaginary gap file not found at {imag_gap_files}")
            return
        except ValueError as e:
            print(f"Error reading the imaginary gap file: {e}")
            return

        try:
            real_gap_pade_aniso = np.loadtxt(real_gap_files, skiprows=1, usecols=(0, 4)) * 1000  # Convert to meV
        except FileNotFoundError:
            print(f"Error: Real gap file not found at {real_gap_files}")
            return
        except ValueError as e:
            print(f"Error reading the real gap file: {e}")
            return

        # Create figure and subplots
        fig = plt.figure(figsize=(8.5, 3.0))
        ax1 = fig.add_subplot(1, 2, 1)
        ax2 = fig.add_subplot(1, 2, 2)

        # Plot imaginary axis data
        ax1.plot(imag_gap_aniso[:, 0], imag_gap_aniso[:, 1], ',', c='k')
        ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
        ax1.set_xlabel(r'i$\omega$ [meV]', fontsize=font)
        ax1.set_xlim(0, max(imag_gap_aniso[:, 0]))
        ax1.set_ylim(-2, max(imag_gap_aniso[:, 1]) + 3)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax1.set_title(f"Imaginary Axis: Gap Convergence at T = {temp} K", fontsize=font)

        # Plot real axis data
        ax2.plot(real_gap_pade_aniso[:, 0], real_gap_pade_aniso[:, 1], ',', c='k')
        ax2.tick_params(axis="y", labelsize=font)
        ax2.tick_params(axis="x", labelsize=font)
        ax2.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
        ax2.set_xlabel(r'$\omega$ [meV]', fontsize=font)
        ax2.set_xlim(0, max(real_gap_pade_aniso[:, 0]))
        ax2.set_ylim(-100, 100)
        ax2.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax2.set_title(f"Real Axis: Gap Convergence at T = {temp} K", fontsize=font)

        # Finalize and save the plot
        plt.tight_layout()
        plot_file = f"./{prefix}_gap_conv_Re_Im_axes.pdf"
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

        
#### Gap vs. Temperature #####
def gap_aniso_temp(prefix, directory=None, tempmax=30, font=8):
    """
    Plots the superconducting imaginary gap vs. temperature.

    Parameters:
    - prefix (str): Prefix for the directory containing data files.
    - directory (str): Optional directory path. Defaults to './{prefix}/epw'.
    - tempmax (int): Maximum temperature for the x-axis. Default is 30.
    - font (int): Font size for plot labels and ticks. Default is 12.
    """
    # Save the current directory
    original_dir = os.getcwd()

    try:
        # Use the provided directory or construct the default directory path
        if directory is None:
            directory = f'./{prefix}/epw'
        
        # Change to the specified directory
        os.chdir(directory)

        # List all relevant files in the directory
        dir_list = os.listdir('.')
        gap0_aniso_files = sorted([
            filename for filename in dir_list
            if fnmatch.fnmatch(filename, "*.imag_aniso_gap0*") 
            and not filename.endswith('.frmsf') 
            and not filename.endswith('.cube')
        ])

        if not gap0_aniso_files:
            print("No matching files found in the specified directory.")
            return

        # Load data and prepare for plotting
        dict_files = {}
        for filename in gap0_aniso_files:
            dict_files[filename] = np.loadtxt(filename, skiprows=1)

        # Determine the maximum y-limit value from the first file's data
        max_y_value = max(dict_files[gap0_aniso_files[0]][:, 1]) if gap0_aniso_files else 1

        # Plot the data
        fig = plt.figure(figsize=(4.5, 2.8))
        ax1 = fig.add_subplot(111)

        for filename in gap0_aniso_files:
            ax1.plot(dict_files[filename][:, 0], dict_files[filename][:, 1], color='k')

        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_xlim(0, tempmax)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
        ax1.set_ylim(0, max_y_value * 1.05)
        ax1.yaxis.set_minor_locator(AutoMinorLocator(2))
        ax1.set_title(f'Imag Supercond. Gap vs Temperature', fontsize=font)

        # Save the plot
        plot_file = f"{original_dir}/{prefix}_gap_aniso_vs_temp.pdf"
        plt.tight_layout()
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Return to the original directory
        os.chdir(original_dir)


## Quasiparticle DOS
def plot_qpdos(prefix, qdos_file=None, dos_file=None, temp=10, font=8):
    """
    Plots the QPDOS (quasiparticle density of states).

    Parameters:
    - prefix (str): Prefix for the directory containing data files.
    - qdos_file (str): Optional path to the QDOS file. Defaults to './{prefix}/epw/{prefix}.qdos_0{temp}.00'.
    - dos_file (str): Optional path to the DOS file. Defaults to './{prefix}/epw/epw1.out'.
    - temp (int): Temperature in Kelvin. Default is 10.
    - font (int): Font size for plot labels and ticks. Default is 12.
    """
    try:
        # Set default paths for QDOS and DOS files if not provided
        if qdos_file is None:
            qdos_file = f"./{prefix}/epw/{prefix}.qdos_0{temp}.00"
        if dos_file is None:
            dos_file = f"./{prefix}/epw/epw2.out"

        # Load QDOS data
        try:
            qdos = np.loadtxt(qdos_file, skiprows=1)
        except FileNotFoundError:
            print(f"Error: QDOS file not found at {qdos_file}")
            return
        except ValueError as e:
            print(f"Error reading QDOS file: {e}")
            return

        # Extract DOS value from the DOS file
        DOS_value = None
        try:
            with open(dos_file, 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if "DOS" in line:
                        # Replace 'D' with 'E' in scientific notation
                        dos_value_str = line.strip().split()[-1].replace('D', 'E')
                        DOS_value = float(dos_value_str)
                        break
        except FileNotFoundError:
            print(f"Error: DOS file not found at {dos_file}")
            return
        except ValueError as e:
            print(f"Error parsing DOS value: {e}")
            return

        if DOS_value is None:
            print("Error: DOS value could not be extracted from the DOS file.")
            return

        # Plot QPDOS
        fig = plt.figure(figsize=(4.0, 3.0))
        ax1 = fig.add_subplot(111)

        ax1.set_xlabel(r'$\omega$ (meV)', fontsize=font)
        ax1.set_xlim(0, 15)
        ax1.tick_params(axis="y", labelsize=font)
        ax1.tick_params(axis="x", labelsize=font)
        ax1.set_ylabel(r'$N_s(\omega)/N_F$', fontsize=font)
        ax1.plot(qdos[:, 0] * 1000, qdos[:, 1] / DOS_value, color='k')

        # Save and show the plot
        plot_file = f"./{prefix}_Qpdos_T{temp}K.pdf"
        plt.tight_layout()
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except Exception as e:
        print(f"An unexpected error occurred: {e}")



def gap_aniso_fsr_fbw(prefix, tempmax=30, font=8):
    fig = plt.figure(figsize=(4.5, 2.8))
    ax1 = fig.add_subplot(111)

    types = ['fsr', 'fbw']
    colors = ['k', 'green']
    
    for i, calc_type in enumerate(types):
        os.chdir(home)
        if calc_type == 'fbw':
            os.chdir(f'./{prefix}/fbw')
        else:
            os.chdir(f'./{prefix}/epw')
            
        dir_list = os.listdir(os.getcwd())
        
        gap0_aniso_files = [file for file in dir_list if fnmatch.fnmatch(file, "*.imag_aniso_gap0*") and len(file) == 27]
        gap0_aniso_files = sorted(gap0_aniso_files)
        
        dict_files = {}
        for file in gap0_aniso_files:
            dict_files[file] = np.loadtxt(file, skiprows=1)
        
        for file in gap0_aniso_files:
            ax1.plot(dict_files[file][:, 0], dict_files[file][:, 1], color=colors[i])

    ax1.set_xlabel('Temperature (K)', fontsize=font)
    ax1.set_xlim(0, tempmax)
    ax1.tick_params(axis="both", labelsize=font)
    ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
    ax1.set_ylim(0, 15)
    ax1.legend(['FSR', 'FBW'])
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_gap_aniso_fsr_fbw_vs_temp.pdf")
    plt.show()


import os
import fnmatch
import numpy as np
import matplotlib.pyplot as plt

def gap_aniso_outerwin(prefix, input_dir=None, ylim=(0, 5), tempmax=30, mu=0.429, font=8):
    """
    Plots the anisotropic gap vs. temperature for calculations with and without Coulomb corrections.

    Parameters:
    - prefix (str): Prefix for output files and directory structure.
    - input_dir (str): Optional input directory path. Defaults to './{prefix}/epw'.
    - ylim (tuple): y-axis limits for the plot. Default is (0, 5).
    - tempmax (int): Maximum temperature for the x-axis. Default is 30.
    - muc (float): Coulomb pseudopotential. Default is 0.25.
    - mu (float): Electron-phonon coupling strength. Default is 0.429.
    - font (int): Font size for plot labels and ticks. Default is 8.
    """
    # Save the original directory
    original_dir = os.getcwd()

    try:
        # Define the input directory
        if input_dir is None:
            input_dir = os.path.join(prefix, "epw")
        
        # Change to the input directory
        os.chdir(input_dir)
        
        # List all relevant files
        dir_list = os.listdir(os.getcwd())
        gap0_aniso_files = [file for file in dir_list if fnmatch.fnmatch(file, "*.imag_aniso_gap0*")]
        if not gap0_aniso_files:
            print(f"No matching files found in directory: {input_dir}")
            return

        # Sort the files for consistency
        gap0_aniso_files = sorted(gap0_aniso_files)

        # Load data from files
        dict_files = {}
        for file in gap0_aniso_files:
            try:
                dict_files[file] = np.loadtxt(file, skiprows=1)
            except Exception as e:
                print(f"Error reading file {file}: {e}")
                continue

        # Create the plot
        fig = plt.figure(figsize=(5.0, 4.0))
        ax1 = fig.add_subplot(111)

        for file in gap0_aniso_files:
            data = dict_files[file]
            ax1.plot(data[:, 0], data[:, 1], label=file)  # Default colors used

        # Customize the plot
        ax1.set_xlabel('Temperature (K)', fontsize=font)
        ax1.set_xlim(0, tempmax)
        ax1.tick_params(axis="both", labelsize=font)
        ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
        ax1.set_ylim(ylim)
        ax1.legend([f'With outer bands ($\mu$ = {mu})'], fontsize=font)

        # Save and show the plot
        plt.tight_layout()
        plot_file = os.path.join(original_dir, f"{prefix}_gap_aniso_wo_vs_with_coul.pdf")
        plt.savefig(plot_file)
        print(f"Plot saved as: {plot_file}")
        plt.show()

    except FileNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        # Return to the original directory
        os.chdir(original_dir)


def gap_aniso_fsr_fbw_mu_temp(prefix, tempmax=30, font=8):
    fig = plt.figure(figsize=(4.5, 3.0))
    ax1 = fig.add_subplot(111)

    types = ['fsr', 'fbw', 'fbw_mu']
    colors = ['k', 'green', 'red']
    
    for i, calc_type in enumerate(types):
        if calc_type == 'fbw':
            os.chdir(f'./{prefix}/fbw')
        elif calc_type == 'fbw_mu':
            os.chdir(f'./{prefix}/fbw_mu')
        else:
            os.chdir(f'./{prefix}/epw')
            
        dir_list = os.listdir(os.getcwd())
        
        gap0_aniso_files = [file for file in dir_list if fnmatch.fnmatch(file, "*.imag_aniso_gap0*") and len(file) == 27]
        gap0_aniso_files = sorted(gap0_aniso_files)
        
        dict_files = {}
        for file in gap0_aniso_files:
            dict_files[file] = np.loadtxt(file, skiprows=1)
        
        for file in gap0_aniso_files:
            ax1.plot(dict_files[file][:, 0], dict_files[file][:, 1], color=colors[i])

    ax1.set_xlabel('Temperature (K)', fontsize=font)
    ax1.set_xlim(0, tempmax)
    ax1.tick_params(axis="both", labelsize=font)
    ax1.set_ylabel(r'$\Delta_{nk}$ (meV)', fontsize=font)
    ax1.set_ylim(0, 15)

    ax1.legend(['FSR', 'FBW', r'FBW+$\mu$'])
    
    plt.tight_layout()
    plt.savefig(f"./{prefix}_gap_aniso_fsr_fbw_mu_vs_temp.pdf")
    plt.show()
    

