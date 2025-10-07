import openstudio
import os
import subprocess
import pandas as pd
from roomagents import RoomModel, agent_portrayal

# Define the paths to your files (string paths)
osm_path = "/Users/shaikmohammadshaid/Documents/projects/samples/model.osm"
weather_file_path = "/Users/shaikmohammadshaid/Documents/projects/samples/weatherfile.epw"
output_path = "/Users/shaikmohammadshaid/Documents/projects/samples/output"

# Ensure output directory exists
os.makedirs(output_path, exist_ok=True)

# Check if paths exist
if not os.path.exists(osm_path):
    raise FileNotFoundError(f"The OpenStudio model file does not exist at {osm_path}")

if not os.path.exists(weather_file_path):
    raise FileNotFoundError(f"The weather file does not exist at {weather_file_path}")

# Convert file paths to OpenStudio paths (OpenStudio path objects)
osm_openstudio_path = "/Applications/OpenStudioApplication-1.7.1"
weather_openstudio_path = openstudio.path(weather_file_path)

# Debugging output paths
print(f"OSM Path: {osm_openstudio_path}")
print(f"Weather Path: {weather_openstudio_path}")

# Load the OpenStudio model using the OpenStudio path object
model = openstudio.model.Model.load(osm_openstudio_path)
if model.is_initialized():
    model = model.get()
    print("OpenStudio model loaded successfully!")
else:
    print("Failed to load the OpenStudio model.")

# Initialize the RoomModel (your agent-based model)
room_model = RoomModel(width=12, height=12, day_night_cycle=[True, False, True, False])

# Function to run the EnergyPlus simulation
def run_energyplus_simulation():
    forward_translator = openstudio.energyplus.ForwardTranslator()
    idf = forward_translator.translateModel(model)
    idf_output_path = openstudio.path(os.path.join(output_path, "in.idf"))
    idf.save(idf_output_path, True)
    energyplus_path = "/Applications/EnergyPlus-24-1-0/energyplus"  # Change this if EnergyPlus is installed elsewhere
    idf_path_str = str(idf_output_path)
    energyplus_cmd = [
        energyplus_path,
        "-w", str(weather_file_path),  # Convert weather file path to string
        "-d", output_path,
        idf_path_str
    ]
    result = subprocess.run(energyplus_cmd, check=True, capture_output=True, text=True)
    if result.returncode == 0:
        print("EnergyPlus simulation completed successfully!")
    else:
        print("EnergyPlus simulation failed.")
        print("Output:", result.stdout)
        print("Errors:", result.stderr)

# Function to update OpenStudio model parameters based on agent actions
def update_openstudio_model(room_model, model):
    for agent in room_model.schedule.agents:
        if isinstance(agent, LightAgent):
            # Update light settings in OpenStudio model
            pass
        elif isinstance(agent, TemperatureController):
            # Update temperature settings in OpenStudio model
            pass
        elif isinstance(agent, AirQualityManager):
            # Update air quality settings in OpenStudio model
            pass
        elif isinstance(agent, AcousticsManager):
            # Update acoustics settings in OpenStudio model
            pass
        elif isinstance(agent, WindowAgent):
            # Update window status in OpenStudio model
            pass
        elif isinstance(agent, BlindAgent):
            # Update blind status in OpenStudio model
            pass

# Function to update agent states based on EnergyPlus results
def update_agents_from_simulation(room_model, simulation_results):
    # Update agents' states based on simulation results
    pass

# Main loop to run the simulation iteratively
for step in range(10):  # Adjust the range as needed
    print(f"Simulation step {step + 1}")
    
    # Run agent-based model step
    room_model.step()
    
    # Update OpenStudio model based on agent actions
    update_openstudio_model(room_model, model)
    
    # Run EnergyPlus simulation
    run_energyplus_simulation()
    
    # Update agents based on simulation results
    simulation_results = None  # Fetch results from EnergyPlus output
    update_agents_from_simulation(room_model, simulation_results)

print("Simulation completed.")
