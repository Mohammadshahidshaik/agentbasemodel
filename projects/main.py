from mesa.visualization.modules import CanvasGrid
from mesa.visualization.ModularVisualization import ModularServer
from roomagents import RoomModel,agent_portrayal  # Adjust this import based on your file structure

from mesa.visualization.modules import CanvasGrid
from mesa.visualization.ModularVisualization import ModularServer

def launch_simulation(agent_portrayal, grid_width, grid_height, canvas_width, canvas_height, server_width, server_height, port, day_night_cycle=None):
    if day_night_cycle is None:
        day_night_cycle = [True, False, True, False]  # Default day-night cycle

    grid = CanvasGrid(agent_portrayal, grid_width, grid_height, canvas_width, canvas_height)
    server = ModularServer(RoomModel, [grid], "Room Model", {"width": server_width, "height": server_height, "day_night_cycle": day_night_cycle})
    server.launch(port=port)

# Example usage
if __name__ == "__main__":
    launch_simulation(agent_portrayal, 10, 10, 500, 500, 10, 10, 5002)






# def launch_simulation(agent_portrayal, grid_width, grid_height, canvas_width, canvas_height, server_width, server_height, port, day_night_cycle=None):
#     """
#     Function to set up and launch the simulation server.

#     :param agent_portrayal: The portrayal method for agents
#     :param grid_width: Width of the grid for visualization
#     :param grid_height: Height of the grid for visualization
#     :param canvas_width: Width of the canvas for visualization
#     :param canvas_height: Height of the canvas for visualization
#     :param server_width: Width of the model grid
#     :param server_height: Height of the model grid
#     :param port: Port to launch the server on
#     :param day_night_cycle: List representing the day-night cycle
#     """
#     if day_night_cycle is None:
#         day_night_cycle = [True, False, True, False]  # Default day-night cycle

#     grid = CanvasGrid(agent_portrayal, grid_width, grid_height, canvas_width, canvas_height)
#     server = ModularServer(RoomModel, [grid], "Room Model", {"width": server_width, "height": server_height, "day_night_cycle": day_night_cycle})
#     server.launch(port=port)

# # Example usage:
# if __name__ == "__main__":
#     agent_portrayal = agent_portrayal

#     launch_simulation(agent_portrayal, 10, 10, 500, 500, 12, 12, 5002)
