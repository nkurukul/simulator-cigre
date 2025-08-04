"""
Module for creating and managing controllers for time-series simulations.
"""
from pandapower.control import ConstControl

def create_load_controllers(net, data_source):
    """
    Create controllers for active and reactive power loads.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    data_source : pandapower.timeseries.DFData
        Data source containing load input.
        
    Returns:
    --------
    net : pandapower.pandapowerNet
        The network object with added controllers.
    """
    # Indices of the loads to control
    load_indices = [8, 2]  # Load 9 and Load 3
    
    # Column names from the DataFrame for active and reactive power
    p_profile_names = ['load9_p_mw', 'load3_p_mw']
    q_profile_names = ['load9_q_mvar', 'load3_q_mvar']
    
    # Create one controller for all active power loads
    ConstControl(net, element='load', variable='p_mw', element_index=load_indices,
                 data_source=data_source, profile_name=p_profile_names)
    
    # Create one controller for all reactive power loads
    ConstControl(net, element='load', variable='q_mvar', element_index=load_indices,
                 data_source=data_source, profile_name=q_profile_names)
    
    return net
