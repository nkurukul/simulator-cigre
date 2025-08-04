"""
Network module for CIGRE network creation and management.
"""
import pandapower as pp
import pandapower.networks as nw

def create_cigre_mv_network(with_der="pv_wind"):
    """
    Creates the CIGRE MV benchmark network.
    
    Parameters:
    -----------
    with_der : str, optional
        Type of distributed energy resources to include. Default is "pv_wind".
        
    Returns:
    --------
    net : pandapower.pandapowerNet
        The created network.
    """
    print("--- Loading CIGRE Medium Voltage Benchmark Network (with Distributed Generation) ---")
    return nw.create_cigre_network_mv(with_der=with_der)
