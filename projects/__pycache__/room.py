from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import SingleGrid
from mesa.visualization.modules import CanvasGrid
from mesa.visualization.ModularVisualization import ModularServer
import pandas as pd

class EnvironmentalAgent(Agent):
    def __init__(self, unique_id, model, agent_type, occupant=None):
        super().__init__(unique_id, model)
        self.agent_type = agent_type
        self.occupant = occupant
        self.preferredTemperature = 22
        self.preferredLight = 44
        self.preferredAirQuality = 33
        self.preferredAcoustics = 4
        self.preferredBlindStatus = "Close"
        self.blindAttitude = 3
        self.blindPercievedNorm = 3
        self.blindPercievedBehavioralControl = 3
        self.preferredWindowStatus = "Close"
        self.windowAttitude = 3
        self.windowPercievedNorm = 3
        self.windowPercievedBehavioralControl = 4
        self.preferredvisualSatisfaction = "ok"
        self.temperature = 0
        self.light = 0
        self.airQuality = 0
        self.acoustics = 0
        self.windowStatus = None
        self.blindStatus = None

        if agent_type == "occupant":
            self.preferredVisualSatisfaction = "ok"

    def move(self):
        if self.agent_type == "occupant":
            possible_steps = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False)
            new_position = self.random.choice(possible_steps)
            self.model.grid.move_agent(self, new_position)

    def update_state(self, environmental_data):
        if self.agent_type == "occupant":
            if 'occupant' in environmental_data:
                self.airQuality = environmental_data['occupant']
        if 'Light' in environmental_data:
            self.light = environmental_data['Light']
        if 'Temperature' in environmental_data:
            self.temperature = environmental_data['Temperature']
        if 'Air Quality' in environmental_data:
            self.airQuality = int(environmental_data['Air Quality'])
        if 'Acoustics' in environmental_data:
            self.acoustics = int(environmental_data['Acoustics'])
        if 'Window' in environmental_data:
            self.windowStatus = environmental_data['Window']
        if 'Blind' in environmental_data:
            self.blindStatus = environmental_data['Blind']

    def adjust_light(self):
        if self.agent_type == "light" and self.preferredLight is not None:
            iteration = 0
            while self.light != self.preferredLight:
                if self.light < self.preferredLight:
                    self.light += 1
                elif self.light > self.preferredLight:
                    self.light -= 1
                iteration += 1

    def adjust_temperature(self):
        if self.agent_type == "temperature" and self.preferredTemperature is not None:
            windowStatus = self.model.window.windowStatus
            blindStatus = self.model.blind.blindStatus
            season = self.model.season
            skyCondition = self.model.skyCondition
            windCondition = self.model.windCondition

            if windowStatus == "Closed" and blindStatus == "closed":
                self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter())
            elif windowStatus == "Opened" and blindStatus == "closed":
                if season == "Winter":
                    self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) - 5
                elif season == "Summer":
                    self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 5
            elif windowStatus == "Opened" and blindStatus == "opened":
                if season == "Winter":
                    if skyCondition == "Cloudy":
                        self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) - 5
                    elif skyCondition == "Sunny":
                        self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) - 3
                elif season == "Summer":
                    if skyCondition == "Cloudy":
                        if windCondition == "Not_Windy":
                            self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 3
                        elif windCondition == "Windy":
                            self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 2
                    elif skyCondition == "Sunny":
                        if windCondition == "Not_Windy":
                            self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 5
                        elif windCondition == "Windy":
                            self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 3
            elif windowStatus == "Closed" and blindStatus == "opened":
                if skyCondition == "Cloudy":
                    self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter())
                elif skyCondition == "Sunny":
                    self.temperature = self.model.environment_data.get_cell_numeric_value("T", self.model.hour_counter(), self.model.day_counter()) + 2

            if self.model.airConditionStatus == "On":
                self.temperature = self.preferredTemperature

            iteration = 0
            while self.temperature != self.preferredTemperature:
                if self.temperature < self.preferredTemperature:
                    self.temperature += 1
                elif self.temperature > self.preferredTemperature:
                    self.temperature -= 1
                iteration += 1

    def adjust_air_quality(self):
        if self.agent_type == "air_quality" and self.preferredAirQuality is not None:
            iteration = 0
            while self.airQuality != self.preferredAirQuality:
                if self.airQuality > self.preferredAirQuality:
                    self.windowStatus = 'Opened'
                    self.airQuality -= 1
                elif self.airQuality < self.preferredAirQuality:
                    self.windowStatus = 'Closed'
                    self.airQuality += 1
                iteration += 1

    def adjust_acoustics(self):
        if self.agent_type == "acoustics" and self.preferredAcoustics is not None:
            max_iterations = 10
            iteration = 0
            while self.acoustics != self.preferredAcoustics and iteration < max_iterations:
                if self.acoustics > self.preferredAcoustics:
                    self.windowStatus = 'Closed'
                    self.acoustics -= 1
                elif self.acoustics < self.preferredAcoustics:
                    self.windowStatus = 'Opened'
                    self.acoustics += 1
                iteration += 1

    def adjust_window_status(self):
        if self.agent_type == "window" and self.preferredWindowStatus is not None:
            if self.windowStatus != self.preferredWindowStatus:
                self.windowStatus = self.preferredWindowStatus

    def adjust_blind_status(self):
        if self.agent_type == "blind" and self.preferredBlindStatus is not None:
            if self.blindStatus != self.preferredBlindStatus:
                self.blindStatus = self.preferredBlindStatus

    def chech_blind_status(self):
        if self.blindStatus != "Close":
            self.view = "View"
        else:
            self.view = "No_View"


class RoomModel(Model):
    def __init__(self, width, height, day_night_cycle):
        self.num_agents = 7
        self.grid = SingleGrid(width, height, True)
        self.day_night_cycle = day_night_cycle
        self.current_step = 0
        self.schedule = RandomActivation(self)
        self.environment_data = pd.read_csv(r'/Users/shaikmohammadshaid/Documents/projects/updated_dataset.csv')
        self.environment_data_index = 0

        self.season = "Winter"
        self.skyCondition = "Cloudy"
        self.windCondition = "Not_Windy"
        self.airConditionStatus = "Off"

        occupant = EnvironmentalAgent(0, self, "occupant")
        x, y = 3, 3
        self.grid.place_agent(occupant, (x, y))
        self.schedule.add(occupant)
        self.occupant = occupant

        temperature = EnvironmentalAgent(1, self, "temperature", occupant)
        self.temperature_position = (1, 5)
        self.grid.place_agent(temperature, self.temperature_position)
        self.schedule.add(temperature)
        self.temperature = temperature

        light = EnvironmentalAgent(2, self, "light", occupant)
        self.light_position = (7, 5)
        self.grid.place_agent(light, self.light_position)
        self.schedule.add(light)
        self.light = light

        air_quality = EnvironmentalAgent(3, self, "air_quality", occupant)
        self.air_quality_position = (2, 5)
        self.grid.place_agent(air_quality, self.air_quality_position)
        self.schedule.add(air_quality)
        self.air_quality = air_quality

        acoustics = EnvironmentalAgent(4, self, "acoustics", occupant)
        self.acoustics_position = (3, 5)
        self.grid.place_agent(acoustics, self.acoustics_position)
        self.schedule.add(acoustics)
        self.acoustics = acoustics

        window = EnvironmentalAgent(5, self, "window", occupant)
        self.window_position = (4, 5)
        self.grid.place_agent(window, self.window_position)
        self.schedule.add(window)
        self.window = window

        blind = EnvironmentalAgent(6, self, "blind", occupant)
        self.blind_position = (5, 5)
        self.grid.place_agent(blind, self.blind_position)
        self.schedule.add(blind)
        self.blind = blind

    def get_environmental_data(self):
        if self.environment_data_index < len(self.environment_data):
            row = self.environment_data.iloc[self.environment_data_index]
            self.environment_data_index += 1
            return row.to_dict()
        else:
            return None

    def step(self):
        print("Step function called, Current Step:", self.current_step)
        environmental_data = self.get_environmental_data()

        if environmental_data:
            for agent in self.schedule.agents:
                if hasattr(agent, 'update_state'):
                    agent.update_state(environmental_data)

            all_agents_at_preferred_state = False
            max_iterations = 1000
            iteration = 0

            while not all_agents_at_preferred_state and iteration < max_iterations:
                all_agents_at_preferred_state = True
                iteration += 1

                for agent in self.schedule.agents:
                    if agent.agent_type == "light":
                        agent.adjust_light()
                        if agent.preferredLight is not None and agent.light != agent.preferredLight:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "temperature":
                        agent.adjust_temperature()
                        if agent.preferredTemperature is not None and agent.temperature != agent.preferredTemperature:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "air_quality":
                        agent.adjust_air_quality()
                        if agent.preferredAirQuality is not None and agent.airQuality != agent.preferredAirQuality:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "acoustics":
                        agent.adjust_acoustics()
                        if agent.preferredAcoustics is not None and agent.acoustics != agent.preferredAcoustics:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "window":
                        agent.adjust_window_status()
                        if agent.preferredWindowStatus is not None and agent.windowStatus != agent.preferredWindowStatus:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "blind":
                        agent.adjust_blind_status()
                        if agent.preferredBlindStatus is not None and agent.blindStatus != agent.preferredBlindStatus:
                            all_agents_at_preferred_state = False

                self.schedule.step()
                self.current_step += 1

            if iteration >= max_iterations:
                print("Reached maximum iterations in while loop. Exiting to avoid infinite loop.")

def agent_portrayal(agent):
    portrayal = {"Shape": "circle", "Filled": "true", "r": 0.5, "Layer": 0}
    if agent.agent_type == "occupant":
        portrayal["Color"] = "blue"
    elif agent.agent_type == "light":
        portrayal["Color"] = "green" if agent.light == agent.preferredLight else "black"
    elif agent.agent_type == "temperature":
        portrayal["Color"] = "green" if agent.temperature == agent.preferredTemperature else "gray"
    elif agent.agent_type == "air_quality":
        portrayal["Color"] = "yellow" if agent.airQuality == agent.preferredAirQuality else "brown"
    elif agent.agent_type == "acoustics":
        portrayal["Color"] = "purple" if agent.acoustics == agent.preferredAcoustics else "orange"
    elif agent.agent_type == "window":
        portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5, "h": 0.5, "Layer": 0}
        portrayal["Color"] = "black" if agent.windowStatus == "Closed" else "gray"
    elif agent.agent_type == "blind":
        portrayal["Color"] = "pink" if agent.blindStatus == agent.preferredBlindStatus else "red"
    return portrayal

def main():
    width, height = 10, 10
    day_night_cycle = 24

    model = RoomModel(width, height, day_night_cycle)
    grid = CanvasGrid(agent_portrayal, width, height, 500, 500)

    server = ModularServer(
        RoomModel,
        [grid],
        "Room Model",
        {"width": width, "height": height, "day_night_cycle": day_night_cycle}
    )

    server.port = 8521
    server.launch()

if __name__ == "__main__":
    main()
