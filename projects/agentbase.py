from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import SingleGrid
from mesa.visualization.modules import CanvasGrid
from mesa.visualization.ModularVisualization import ModularServer
import random
import pandas as pd

class OccupantAgent(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.preferredTemperature = 22
        self.preferredLight = 44
        self.preferredairQuality = 33
        self.preferredAcoustics = 4
        self.preferredblindstatus = "Close"
        self.blindAttitude =3 
        self.blindPercievedNorm =3 
        self.blindPercievedBehavioralControl =3
        self.preferredwindowstatus = "Close"
        self.windowAttitude = 3
        self.windowPercievedNorm =3
        self.windowPercievedBehavioralControl = 4
        self.visualSatisfaction = None
    def move(self):
        # Implement the occupant's movement behavior here
        possible_steps = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False)
        new_position = self.random.choice(possible_steps)
        self.model.grid.move_agent(self, new_position)
    
    def update_state(self, environmental_data):
        if 'occupant' in environmental_data:
            self.airQuality = environmental_data['occupant']
    
class ieq_priority(Agent):
        
    def check_ieq_priority_condition(thermal_satisfaction,visual_satisfaction,acoustical_satisfaction,air_quality_satisfaction,ieq_priority):

        if ((thermal_satisfaction == "Thermally_Hot" or thermal_satisfaction == "Thermally_Cold") and ieq_priority == "Thermal_Comfort"):
            ieq_priority_condition = True

        elif ((visual_satisfaction == "Bright_Light_With_View" or visual_satisfaction == "Dim_Light_With_View"or visual_satisfaction == "Dim_Light_With_No_View")and ieq_priority == "Visual_Comfort"):
            ieq_priority_condition = True

        elif (acoustical_satisfaction == "Acoustically_Dissatisfied" and ieq_priority == "Acoustical_Comfort"):
            ieq_priority_condition = True

        elif (air_quality_satisfaction == "Air_Quality_Dissatisfied" and ieq_priority == "AirQuality_Comfort"):
            ieq_priority_condition = True
        else :
            ieq_priority = False
        return ieq_priority_condition

    def check_ieq_priority_achieved_condition(thermal_satisfaction,visual_satisfaction,acoustical_satisfaction,air_quality_satisfaction,ieq_priority):

        if (
            thermal_satisfaction == "Thermally_Satisfied"
            and ieq_priority == "Thermal_Comfort"
        ):
            ieq_priority_achieved_condition = True

        elif (
            visual_satisfaction == "Sufficient_Light_With_View"
            and ieq_priority == "Visual_Comfort"
        ):
            ieq_priority_achieved_condition = True

        elif (
            acoustical_satisfaction == "Acoustically_Satisfied"
            and ieq_priority == "Acoustical_Comfort"
        ):
            ieq_priority_achieved_condition = True

        elif (
            air_quality_satisfaction == "Air_Quality_Satisfied"
            and ieq_priority == "AirQuality_Comfort"
        ):
            ieq_priority_achieved_condition = True
        
        else :
            ieq_priority_achieved_condition = False

        return ieq_priority_achieved_condition

    def check_ieq_second_choice_condition(
        thermal_satisfaction,
        visual_satisfaction,
        acoustical_satisfaction,
        ieq_second_choice,
    ):

        if (
            (thermal_satisfaction == "Thermally_Hot" or thermal_satisfaction == "Thermally_Cold")
            and ieq_second_choice == "Thermal_Comfort"
        ):
            ieq_second_choice_condition = True

        elif (
            (visual_satisfaction == "Bright_Light_With_View"
            or visual_satisfaction == "Dim_Light_With_View"
            or visual_satisfaction == "Dim_Light_With_No_View")
            and ieq_second_choice == "Visual_Comfort"
        ):
            ieq_second_choice_condition = True

        elif (
            acoustical_satisfaction == "Acoustically_Dissatisfied"
            and ieq_second_choice == "Acoustical_Comfort"
        ):
            ieq_second_choice_condition = True
        
        else:
            ieq_second_choice_condition = False

        return ieq_second_choice_condition

class LightAgent(Agent):
    def __init__(self, unique_id, model,OccupantAgent):
        super().__init__(unique_id, model)
        #self.is_on = False
        self.occupant = OccupantAgent 
        self.preferredlight = OccupantAgent.preferredLight
        self.light = 0

    #def turn_on(self):
     #   self.is_on = True
      #  self.light = self.preferredlight

    #def turn_off(self):
     #   self.is_on = False
      #  self.light = 0
    
    # def update_state(self, environmental_data):
    #     if 'Light' in environmental_data:
    #         self.light = environmental_data['Light']
    #         print(f"New light: {self.light}")
    #         print(f"Preferred light: {self.preferredlight}")
    def update_state(self, environmental_data):
        if 'Light' in environmental_data:
            self.light = environmental_data['Light']
            #self.adjust_light()
            print(f"Preferred light: {self.preferredlight}")
            print(f"New light: {self.light}")
    # def Light_satisfaction(self):
    #     if self.Light== self.preferredLight:
    #         self.Light = 'Light_Satisfied'
    #     else:
    #         self.LightSatisfaction = 'Light_Dissatisfied'
    #     return self.LightSatisfaction

    def adjust_light(self):
        print(f"light: {self.light}, Preferred light: {self.preferredlight}")
        iteration =0
        while self.light != self.preferredlight:
            if self.light < self.preferredlight:
                self.light += 1  # Increment light
                # print("Incrementing light by 1")
            elif self.light > self.preferredlight:
                self.light -= 1  # Decrement light
                # print("Decrementing light by 1")
            iteration += 1
            print(f"Iteration {iteration}: light = {self.light}")
        print(f"Current light: {self.light}, Preferred light: {self.preferredlight}")

    #def set_preferredlight(self, light):
     #   self.preferredlight = light 

    def get_light(self):
        return self.light
    
class TemperatureController(Agent):
    def __init__(self,unique_id, model,occupant):
        super().__init__(unique_id, model)
        self.occupant = occupant
        self.preferredTemperature = occupant.preferredTemperature  # Default preferred temperature
        self.Temperature = 0
        self.visualSatisfaction = None
    
    def update_state(self, environmental_data):
        if 'Temperature' in environmental_data:
            self.Temperature = environmental_data['Temperature']
            print(f"New Temperature: {self.Temperature}")
            print(f"Preferred Temperature: {self.preferredTemperature}")
    def Check_temperature(self):
        if self.Temperature == self.preferredTemperature:
            self.TemperatureSatisfaction = 'Temperature_Satisfied'
        elif self.TemperatureSatisfaction > self.preferredTemperature:
            self.TemperatureSatisfaction = 'Temperature_Hot'
        elif self.TemperatureSatisfaction < self.preferredTemperature:
            self.TemperatureSatisfaction = 'Temperature_cold'
        print("thermal_satisfaction:{self.thermal_satisfaction}")
        return self.TemperatureSatisfaction
    
    def adjust_temperatue(self):
        print(f"Temperature: {self.Temperature}, Preferred Temperature: {self.preferredTemperature}")
        iteration = 0
        while self.Temperature != self.preferredTemperature :
            if self.Temperature < self.preferredTemperature:
                self.Temperature += 1  # Increment temperature by 1
                # print("Incrementing temperature by 1")
            elif self.Temperature > self.preferredTemperature:
                self.Temperature -= 1  # Decrement temperature by 1
                # print("Decrementing temperature by 1")
            # Update the temperature to the preferred temperature
            iteration += 1
            print(f"Iteration {iteration}: Temperature = {self.Temperature}")
        print(f"Current Temperature: {self.Temperature}, Preferred Temperature: {self.preferredTemperature}")
        
    #def set_preferred_temperature(self, temperature):
     #   self.preferredTemperature = temperature 

class AirQualityManager(Agent):
    def __init__(self, unique_id, model,occupant):
        super().__init__(unique_id, model)
        self.occupant =occupant
        self.preferredAirQuality = occupant.preferredairQuality  # Set the preferred air quality
        self.airQuality = 0

    def update_state(self, environmental_data):
        if 'Air Quality' in environmental_data:
            self.airQuality = int(environmental_data['Air Quality'])
        #self.air_quality_satisfaction()
        #self.adjust_air_quality()  # Adjust the environment based on the assessment
        print(f"New air quality: {self.preferredAirQuality}")
        print(f"Preferred air quality: {self.airQuality}")

    # def air_quality_satisfaction(self):
    #     if self.airQuality == self.preferredAirQuality:
    #         self.airQualitySatisfaction = 'Air_Quality_Satisfied'
    #     else:
    #         self.airQualitySatisfaction = 'Air_Quality_Dissatisfied'
    #     return self.airQualitySatisfaction

    def adjust_air_quality(self):
        # Incrementally adjust the air quality towards the preferred air quality
        iteration = 0
        print(f"air quality: {self.airQuality}, Preferred air quality: {self.preferredAirQuality}")
        while self.airQuality != self.preferredAirQuality:
            if self.airQuality > self.preferredAirQuality:
                self.windowStatus = 'Opened'
                self.airQuality -= 1  # Example decrement
                # print("Decrementing air quality by 1")
            elif self.airQuality < self.preferredAirQuality:
                self.windowStatus = 'Closed'
                self.airQuality += 1  # Example increment

            iteration += 1
            print(f"Iteration {iteration}: airQuality = {self.airQuality}")
                # print("Incrementing air quality by 1")
        print(f"Current air quality: {self.airQuality}, Preferred air quality: {self.preferredAirQuality}")
    
    #def set_preferred_air_quality(self, air_quality):
     #   self.preferredAirQuality = air_quality

class AcousticsManager(Agent):
    def __init__(self, unique_id, model,occupant):
        super().__init__(unique_id, model)
        self.occupant = occupant
        self.preferredAcoustics = occupant.preferredAcoustics  # Set the preferred acoustics level
        self.acoustics = 0

    
    def update_state(self, environmental_data):
        if 'Acoustics' in environmental_data:
            self.acoustics = int(environmental_data['Acoustics'])
        #self.acoustical_satisfaction()
        #self.adjust_acoustics()  # Adjust the acoustics based on the assessment
        print(f"New acousitics: {self.acoustics}")
        print(f"Preferred acousitics: {self.preferredAcoustics}")

    def acoustical_satisfaction(self):
        if self.acoustics == self.preferredAcoustics:
            self.acousticalSatisfaction = 'Acoustically_Satisfied'
        elif self.acoustics > self.preferredAcoustics:
            self.acousticalSatisfaction = 'Acoustically_Dissatisfied'
        else:
            self.acousticalSatisfaction = 'Neutral'
        return self.acousticalSatisfaction

    def adjust_acoustics(self):
        # Incrementally adjust the acoustics towards the preferred acoustics level
        print(f"Acoustics: {self.acoustics}, Preferred Acoustics: {self.preferredAcoustics}")
        max_iterations = 10  # Limit the number of iterations
        iteration = 0
        while self.acoustics != self.preferredAcoustics and iteration < max_iterations:
            if self.acoustics > self.preferredAcoustics:
                # Simulate actions that improve acoustics
                self.windowStatus = 'Closed'
                self.acoustics -= 1  # Example decrement
                # print("Decrementing acoustics by 1")
            elif self.acoustics < self.preferredAcoustics:
                # Simulate actions that worsen acoustics
                self.windowStatus = 'Opened'
                self.acoustics += 1  # Example increment
                # print("Incrementing acoustics by 1")
            iteration += 1
            print(f"Iteration {iteration}: Acoustics = {self.acoustics}")
        if iteration >= max_iterations:
            print("Reached maximum iterations. Exiting loop to avoid infinite run.")
        print(f"Current Acoustics: {self.acoustics}, Preferred Acoustics: {self.preferredAcoustics}")
    #def set_preferred_acoustics(self, acoustics):
     #   self.preferredAcoustics = acoustics

class WindowAgent(Agent):
    def __init__(self, unique_id, model,occupant):
        super().__init__(unique_id, model)
        self.windowStatus = None  # Window is initially closed
        self.occupant = occupant
        self.preferredwindowstatus = occupant.preferredwindowstatus
        self.windowAttitude = occupant.windowAttitude
        self.windowPercievedNorm = occupant.windowPercievedNorm
        self.windowPercievedBehavioralControl = occupant.windowPercievedBehavioralControl
    
    def update_state(self, environmental_data):
        if 'Window' in environmental_data:
            self.windowStatus = environmental_data['Window']
            print(f"Preferred window status: {self.preferredwindowstatus}")
            print(f"New window status: {self.windowStatus}")
        # self.calculate_window_intention(self)
        # self.adjust_window_status(self)
        # # Update logic for WindowAgent based on environmental data
        # Replace with actual update logic

    def calculate_window_intention(self, windowAttitude, windowPercievedNorm, windowPercievedBehavioralControl):
        window_Intention=(windowAttitude + windowPercievedNorm + windowPercievedBehavioralControl) / 3
        return window_Intention

    #def check_window_status(self,windowIntention, windowStatus):
     #if windowIntention >= 4 and windowStatus == "Closed":
      #  self.windowStatus = "Opened"
    # elif windowIntention < 4 and windowStatus == "Closed":
     #   self.windowStatus = "Closed"

     #return windowStatus
    def adjust_window_status(self):
        print(f"window status: {self.windowStatus}, Preferred window status: {self.preferredwindowstatus}")
        if self.windowStatus != self.preferredwindowstatus:
            self.windowStatus= self.preferredwindowstatus  
        print(f"window status: {self.windowStatus}, Preferred window status: {self.preferredwindowstatus}")
    # def adjust_window_status(self,window_Intention, windowAttitude, windowPercievedNorm, windowPercievedBehavioralControl, thermalSatisfaction, visualSatisfaction, IEQPriority, beliefTowardsOperatingWindow_Temperature):
        # windowIntention = self.calculate_window_intention(windowAttitude, windowPercievedNorm, windowPercievedBehavioralControl)
        # if window_Intention >= 4 and self.windowStatus == 'Closed':
        # # if (windowIntention >= 4 and self.windowStatus == 'Closed' and thermalSatisfaction == 'Thermally_Cold' and visualSatisfaction == 'Dim_Light_With_View' and IEQPriority == 'Thermal_Comfort' and beliefTowardsOperatingWindow_Temperature == 'Improve_Temperature'):
        #     self.windowStatus = 'Opened'

        # elif (windowIntention >= 4 and thermalSatisfaction == "Thermally_Hot" and
        # IEQPriority == "Thermal_Comfort" and
        # self.windowStatus == "Closed" and
        # beliefTowardsOperatingWindow_Temperature == "Improve_Temperature"):
        #     self.window_status = "Opened"

        # elif (thermalSatisfaction == "Thermally_Cold" and
        # IEQPriority == "Thermal_Comfort" and
        # self.windowStatus == "Closed" and
        # beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
        # windowIntention >= 4):
        #     self.window_status = "Opened"
        # elif (thermalSatisfaction == "Thermally_Cold" and
        # IEQPriority == "Thermal_Comfort" and
        # self.windowStatus == "Opened" and
        # beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
        # windowIntention >= 4):
        #     self.window_status = "Closed"
        # elif windowIntention < 4 and self.windowStatus == 'Closed':
        #     self.windowStatus = 'Closed'
        # return self.windowStatus

    #def step(self, main):
        # Use main model attributes to recalculate window intention
        # windowIntention = self.recalculate_window_intention_based_on_conditions(main)
        # self.adjust_window_status(windowIntention)
        # # Additional logic can be added here

class BlindAgent(Agent):
    def __init__(self, unique_id, model,occupant):
        super().__init__(unique_id, model)
        self.blindStatus = None
        self.occupant = occupant
        self.preferredblindstatus = occupant.preferredblindstatus
        self.blindAttitude =occupant.blindAttitude 
        self.blindPercievedNorm = occupant.blindPercievedNorm
        self.blindPercievedBehavioralControl =occupant.blindPercievedBehavioralControl
        self.visualSatisfaction = None

    def update_state(self, environmental_data):
        if 'Blind' in environmental_data:
            self.blindStatus = environmental_data['Blind']
            print(f"Preferred blind status: {self.preferredblindstatus}")
            print(f"New blind status: {self.blindStatus}")

    def calculate_blind_intention(self,blindAttitude, blindPercievedNorm, blindPercievedBehavioralControl):
        blind_intention = (blindAttitude + blindPercievedNorm + blindPercievedBehavioralControl) / 3
        return blind_intention
    def adjust_blind_status(self):
        print(f"blindstatus: {self.blindStatus}, Preferred blindstatus: {self.preferredblindstatus}")
        if self.blindStatus != self.preferredblindstatus:
            self.blindStatus= self.preferredblindstatus
        print(f"blindstatus: {self.blindStatus}, Preferred blindstatus: {self.preferredblindstatus}")
    # def adjust_blind_status(self, blindIntention, visualSatisfaction):
    #     # if blindIntention >= 4:
    #     #     if self.blindStatus == 'closed' and visualSatisfaction == 'Dim_Light_With_No_View':
    #     #         self.blindStatus = 'opened'
    #     #     elif self.blindStatus == 'opened' and visualSatisfaction == 'Bright_Light_With_View':
    #     #         self.blindStatus = 'tilted'
    #     #     elif self.blindStatus == 'tilted' and visualSatisfaction == 'Bright_Light_With_View':
    #     #         self.blindStatus = 'closed'
    #     # else:
    #     #     if self.blindStatus == 'closed':
    #     #         self.blindStatus = 'closed'
    #     #     elif self.blindStatus == 'opened':
    #     #         self.blindStatus = 'opened'
    #     #     # Note: You may want to handle the 'tilted' case explicitly here if needed

    #     return self.blindStatus
    
    # def update_state(self, environmental_data):
    #     if 'Blind' in environmental_data:
    #         self.blindStatus = environmental_data['Blind']
        # self.calculate_blind_intention(self)
        # self.adjust_blind_status(self)
        # # Update logic for WindowAgent based on environmental data
        # Replace with actual update logic
    def get_blind_status(self):
        return self.blindStatus
    
class ViewMonitor(Agent):

    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.view = None

    def assess_view(self, blindStatus):
        if blindStatus == 'closed':
            self.view = 'No_View'
        else :
            self.view = 'View'
        return self.view

# class VisualEnvironmentManager(Agent):
#     def __init__(self, unique_id, model,blind,light):
#         super().__init__(unique_id, model)
#         light = next(agent for agent in self.model.schedule.agents if isinstance(agent, LightAgent))
#         blind = next(agent for agent in self.model.schedule.agents if isinstance(agent, BlindAgent))
#         self.visualSatisfaction = None
#         self.light= light
#         # self.lights = light.light
#         self.blind = blind
#         # self.blindstatus = blind.blindStatus 
#     def assess_visual_satisfaction(self, blindStatus, light):
#         if blindStatus == 'closed' and light <= 50:
#             self.visualSatisfaction = 'Dim_Light_With_No_View'
#             # rectangle.setFillColor('black')
#         elif blindStatus in ['opened', 'tilted'] and light <= 50:
#             self.visualSatisfaction = 'Dim_Light_With_View'
#             # rectangle.setFillColor('black')
#         elif blindStatus == 'tilted' and 50 <= light <= 100:
#             self.visualSatisfaction = 'Sufficient_Light_With_View'
#             # rectangle.setFillColor('yellow')
#         elif blindStatus == 'opened' and 50 <= light <= 100:
#             self.visualSatisfaction = 'Sufficient_Light_With_View'
#             # rectangle.setFillColor('yellow')

#         return self.visualSatisfaction

class AgentAdjuster:
    def __init__(self, model):
        self.model = model

    def adjust_agents(self):
        all_agents_at_preferred_state = True
        for agent in self.model.schedule.agents:
            if isinstance(agent, LightAgent):
                agent.adjust_light()
                if agent.light != agent.preferredlight:
                    all_agents_at_preferred_state = False

            elif isinstance(agent, TemperatureController):
                agent.adjust_temperatue()
                if agent.Temperature != agent.preferredTemperature:
                    all_agents_at_preferred_state = False

            elif isinstance(agent, AirQualityManager):
                agent.adjust_air_quality()
                if agent.airQuality != agent.preferredAirQuality:
                    all_agents_at_preferred_state = False

            elif isinstance(agent, AcousticsManager):
                agent.adjust_acoustics()
                if agent.acoustics != agent.preferredAcoustics:
                    all_agents_at_preferred_state = False

            elif isinstance(agent, WindowAgent):
                agent.adjust_window_status()
                if agent.windowStatus != agent.preferredwindowstatus:
                    all_agents_at_preferred_state = False

            elif isinstance(agent, BlindAgent):
                agent.adjust_blind_status()
                if agent.blindStatus != agent.preferredblindstatus:
                    all_agents_at_preferred_state = False

        return all_agents_at_preferred_state

class RoomModel(Model):
    def __init__(self, width, height, day_night_cycle):
        self.num_agents =  7 # One for occupant, one for light
        self.grid = SingleGrid(width, height, True)
        self.day_night_cycle = day_night_cycle
        self.current_step = 0
        self.schedule = RandomActivation(self)
        self.environment_data = pd.read_csv(r'/Users/shaikmohammadshaid/Documents/projects/updated_dataset.csv')
        self.environment_data_index = 0  # To keep track of the current row

        # Create the occupant agent
        occupant = OccupantAgent(0, self)
        x, y = 3, 3  # Replace with your desired coordinates
        self.grid.place_agent(occupant, (x, y))
        self.schedule.add(occupant)
        self.occupant = occupant  # Store reference to the occupant

        # Create the air conditioner agent
        temperature = TemperatureController(4, self, occupant)
        self.temperature_position = (1, 5)  # Position where the air conditioner is placed
        self.grid.place_agent(temperature, self.temperature_position)
        self.schedule.add(temperature)
        self.temperature = temperature  # Store reference to the air conditioner

        air_quality = AirQualityManager(1, self, occupant)
        self.air_quality_position = (3, 5)
        self.grid.place_agent(air_quality, self.air_quality_position)
        self.schedule.add(air_quality)
        self.air_quality = air_quality

        acoustic = AcousticsManager(2, self, occupant)
        self.acoustic_position = (5, 5)  # Position where the window control manager is placed
        self.grid.place_agent(acoustic, self.acoustic_position)
        self.schedule.add(acoustic)
        self.acoustic = acoustic  # Store reference to the window control manager

        light = LightAgent(3, self, occupant)
        self.light_position = (7, 5)  # Choose appropriate position
        self.grid.place_agent(light, self.light_position)
        self.schedule.add(light)
        self.light = light  # Store reference to the light agent

        window = WindowAgent(5, self, occupant)
        self.window_position = (5, 3)  # Choose appropriate position
        self.grid.place_agent(window, self.window_position)
        self.schedule.add(window)
        self.windowStatus = window

        blind = BlindAgent(6, self, occupant)
        self.blind_position = (7, 3)  # Choose appropriate position
        self.grid.place_agent(blind, self.blind_position)
        self.schedule.add(blind)
        self.blindstatus = blind
        
        # visual = VisualEnvironmentManager(5, self,blind,height)
        # self.visual_position = (7, 5)  # Choose appropriate position
        # self.grid.place_agent(visual, self.visual_position)
        # self.schedule.add(visual)
        # self.visualSatisfaction = visual

        self.agent_adjuster = AgentAdjuster(self)  # Initialize the AgentAdjuster

    def get_environmental_data(self):
        if self.environment_data_index < len(self.environment_data):
            row = self.environment_data.iloc[self.environment_data_index]
            self.environment_data_index += 1  # Move to the next row for the next step
            return row.to_dict()
        else:
            return None

    def get_data(self):
        data = {
            "temperature": self.temperature.Temperature,
            "light": self.light.light,
            "airQuality": self.air_quality.airQuality,
            "Acoustics": self.acoustic.acoustics,
            "Window": self.window.windowStatus,
            "Blind": self.blind.blindStatus,
        }
        return data

    def step(self):
        print("Step function called, Current Step:", self.current_step)
        environmental_data = self.get_environmental_data()

        if environmental_data:
            for agent in self.schedule.agents:
                if hasattr(agent, 'update_state'):
                    agent.update_state(environmental_data)

            max_iterations = 1000
            iteration = 0

            while iteration < max_iterations:
                iteration += 1

                all_agents_at_preferred_state = self.agent_adjuster.adjust_agents()

                if all_agents_at_preferred_state:
                    break

                self.schedule.step()
                self.current_step += 1

            if iteration >= max_iterations:
                print("Reached maximum iterations in while loop. Exiting to avoid infinite loop.")

            for agent in self.schedule.agents:
                if hasattr(agent, 'update_status'):
                    agent.update_status(environmental_data)

            if all_agents_at_preferred_state:
                self.schedule.step()
                self.current_step = int(environmental_data['Time'])

def agent_portrayal(agent):
    portrayal = {"Shape": "circle", "Filled": "true", "r": 0.5, "Layer": 0}
    if isinstance(agent, OccupantAgent):
        portrayal["Color"] = "blue"

    elif isinstance(agent, LightAgent):
        # Corrected attribute name to 'light'
        if agent.light == agent.preferredlight:  
            portrayal["Color"] = "green"
        #elif 60 <= agent.light < agent.preferredlight:
         #   portrayal["Color"] = "orange"  
        else:
            portrayal["Color"] = "black" 
    elif isinstance(agent, AirQualityManager):
        # portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5,"h": 0.5, "Layer": 0}
        if agent.airQuality == agent.preferredAirQuality:
            portrayal["Color"] = "green"  
        #elif 380 < agent.airQuality > agent.preferredAirQuality:
         #   portrayal["Color"] = "blue"   
        else:
            portrayal["Color"] = "gray" 
    elif isinstance(agent, AcousticsManager):
        # portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5,"h": 0.5, "Layer": 0}
        if agent.acoustics == agent.preferredAcoustics:
            portrayal["Color"] = "green"  
        else :
            portrayal["Color"] = "gray" 
    

    elif isinstance(agent, TemperatureController):
        if agent.Temperature == agent.preferredTemperature:
             portrayal["Color"] = "green"  
        elif agent.Temperature > agent.Temperature:
            portrayal["Color"] = "red"
        elif agent.Temperature < agent.Temperature:
            portrayal["color"] = "blue"

    elif isinstance(agent, WindowAgent):
        portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5,"h": 0.5, "Layer": 0}
        if agent.windowStatus == "Close":
             portrayal["Color"] = "black"  
        else:
            portrayal["Color"] = "gray"
    
    elif isinstance(agent, BlindAgent):
        portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5,"h": 0.5, "Layer": 0}
        if agent.blindStatus == "Close":
             portrayal["Color"] = "black"  
        else:
            portrayal["Color"] = "gray"

    # elif isinstance(agent, VisualEnvironmentManager):
    #     portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5,"h": 0.5, "Layer": 0}
    # if agent.visualSatisfaction =='Dim_Light_With_No_View':
    #     portrayal["Color"] = "black"
    # elif agent.visualSatisfaction == 'Dim_Light_With_View':
    #     portrayal["Color"] = "gray"
    # elif agent.visualSatisfaction == 'Dim_Light_With_View':
    #     portrayal["Color"] = "gray"
    # elif agent.visualSatisfaction == 'Sufficient_Light_With_View':
    #     portrayal["Color"] = "yellow"
    # elif agent.visualSatisfaction == 'Sufficient_Light_With_View':
    #     portrayal["Color"] = "yellow"
    return portrayal
        # return blind_agent_portrayal(agent)
    return portrayal

grid = CanvasGrid(agent_portrayal, 10, 10, 500, 500)
day_night_cycle = [True, False, True, False]  # Extend this based on your simulation needs
server = ModularServer(RoomModel, [grid], "Room Model", {"width": 12, "height": 12 ,"day_night_cycle": day_night_cycle })
server.launch(port=5002)  # Specify the port as an argument here 
#server.stop(port=5507)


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
#     agent_portrayal = launch_simulation  # Replace with your actual agent portrayal function
#     launch_simulation(agent_portrayal, 10, 10, 500, 500, 12, 12, 5002)
