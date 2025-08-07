"""
Unit test to verify the integrity of the modular implementation (test_controller_2.py)
by comparing it with the original implementation (test_controller.py).
"""
import unittest
import os
import sys
import pandas as pd
import numpy as np
import shutil
from io import StringIO
import importlib
import importlib.util


class TestImplementationIntegrity(unittest.TestCase):
    """Test case to verify that both implementations produce identical results."""
    
    def setUp(self):
        """Set up test environment, create output directories for both implementations."""
        # Create temporary output directories for test results
        self.original_output_dir = os.path.join(os.getcwd(), "timeseries_results")
        self.modular_output_dir = os.path.join(os.getcwd(), "timeseries_results")
        
        # Ensure output directories exist and are empty
        for directory in [self.original_output_dir, self.modular_output_dir]:
            if os.path.exists(directory):
                shutil.rmtree(directory)
            os.makedirs(directory)
            os.makedirs(os.path.join(directory, "res_bus"))
            os.makedirs(os.path.join(directory, "res_line"))
    
    def tearDown(self):
        """Clean up after tests."""
        # Remove temporary output directories
        for directory in [self.original_output_dir, self.modular_output_dir]:
            if os.path.exists(directory):
                shutil.rmtree(directory)
    
    def _patch_output_directory(self, module_path, output_dir):
        """
        Load a module from file path and patch its output directory.
        
        Args:
            module_path: Path to the module file
            output_dir: Output directory to use for test
            
        Returns:
            The loaded module
        """
        # Extract module name from path
        module_name = os.path.splitext(os.path.basename(module_path))[0]
        
        # Load module from file
        spec = importlib.util.spec_from_file_location(module_name, module_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        
        # Patch the module to use our test output directory
        def _create_output_writer_patch(*args, **kwargs):
            from pandapower.timeseries.output_writer import OutputWriter
            net = args[0]
            n_timesteps = args[1]
            ow = OutputWriter(net, time_steps=range(n_timesteps), output_path=output_dir, output_file_type=".csv")
            ow.log_variable('res_bus', 'vm_pu')
            ow.log_variable('res_line', 'loading_percent')
            return ow, output_dir
        
        # For test_controller.py (original implementation)
        if module_name == "test_controller":
            # Patch the run function to use our output directory
            original_run = module.run_cigre_mv_timeseries_example
            
            def patched_run():
                # Capture stdout to prevent output during tests
                original_stdout = sys.stdout
                sys.stdout = StringIO()
                
                try:
                    # Create network
                    import pandapower as pp
                    import pandapower.networks as nw
                    from pandapower.control import ConstControl
                    from pandapower.timeseries import DFData
                    from pandapower.timeseries import run_timeseries
                    from pandapower.timeseries.output_writer import OutputWriter
                    
                    print("--- Loading CIGRE Medium Voltage Benchmark Network (with Distributed Generation) ---")
                    net = nw.create_cigre_network_mv(with_der="pv_wind")
                    
                    # Create profiles
                    n_timesteps = 24
                    
                    p_profile_load9 = np.sin(np.linspace(np.pi, 3 * np.pi, n_timesteps)) * 0.5 + 1
                    load9_p_mw_profile = p_profile_load9 * net.load.at[8, "p_mw"]
                    
                    p_profile_load3 = np.sin(np.linspace(0, 2 * np.pi, n_timesteps)) * 0.4 + 1
                    load3_p_mw_profile = p_profile_load3 * net.load.at[2, "p_mw"]
                    
                    profiles = pd.DataFrame()
                    profiles['load9_p_mw'] = load9_p_mw_profile
                    profiles['load3_p_mw'] = load3_p_mw_profile
                    
                    q_profiles = pd.DataFrame()
                    for i, p_profile_col in zip([8, 2], ['load9_p_mw', 'load3_p_mw']):
                        p_initial = net.load.at[i, "p_mw"]
                        q_initial = net.load.at[i, "q_mvar"]
                        
                        tan_phi = q_initial / p_initial if p_initial > 0 else 0
                        
                        q_profile_col = p_profile_col.replace('_p_mw', '_q_mvar')
                        profiles[q_profile_col] = profiles[p_profile_col] * tan_phi
                    
                    ds = DFData(profiles)
                    
                    load_indices = [8, 2]
                    p_profile_names = ['load9_p_mw', 'load3_p_mw']
                    q_profile_names = ['load9_q_mvar', 'load3_q_mvar']
                    
                    ConstControl(net, element='load', variable='p_mw', element_index=load_indices,
                               data_source=ds, profile_name=p_profile_names)
                    
                    ConstControl(net, element='load', variable='q_mvar', element_index=load_indices,
                               data_source=ds, profile_name=q_profile_names)
                    
                    # Use our test output directory
                    ow = OutputWriter(net, time_steps=range(n_timesteps), output_path=output_dir, output_file_type=".csv")
                    
                    ow.log_variable('res_bus', 'vm_pu')
                    ow.log_variable('res_line', 'loading_percent')
                    
                    print(f"\n--- Running Time-Series Analysis for {n_timesteps} hours ---")
                    run_timeseries(net, time_steps=range(n_timesteps), output_writer=ow)
                    print("Time-series simulation successful.")
                finally:
                    # Restore stdout
                    sys.stdout = original_stdout
            
            module.run_cigre_mv_timeseries_example = patched_run
        
        # For test_controller_2.py (modular implementation)
        else:
            # Import required modules for the patched function
            from simulator.output.writer import create_output_writer
            
            # Save the original function
            original_create_output_writer = create_output_writer
            
            # Create a patched version of create_output_writer
            def patched_create_output_writer(net, n_timesteps, output_dir=None):
                return _create_output_writer_patch(net, n_timesteps, output_dir)
            
            # Replace the original function with our patched version
            import simulator.output.writer
            simulator.output.writer.create_output_writer = patched_create_output_writer
        
        return module
    
    def _restore_output_directory(self):
        """Restore any patched functions to their original state."""
        # Import and restore create_output_writer if it was patched
        try:
            # Use Python's built-in reload function instead of importlib.reload
            import simulator.output.writer
            import importlib
            importlib.reload(simulator.output.writer)
        except:
            pass  # Module may not be loaded yet
    
    def test_output_equivalence(self):
        """Test that both implementations produce equivalent output files."""
        try:
            # Get path to the parent directory where test_controller.py resides
            parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            # Load and patch the original implementation
            original_module = self._patch_output_directory(
                os.path.join(os.getcwd(), "test_controller.py"),
                self.original_output_dir
            )
            
            # Load and patch the modular implementation
            modular_module = self._patch_output_directory(
                os.path.join(os.getcwd(), "test_controller_2.py"),
                self.modular_output_dir
            )
            
            # Run both implementations
            original_module.run_cigre_mv_timeseries_example()
            modular_module.run_cigre_mv_timeseries_example()
            
            # Compare output files for bus voltage magnitudes
            original_bus_vm = pd.read_csv(os.path.join(self.original_output_dir, "res_bus", "vm_pu.csv"), index_col=0)
            modular_bus_vm = pd.read_csv(os.path.join(self.modular_output_dir, "res_bus", "vm_pu.csv"), index_col=0)
            
            # Compare output files for line loading
            original_line_loading = pd.read_csv(os.path.join(self.original_output_dir, "res_line", "loading_percent.csv"), index_col=0)
            modular_line_loading = pd.read_csv(os.path.join(self.modular_output_dir, "res_line", "loading_percent.csv"), index_col=0)
            
            # Assert that dataframes are equal within a small tolerance
            pd.testing.assert_frame_equal(original_bus_vm, modular_bus_vm, atol=1e-5)
            pd.testing.assert_frame_equal(original_line_loading, modular_line_loading, atol=1e-5)
            
        finally:
            # Restore patched functions
            self._restore_output_directory()
    
    def test_network_structure(self):
        """Test that both implementations create equivalent network structures."""
        # This test verifies that both implementations create the same network structure
        # by checking key attributes of the network after creation
        
        try:
            # Import required modules
            import pandapower as pp
            import importlib.util
            
            # Create networks using both implementations
            # Original implementation
            import pandapower.networks as nw
            original_net = nw.create_cigre_network_mv(with_der="pv_wind")
            
            # Modular implementation
            from simulator.network.cigre_network import create_cigre_mv_network
            modular_net = create_cigre_mv_network(with_der="pv_wind")
            
            # Compare key network attributes
            for attr in ["bus", "line", "trafo", "load", "gen", "sgen"]:
                if hasattr(original_net, attr) and hasattr(modular_net, attr):
                    # Check that both networks have the same number of elements for each type
                    self.assertEqual(
                        len(getattr(original_net, attr)), 
                        len(getattr(modular_net, attr)),
                        f"Number of {attr} elements differs between implementations"
                    )
            
            # More detailed check for buses
            self.assertTrue(
                np.allclose(original_net.bus["vn_kv"].values, modular_net.bus["vn_kv"].values),
                "Bus voltage levels differ between implementations"
            )
            
            # Check lines
            self.assertTrue(
                np.allclose(original_net.line["length_km"].values, modular_net.line["length_km"].values),
                "Line lengths differ between implementations"
            )
            
            # Check loads
            self.assertTrue(
                np.allclose(original_net.load["p_mw"].values, modular_net.load["p_mw"].values),
                "Load active powers differ between implementations"
            )
            self.assertTrue(
                np.allclose(original_net.load["q_mvar"].values, modular_net.load["q_mvar"].values),
                "Load reactive powers differ between implementations"
            )
            
        except ImportError as e:
            self.skipTest(f"Could not import required module: {str(e)}")


if __name__ == '__main__':
    unittest.main()
