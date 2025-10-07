import openstudio
import os
import subprocess
from pathlib import Path

# Paths to the necessary files
osm_path = "/Users/shaikmohammadshaid/Documents/projects/opsample/ex2.osm"
weather_file_path = "/Users/shaikmohammadshaid/Documents/projects/opsample/weatherfile.epw"
output_path = "/Users/shaikmohammadshaid/Documents/projects/opsample/output"
energyplus_path = "/Applications/EnergyPlus-24-1-0/energyplus"

# Verify that the EnergyPlus executable exists
if not os.path.isfile(energyplus_path):
    raise FileNotFoundError(f"EnergyPlus executable not found at {energyplus_path}")

# Ensure output directory exists
os.makedirs(output_path, exist_ok=True)

# Convert paths to OpenStudio paths
osm_openstudio_path = openstudio.path(osm_path)
weather_openstudio_path = openstudio.path(weather_file_path)
output_openstudio_path = openstudio.path(output_path)

# Debug statement to verify path conversion
print(f"osm_openstudio_path: {osm_openstudio_path}")
print(f"osm_openstudio_path type: {type(osm_openstudio_path)}")

# Verify the existence of the .osm file
if not os.path.isfile(osm_path):
    raise FileNotFoundError(f"OSM file not found at {osm_path}")

# Load the OpenStudio model
optional_model = openstudio.model.Model.load(openstudio.toPath(osm_path))
print(f"optional_model: {optional_model}")

if optional_model.is_initialized():
    model = optional_model.get()
    print("Model loaded successfully!")
else:
    raise Exception("Failed to load the model.")

# Create a simulation control object and set run period
simulation_control = model.getSimulationControl()
simulation_control.setRunSimulationforSizingPeriods(True)
simulation_control.setRunSimulationforWeatherFileRunPeriods(True)

# Set the weather file
epw_file = openstudio.EpwFile(weather_openstudio_path)
weather = openstudio.model.WeatherFile.setWeatherFile(model, epw_file)
if not weather:
    raise Exception("Failed to set the weather file.")

# Save the model to the output directory
model_output_path = openstudio.toPath(os.path.join(output_path, "in.osm"))
if not model.save(model_output_path, True):
    raise Exception("Failed to save the model to the output directory.")

# Translate the model to EnergyPlus IDF
forward_translator = openstudio.energyplus.ForwardTranslator()
idf = forward_translator.translateModel(model)
idf_output_path = openstudio.toPath(os.path.join(output_path, "in.idf"))
idf.save(idf_output_path, True)

# Prepare the EnergyPlus command
idf_path_str = str(idf_output_path)  # Ensure this is a string
energyplus_cmd = [
    energyplus_path,
    "-w", weather_file_path,
    "-d", output_path,
    idf_path_str
]

print(f"Running command: {' '.join(energyplus_cmd)}")

# Run EnergyPlus using subprocess
try:
    result = subprocess.run(energyplus_cmd, check=True, capture_output=True, text=True)
    print("Simulation completed successfully!")
    print("Output:", result.stdout)
    print("Errors:", result.stderr)
except subprocess.CalledProcessError as e:
    print("Simulation failed.")
    print("Output:", e.stdout)
    print("Errors:", e.stderr)
except FileNotFoundError as e:
    print(f"File not found: {e.filename}")
except Exception as e:
    print(f"An error occurred: {str(e)}")
