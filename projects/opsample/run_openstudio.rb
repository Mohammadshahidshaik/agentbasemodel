
require 'openstudio'

# Load the OSM file
model_path = OpenStudio::Path.new("#{osm_path}")
translator = OpenStudio::OSVersion::VersionTranslator.new
model = translator.loadModel(model_path)
if model.empty?
  raise "Failed to load the model."
end
model = model.get

# Set up the workflow
workflow = OpenStudio::WorkflowJSON.new
workflow.setSeedFile(model_path)
workflow.save(OpenStudio::Path.new("in.osw"))

# Run the workflow
cmd = "openstudio run -w in.osw"
system(cmd)
