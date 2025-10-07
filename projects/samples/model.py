import openstudio
from pathlib import Path

# Create a new OpenStudio model
model = openstudio.model.Model()

# Add a space
space = openstudio.model.Space(model)
space.setName("Space 1")

# Define the geometry
length = 10
width = 10
height = 3

# Create the floor polygon
floor_polygon = openstudio.Point3dVector()
floor_polygon.append(openstudio.Point3d(0, 0, 0))
floor_polygon.append(openstudio.Point3d(length, 0, 0))
floor_polygon.append(openstudio.Point3d(length, width, 0))
floor_polygon.append(openstudio.Point3d(0, width, 0))

# Create floor and ceiling
floor = openstudio.model.Surface(floor_polygon, model)
floor.setSpace(space)

ceiling_polygon = openstudio.Point3dVector()
ceiling_polygon.append(openstudio.Point3d(0, 0, height))
ceiling_polygon.append(openstudio.Point3d(length, 0, height))
ceiling_polygon.append(openstudio.Point3d(length, width, height))
ceiling_polygon.append(openstudio.Point3d(0, width, height))

ceiling = openstudio.model.Surface(ceiling_polygon, model)
ceiling.setSpace(space)

# Create the walls
for i in range(4):
    wall_polygon = openstudio.Point3dVector()
    p1 = floor_polygon[i]
    p2 = floor_polygon[(i + 1) % 4]
    wall_polygon.append(p1)
    wall_polygon.append(p2)
    wall_polygon.append(openstudio.Point3d(p2.x(), p2.y(), height))
    wall_polygon.append(openstudio.Point3d(p1.x(), p1.y(), height))

    wall = openstudio.model.Surface(wall_polygon, model)
    wall.setSpace(space)

# Create a thermal zone and associate it with the space
thermal_zone = openstudio.model.ThermalZone(model)
space.setThermalZone(thermal_zone)

# Add an HVAC system (a simple Ideal Air Loads system for simplicity)
hvac = openstudio.model.ZoneHVACIdealLoadsAirSystem(model)
hvac.addToThermalZone(thermal_zone)

# Add a lighting system
lights_def = openstudio.model.LightsDefinition(model)
lights = openstudio.model.Lights(lights_def)
lights.setSpace(space)

# Save the model to a file
osm_path = Path("/Users/shaikmohammadshaid/Documents/projects/samples/model.osm")
model.save(str(osm_path), True)
print(f"Model saved to {osm_path}")
