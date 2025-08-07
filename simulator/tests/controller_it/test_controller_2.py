"""
Example file demonstrating the use of the modular CIGRE network simulator.
This is a modular implementation equivalent to test_controller.py.
"""
import os

# Import utility for setting up pandas display options
from simulator.utils.display import setup_pandas_display

# Import network creation function
from simulator.network.cigre_network import create_cigre_mv_network

# Import input creation function
from simulator.input.load_profiles import create_load_profiles_dataframe

# Import controller creation function
from simulator.controllers.load_controllers import create_load_controllers

# Import output functions
from simulator.output.writer import create_output_writer, display_results

# Import simulation functions
from simulator.simulation.timeseries import run_timeseries_simulation

def run_cigre_mv_timeseries_example():
    """
    Loads the CIGRE MV benchmark network, defines time-varying load input
    with constant power factor, runs a 24-hour time-series analysis,
    and prints the results.
    
    This function uses the modular implementation of the simulator.
    """
    # Configure pandas for better display
    setup_pandas_display()
    
    # Create the CIGRE MV network
    net = create_cigre_mv_network(with_der="pv_wind")
    
    # Create load input and let the input module determine the number of timesteps
    profiles, data_source, n_timesteps = create_load_profiles_dataframe(net)
    
    # Add controllers to the network
    net = create_load_controllers(net, data_source)
    
    # Set up the output writer
    output_writer, output_dir = create_output_writer(net, n_timesteps)
    
    # Run the time-series simulation
    net = run_timeseries_simulation(net, n_timesteps, output_writer)
    
    # Display the results
    print(f"Results have been saved to: {output_dir}")
    display_results(output_dir)


if __name__ == "__main__":
    run_cigre_mv_timeseries_example()
