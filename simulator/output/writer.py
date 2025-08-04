"""
Module for creating and managing output writers for time-series simulations.
"""
import os
import pandas as pd
from pandapower.timeseries.output_writer import OutputWriter

def create_output_writer(net, n_timesteps, output_dir=None):
    """
    Create an OutputWriter object for storing simulation results.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    n_timesteps : int
        Number of timesteps for the simulation.
    output_dir : str, optional
        Directory for storing output files. If None, a default directory is used.
        
    Returns:
    --------
    ow : pandapower.timeseries.output_writer.OutputWriter
        The created OutputWriter.
    output_dir : str
        The path to the output directory.
    """
    if output_dir is None:
        output_dir = os.path.join(os.getcwd(), "timeseries_results")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    ow = OutputWriter(net, time_steps=range(n_timesteps), output_path=output_dir, output_file_type=".csv")
    
    # Log bus voltage magnitudes and line loading percentages
    ow.log_variable('res_bus', 'vm_pu')
    ow.log_variable('res_line', 'loading_percent')
    
    return ow, output_dir

def read_results(output_dir):
    """
    Read and return the results of a time-series simulation.
    
    Parameters:
    -----------
    output_dir : str
        Directory containing output files.
        
    Returns:
    --------
    results_bus_vm_pu : pandas.DataFrame
        Bus voltage magnitudes.
    results_line_loading : pandas.DataFrame
        Line loading percentages.
    """
    results_bus_vm_pu = pd.read_csv(os.path.join(output_dir, "res_bus", "vm_pu.csv"), index_col=0)
    results_line_loading = pd.read_csv(os.path.join(output_dir, "res_line", "loading_percent.csv"), index_col=0)
    
    return results_bus_vm_pu, results_line_loading

def display_results(output_dir):
    """
    Read and display the results of a time-series simulation.
    
    Parameters:
    -----------
    output_dir : str
        Directory containing output files.
    """
    results_bus_vm_pu, results_line_loading = read_results(output_dir)
    
    print("\n--- Time-Series Results ---")
    
    print("\nBus Voltage Magnitudes (p.u.) over 24 hours:")
    print("Columns are Bus indices, Rows are Timesteps (hours)")
    print(results_bus_vm_pu)
    
    print("\nLine Loading (%) over 24 hours:")
    print("Columns are Line indices, Rows are Timesteps (hours)")
    print(results_line_loading)
