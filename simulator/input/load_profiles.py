"""
Module for creating and managing load input for time-series simulations.
"""
import numpy as np
import pandas as pd
from pandapower.timeseries import DFData

# Default number of timesteps for simulations (24 hours)
DEFAULT_TIMESTEPS = 24

def get_default_timesteps():
    """
    Returns the default number of timesteps for time-series simulations.
    
    Returns:
    --------
    int
        Default number of timesteps (24 for hourly simulation over one day).
    """
    return DEFAULT_TIMESTEPS

def create_residential_load_profile(net, load_index, n_timesteps):
    """
    Create a sinusoidal residential load profile with higher values in the evening.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    load_index : int
        Index of the load in the network's load dataframe.
    n_timesteps : int
        Number of timesteps for the profile.
        
    Returns:
    --------
    profile : numpy.ndarray
        The created profile.
    """
    p_profile = np.sin(np.linspace(np.pi, 3 * np.pi, n_timesteps)) * 0.5 + 1
    return p_profile * net.load.at[load_index, "p_mw"]

def create_industrial_load_profile(net, load_index, n_timesteps):
    """
    Create a sinusoidal industrial load profile with higher values during the day.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    load_index : int
        Index of the load in the network's load dataframe.
    n_timesteps : int
        Number of timesteps for the profile.
        
    Returns:
    --------
    profile : numpy.ndarray
        The created profile.
    """
    p_profile = np.sin(np.linspace(0, 2 * np.pi, n_timesteps)) * 0.4 + 1
    return p_profile * net.load.at[load_index, "p_mw"]

def create_reactive_power_profile(net, load_index, p_profile):
    """
    Calculate a reactive power profile based on a constant power factor.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    load_index : int
        Index of the load in the network's load dataframe.
    p_profile : numpy.ndarray
        Active power profile.
        
    Returns:
    --------
    q_profile : numpy.ndarray
        Reactive power profile.
    """
    p_initial = net.load.at[load_index, "p_mw"]
    q_initial = net.load.at[load_index, "q_mvar"]
    
    tan_phi = q_initial / p_initial if p_initial > 0 else 0
    
    return p_profile * tan_phi

def create_load_profiles_dataframe(net, n_timesteps=None):
    """
    Create a DataFrame containing both active and reactive power input for loads.
    
    Parameters:
    -----------
    net : pandapower.pandapowerNet
        The network object.
    n_timesteps : int, optional
        Number of timesteps for the input. If None, uses default value (24 hours).
        
    Returns:
    --------
    input : pandas.DataFrame
        DataFrame containing all input.
    ds : pandapower.timeseries.DFData
        Data source for pandapower controllers.
    n_timesteps : int
        Number of timesteps used for profile creation.
    """
    # Use default timesteps if not provided
    if n_timesteps is None:
        n_timesteps = get_default_timesteps()
    
    # Create active power input
    load9_p_mw_profile = create_residential_load_profile(net, 8, n_timesteps)
    load3_p_mw_profile = create_industrial_load_profile(net, 2, n_timesteps)
    
    # Create a DataFrame for all input
    profiles = pd.DataFrame()
    profiles['load9_p_mw'] = load9_p_mw_profile
    profiles['load3_p_mw'] = load3_p_mw_profile
    
    # Calculate corresponding reactive power input
    profiles['load9_q_mvar'] = create_reactive_power_profile(net, 8, load9_p_mw_profile)
    profiles['load3_q_mvar'] = create_reactive_power_profile(net, 2, load3_p_mw_profile)
    
    # Create a DFData source from the DataFrame
    ds = DFData(profiles)
    
    return profiles, ds, n_timesteps
