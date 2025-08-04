import pandapower as pp
import pandapower.networks as nw
from pandapower.control import ConstControl
from pandapower.timeseries import DFData
from pandapower.timeseries import run_timeseries
from pandapower.plotting import simple_plot
from pandapower.timeseries.output_writer import OutputWriter
import pandas as pd
import numpy as np
import os

# Set pandas to display all columns for better result visualization
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

def run_cigre_mv_timeseries_example():
    """
    Loads the CIGRE MV benchmark network, defines time-varying load input
    with constant power factor, runs a 24-hour time-series analysis,
    and prints the results.
    """
    print("--- Loading CIGRE Medium Voltage Benchmark Network (with Distributed Generation) ---")
    net = nw.create_cigre_network_mv(with_der="pv_wind")

    # --- 1. Define Time-Series Load Profiles ---
    n_timesteps = 24  # Simulate 24 hours

    # Create a sinusoidal profile to simulate daily load variation for two loads
    # This is a simple example; in research, you would use real measurement data.

    # Profile for Load 9 (Residential) - higher in the evening
    p_profile_load9 = np.sin(np.linspace(np.pi, 3 * np.pi, n_timesteps)) * 0.5 + 1
    load9_p_mw_profile = p_profile_load9 * net.load.at[8, "p_mw"] # Load 9 is at index 8

    # Profile for Load 3 (Industrial) - higher during the day
    p_profile_load3 = np.sin(np.linspace(0, 2 * np.pi, n_timesteps)) * 0.4 + 1
    load3_p_mw_profile = p_profile_load3 * net.load.at[2, "p_mw"] # Load 3 is at index 2

    # --- 2. Create Corresponding Reactive Power Profiles (Constant Power Factor) ---
    profiles = pd.DataFrame()
    profiles['load9_p_mw'] = load9_p_mw_profile
    profiles['load3_p_mw'] = load3_p_mw_profile

    q_profiles = pd.DataFrame()
    # Calculate tan(phi) to maintain constant power factor
    for i, p_profile_col in zip([8, 2], ['load9_p_mw', 'load3_p_mw']):
        p_initial = net.load.at[i, "p_mw"]
        q_initial = net.load.at[i, "q_mvar"]

        tan_phi = q_initial / p_initial if p_initial > 0 else 0

        # Create the q_mvar profile and add to the main input DataFrame
        q_profile_col = p_profile_col.replace('_p_mw', '_q_mvar')
        profiles[q_profile_col] = profiles[p_profile_col] * tan_phi

    # Create a DFData source from the DataFrame
    ds = DFData(profiles)

    # --- 3. Create Controllers (Efficient Method) ---
    # A single controller can manage multiple elements of the same type.

    # Indices of the loads we want to control
    load_indices = [8, 2]

    # Column names from the DataFrame for active power
    p_profile_names = ['load9_p_mw', 'load3_p_mw']
    # Column names from the DataFrame for reactive power
    q_profile_names = ['load9_q_mvar', 'load3_q_mvar']

    # Create ONE controller for all active power loads
    ConstControl(net, element='load', variable='p_mw', element_index=load_indices,
                 data_source=ds, profile_name=p_profile_names)

    # Create ONE controller for all reactive power loads
    ConstControl(net, element='load', variable='q_mvar', element_index=load_indices,
                 data_source=ds, profile_name=q_profile_names)

    # --- 4. Set up Output and Run Simulation ---
    output_dir = os.path.join(os.getcwd(), "timeseries_results")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    ow = OutputWriter(net, time_steps=range(n_timesteps), output_path=output_dir, output_file_type=".csv")

    ow.log_variable('res_bus', 'vm_pu')
    ow.log_variable('res_line', 'loading_percent')

    print(f"\n--- Running Time-Series Analysis for {n_timesteps} hours ---")
    run_timeseries(net, time_steps=range(n_timesteps), output_writer=ow)
    print("Time-series simulation successful.")
    print(f"Results have been saved to: {output_dir}")

    # --- 5. Display Results ---
    print("\n--- Time-Series Results ---")

    results_bus_vm_pu = pd.read_csv(os.path.join(output_dir, "res_bus", "vm_pu.csv"), index_col=0)
    results_line_loading = pd.read_csv(os.path.join(output_dir, "res_line", "loading_percent.csv"), index_col=0)

    print("\nBus Voltage Magnitudes (p.u.) over 24 hours:")
    print("Columns are Bus indices, Rows are Timesteps (hours)")
    print(results_bus_vm_pu)

    print("\nLine Loading (%) over 24 hours:")
    print("Columns are Line indices, Rows are Timesteps (hours)")
    print(results_line_loading)


if __name__ == "__main__":
    run_cigre_mv_timeseries_example()
