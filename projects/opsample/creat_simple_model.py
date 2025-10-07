import openstudio

# Create a new model
model = openstudio.model.Model()

# Create a new space
space = openstudio.model.Space(model)

# Create a new thermal zone and assign the space to it
thermal_zone = openstudio.model.ThermalZone(model)
space.setThermalZone(thermal_zone)

# Create a simple construction and assign it to the space's surfaces
construction = openstudio.model.Construction(model)
material = openstudio.model.StandardOpaqueMaterial(model)
material.setName("Simple Material")
material.setThermalConductivity(0.5)
material.setThickness(0.1)
construction.insertLayer(0, material)

# Apply construction to all surfaces of the space
for surface in space.surfaces():
    surface.setConstruction(construction)

# Save the model to an OSM file
osm_path = openstudio.path("simple_model.osm")
model.save(osm_path, True)

print("OSM file saved at:", osm_path)
