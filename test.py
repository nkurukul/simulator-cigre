import pandapower as pp
import pandapower.networks as nw
import pandas as pd

# Set pandas to display all columns for better result visualization
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

def run_cigre_mv_example():
    """
    Loads the CIGRE MV benchmark network, runs a power flow,
    and prints key results.
    """
    print("--- Loading CIGRE Medium Voltage Benchmark Network (with Distributed Generation) ---")

    # 1. Load the CIGRE MV benchmark network.
    # The `nw` module in pandapower contains several standard test networks.
    # We load the version with predefined distributed generation (dg).
    net = nw.create_cigre_network_mv(with_der="pv_wind")

    print("\nNetwork Summary:")
    print(f" - Buses: {len(net.bus)}")
    print(f" - Lines: {len(net.line)}")
    print(f" - Transformers: {len(net.trafo)}")
    print(f" - Loads: {len(net.load)}")
    print(f" - Static Generators (DER): {len(net.sgen)}")


    # 2. Run the power flow calculation.
    # The `runpp` function executes the Newton-Raphson power flow algorithm.
    # It calculates voltages, angles, flows, and loadings for all elements.
    print("\n--- Running Power Flow Analysis ---")
    pp.runpp(net)
    print("Power flow calculation successful.")


    # 3. Display the results.
    # The results are stored back into the 'net' object in result tables
    # (e.g., net.res_bus, net.res_line, etc.).

    print("\n--- Power Flow Results ---")

    # Display bus voltage results
    # We are interested in the voltage magnitude in per-unit (p.u.).
    # A value close to 1.0 p.u. is ideal.
    print("\nBus Voltage Magnitudes (p.u.):")
    print(net.res_bus[['vm_pu']])

    # Display line loading percentages
    # This shows how much of each line's thermal capacity is being used.
    print("\nLine Loading (%):")
    print(net.res_line[['loading_percent']])

    # Display transformer loading percentages
    # This shows how much of the transformer's capacity is being used.
    print("\nTransformer Loading (%):")
    print(net.res_trafo[['loading_percent']])

if __name__ == "__main__":
    run_cigre_mv_example()