"""
Module for running time-series simulations.
"""
from pandapower.timeseries import run_timeseries

def run_timeseries_simulation(net, n_timesteps, output_writer):
    """
    Run a time-series simulation with the specified network and settings.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object with controllers already added.
    n_timesteps : int
        Number of timesteps for the simulation.
    output_writer : pandapower.timeseries.output_writer.OutputWriter
        OutputWriter object for storing results.
    
    Returns:
    --------
    net : pandapower.pandapowerNet
        The network object after simulation.
    """
    print(f"\n--- Running Time-Series Analysis for {n_timesteps} hours ---")
    run_timeseries(net, time_steps=range(n_timesteps), output_writer=output_writer)
    print("Time-series simulation successful.")
    
    return net
