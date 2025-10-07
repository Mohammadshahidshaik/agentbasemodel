from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import SingleGrid
from mesa.visualization.modules import CanvasGrid
from mesa.visualization.ModularVisualization import ModularServer
import pandas as pd
import openstudio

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
        self.preferredVisualSatisfaction = "Sufficient_Light_With_View"
        self.temperature = 0
        self.light = 0
        self.airQuality = 0
        self.acoustics = 0
        self.windowStatus = "closed"
        self.blindStatus = "closed"
        self.thermalSatisfaction = "Thermally_Satisfied"
        self.visualSatisfaction = "Sufficient_Light_With_View"
        self.airQualitySatisfaction = "Air_Quality_Satisfied"
        self.blindIntention =0
        self.ieqpriority = "Thermal_Comfort"
        self.airConditionStatus = "Off"
        self.artificialLightStatus = "off"
        self.name = f"{agent_type.capitalize()} {unique_id}"
        # if agent_type == "occupant":
        #     self.preferredVisualSatisfaction = "Sufficient_Light_With_View"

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
            self.artificialLightStatus = "on" if self.light != self.preferredLight else "off"
            # print(f"Preferred light: {self.preferredLight}")
            # print(f"New light: {self.light}")
        if 'Temperature' in environmental_data:
            self.temperature = environmental_data['Temperature']
            # print(f"New Temperature: {self.temperature}")
            # print(f"Preferred Temperature: {self.preferredTemperature}")
        if 'Air Quality' in environmental_data:
            self.airQuality = int(environmental_data['Air Quality'])
            # print(f"New air quality: {self.airQuality}")
            # print(f"Preferred air quality: {self.preferredAirQuality}")
        if 'Acoustics' in environmental_data:
            self.acoustics = int(environmental_data['Acoustics'])
        if 'skyCondition' in environmental_data:
            self.skyCondition = str(environmental_data['skyCondition'])
        if 'season' in environmental_data:
            self.season = str(environmental_data['season'])
        if 'windCondition' in environmental_data:
            self.windCondition = str(environmental_data['windCondition'])
            # print(f"New acoustics: {self.acoustics}")
            # print(f"Preferred acoustics: {self.preferredAcoustics}")
        # if 'Window' in environmental_data:
        #     self.windowStatus = environmental_data['Window']
        #     # print(f"Preferred window status: {self.preferredWindowStatus}")
        #     # print(f"New window status: {self.windowStatus}")
        # if 'Blind' in environmental_data:
        #     self.blindStatus = environmental_data['Blind']
        #     # print(f"Preferred blind status: {self.preferredBlindStatus}")
            # print(f"New blind status: {self.blindStatus}")

    def adjust_light(self):
        if self.agent_type == "light" and self.preferredLight is not None:
            print(f"light: {self.light}, Preferred light: {self.preferredLight}")
            while self.light != self.preferredLight:
                if self.light < self.preferredLight:
                    self.light += 1  # Increment light
                    return self.light
                elif self.light > self.preferredLight:
                    self.light -= 1  # Decrement light
                    return self.light
            print(f"Current light: {self.light}, Preferred light: {self.preferredLight}")

    def check_thermal_satisfaction(self):
        if self.agent_type == "temperature" and self.preferredTemperature is not None:
            print(f"Temperature: {self.temperature}, Preferred Temperature: {self.preferredTemperature}")
            if self.temperature == self.preferredTemperature:
                self.thermalSatisfaction = "Thermally_Satisfied"
            elif self.temperature < self.preferredTemperature:
                self.thermalSatisfaction = "Thermally_Cold"  # Increment temperature by 1
            elif self.temperature > self.preferredTemperature:
                self.thermalSatisfaction = "Thermally_Hot"  # Decrement temperature by 1
            print(f"Current Temperature: {self.temperature}, Preferred Temperature: {self.preferredTemperature}")

    def check_light(self):
        if not hasattr(self, 'skyCondition'):
            self.skyCondition = None
        if (self.blindStatus == "closed"):
            self.light= 10
        if (self.blindStatus == "tilted" and self.skyCondition == "Cloudy" ):
            self.light= self.light /2
        if (self.blindStatus == "tilted" and self.skyCondition == "Sunny" ):
            self.light= self.light /2

        if (self.blindStatus == "opened" and self.skyCondition == "Cloudy" ):
            self.light= self.light
    
        if (self.blindStatus == "opened" and self.skyCondition == "Sunny" ):
            self.light= self.light
    
        if (self.artificialLightStatus == "on"):
            self.light = self.preferredLight
        # print(f"light: {self.light}")
        return self.light

    def check_temperature(self):
        self.adjust_window_status()
        self.adjust_blind_status()
        self.AcDecisionMaking()
        if (self.windowStatus == "Closed" and self.blindStatus == "Closed"):
            self.temperature = self.temperature
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Closed" and self.season == "Winter"):
            self.temperature = self.temperature
            self.airConditionStatus = "Off"

        if (self.windowStatus == "Opened" and self.blindStatus == "Closed" and self.season == "Summer"):
            self.temperature = self.temperature + 5
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Cloudy" and 
        self.season == "Winter"):
            self.temperature = self.temperature -5
            self.airConditionStatus = "Off"

        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Sunny" and 
    self.season == "Winter"):
            self.temperature = self.temperature - 3
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Cloudy" and 
    self.season == "Summer" and self.windCondition == "Not_Windy"):
            self.temperature = self.temperature+3
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Sunny" and 
    self.season == "Summer" and self.windCondition == "Not_Windy"):
            self.temperature = self.temperature+5
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Cloudy" and 
        self.season == "Summer" and self.windCondition == "Windy"):
            self.temperature = self.temperature+2
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Opened" and self.blindStatus == "Opened" and self.skyCondition == "Sunny" and 
    self.season == "Summer" and self.windCondition == "Windy"):
            self.temperature = self.temperature+3
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Closed" and self.blindStatus == "Opened" and self.skyCondition == "Cloudy"):
            self.temperature = self.temperature
            self.airConditionStatus = "Off"
    
        if (self.windowStatus == "Closed" and self.blindStatus == "Opened" and self.skyCondition == "Sunny"):
            self.temperature = self.temperature+2
            self.airConditionStatus = "Off"
    
    
        if (self.airConditionStatus == "On"):

            self.temperature = self.preferredTemperature;

    def check_air_quality(self):
        if self.agent_type == "air_quality" and self.preferredAirQuality is not None:
            print(f"air quality: {self.airQuality}, Preferred air quality: {self.preferredAirQuality}")
            # while self.airQuality != self.preferredAirQuality:
                # if self.airQuality > self.preferredAirQuality:
                #     self.windowStatus = 'Opened'
                #     self.airQuality -= 1  # Example decrement
                # elif self.airQuality < self.preferredAirQuality:
                #     self.windowStatus = 'Closed'
                #     self.airQuality += 1  # Example increment
            if (self.airQuality <= 35):
                self.airQualitySatisfaction = "Air_Quality_Satisfied"
            if (self.airQuality > 35):
                self.airQualitySatisfaction = "Air_Quality_Dissatisfied"
            print(f"Current air quality: {self.airQuality}, Preferred air quality: {self.preferredAirQuality}")
            return self.airQualitySatisfaction
        
    def adjust_acoustics(self):
        if self.agent_type == "acoustics" and self.preferredAcoustics is not None:
            print(f"Acoustics: {self.acoustics}, Preferred Acoustics: {self.preferredAcoustics}")
            max_iterations = 1000  # Limit the number of iterations
            iteration = 0
            while self.acoustics != self.preferredAcoustics and iteration < max_iterations:
                self.acoustics = self.preferredAcoustics
            #     if self.acoustics > self.preferredAcoustics:
            #         self.windowStatus = 'Closed'
            #         self.acoustics -= 1  # Example decrement
            #     elif self.acoustics < self.preferredAcoustics:
            #         self.windowStatus = 'Opened'
            #         self.acoustics += 1  # Example increment
            #     iteration += 1
            #     print(f"Iteration {iteration}: Acoustics = {self.acoustics}")
            # if iteration >= max_iterations:
            #     print("Reached maximum iterations. Exiting loop to avoid infinite run.")
            print(f"Current Acoustics: {self.acoustics}, Preferred Acoustics: {self.preferredAcoustics}")

    def adjust_window_status(self):
        self.calculate_windowIntention()
        # print(f"window intention: {self.windowIntention}")
        if self.agent_type == "window" and self.preferredWindowStatus is not None:
            print(f"window status: {self.windowStatus}, Preferred window status: {self.preferredWindowStatus}")
            # if self.windowStatus != self.preferredWindowStatus:
            #     self.windowStatus = self.preferredWindowStatus
            if (self.windowIntention >= 4 and self.windowStatus == "Closed"):
                self.windowStatus = "Open"

            if (self.windowIntention < 4 and self.windowStatus == "Closed"):
                self.windowStatus = "Close"
            print(f"window status: {self.windowStatus}, Preferred window status: {self.preferredWindowStatus}")
            return self.windowStatus
        
    def calculate_windowIntention(self):
        self.windowIntention = (self.windowAttitude + self.windowPercievedNorm + self.windowPercievedBehavioralControl) / 3
        return self.windowIntention

    def adjust_blind_status(self):
        self.calculate_blindIntention()
        # print(f"blind intention: {self.blindIntention}")
        # if self.agent_type == "blind" and self.preferredBlindStatus is not None:
        #     print(f"blind status: {self.blindStatus}, Preferred blind status: {self.preferredBlindStatus}")
            # if self.blindStatus != self.preferredBlindStatus:
            #     self.blindStatus = self.preferredBlindStatus
            
            
        if (self.blindIntention >= 4 and self.blindStatus == "closed" and 
    self.visualSatisfaction == "Dim_Light_With_No_View"):
            self.blindStatus = "opened"

        if (self.blindIntention >= 4 and self.blindStatus == "opened" and
    self.visualSatisfaction == "Bright_Light_With_View"):
            self.blindStatus = "tilted"

        if (self.blindIntention >= 4 and self.blindStatus == "closed" and
    self.visualSatisfaction == "Dim_Light_With_No_View"):
            self.blindStatus = "tilted"

        if (self.blindIntention >= 4 and self.blindStatus == "tilted" and
    self.visualSatisfaction == "Bright_Light_With_View"):
            self.blindStatus = "closed"

        if (self.blindIntention < 4 and self.blindStatus == "closed"):
            self.blindStatus = "closed"

        if (self.blindIntention < 4 and self.blindStatus == "opened"):

            self.blindStatus = "opened"
        # print(f"blind status: {self.blindStatus}, Preferred blind status: {self.preferredBlindStatus}")
        return self.blindStatus

    def calculate_blindIntention(self):
        self.blindIntention = (self.blindAttitude + self.blindPercievedNorm + self.blindPercievedBehavioralControl) / 3
        return self.blindIntention

    def check_blind_status(self):
        if self.blindStatus != "Close":
            self.view = "View"
        else:
            self.view = "No_View"

    def check_ieq_priority(self):
        if (self.thermalSatisfaction == "Thermally_Satisfied" and self.ieqpriority == "Thermal_Comfort"):
            self.ieqprioritycondition = True
        if (self.thermalSatisfaction == "Thermally_Hot" and self.ieqpriority == "Thermal_Comfort"):
            self.ieqprioritycondition = True
        if (self.thermalSatisfaction == "Thermally_Cold" and self.ieqpriority == "Thermal_Comfort"):
            self.ieqprioritycondition = True
        if (self.visualSatisfaction == "Bright_Light_With_View" and self.ieqpriority == "Visual_Comfort"):
            self.ieqprioritycondition = True
        if (self.visualSatisfaction == "Dim_Light_With_View" and self.ieqpriority == "Visual_Comfort"):
            self.ieqprioritycondition = True
        if (self.visualSatisfaction == "Dim_Light_With_No_View" and self.ieqpriority == "Visual_Comfort"):
            self.ieqprioritycondition = True
        if (self.acousticalSatisfaction == "Acoustically_Dissatisfied" and self.ieqpriority == "Acoustical_Comfort"):
            self.ieqprioritycondition = True
        if (self.airQualitySatisfaction == "Air_Quality_Dissatisfied" and self.ieqpriority == "AirQuality_Comfort"):
            self.ieqprioritycondition = True

    def thermal_dissatisfaction(self):
        if (self.ieqpriority == "Thermal_Comfort" and
                self.thermalSatisfaction == "Thermally_Cold" and
                self.windowStatus == "Opened"):
            if (self.thermalSatisfaction == "Thermally_Hot" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.windowStatus == "Closed" and
                    self.beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
                    self.windowIntention >= 4):
                self.windowStatus = "Opened"
            if (self.thermalSatisfaction == "Thermally_Cold" and self.ieqpriority == "Thermal_Comfort" and
                    self.windowStatus == "Opened" and
                    self.beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
                    self.windowIntention >= 4):
                self.windowStatus = "Closed"
        if (self.ieqpriority == "Thermal_Comfort" and
                self.thermalSatisfaction == "Thermally_Cold" and
                self.windowStatus == "Closed" and
                self.blindStatus == "closed" and
                self.skyCondition == "Sunny"):
            if (self.thermalSatisfaction == "Thermally_Hot" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.blindStatus == "opened" and
                    self.beliefTowardsAdjustingBlind_Temperature == "Improve_Temperature" and
                    self.blindIntention >= 4):
                self.blindStatus = "closed"
            if (self.thermalSatisfaction == "Thermally_Cold" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.blindStatus == "closed" and
                    self.beliefTowardsAdjustingBlind_Temperature == "Improve_Temperature" and
                    self.blindIntention >= 4):
                self.blindStatus = "opened"
            if (self.thermalSatisfaction == "Thermally_Satisfied" and
                    self.visualSatisfaction == "Dim_Light_With_No_View" and
                    self.ieqpriority != "Visual_Comfort" and
                    self.blindStatus == "closed" and
                    self.skyCondition == "Cloudy" and
                    self.beliefTowardsAdjustingBlind_Light == "Improve_Light" and
                    self.blindIntention >= 4):
                self.blindStatus = "opened"
            else:
                self.blindStatus = self.blindStatus
        if (self.ieqpriority == "Thermal_Comfort" and
                self.thermalSatisfaction == "Thermally_Hot" and
                self.windowStatus == "Closed"):
            if (self.thermalSatisfaction == "Thermally_Hot" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.windowStatus == "Closed" and
                    self.beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
                    self.windowIntention >= 4):
                self.windowStatus = "Opened"
            if (self.thermalSatisfaction == "Thermally_Cold" and self.ieqpriority == "Thermal_Comfort" and
                    self.windowStatus == "Opened" and
                    self.beliefTowardsOperatingWindow_Temperature == "Improve_Temperature" and
                    self.windowIntention >= 4):
                self.windowStatus = "Closed"
        if (self.ieqpriority == "Thermal_Comfort" and
                self.thermalSatisfaction == "Thermally_Hot" and
                self.windowStatus == "Closed" and
                self.blindStatus == "opened" and
                self.skyCondition == "Sunny"):
            if (self.thermalSatisfaction == "Thermally_Hot" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.blindStatus == "opened" and
                    self.beliefTowardsAdjustingBlind_Temperature == "Improve_Temperature" and
                    self.blindIntention >= 4):
                self.blindStatus = "closed"
            if (self.thermalSatisfaction == "Thermally_Cold" and
                    self.ieqpriority == "Thermal_Comfort" and
                    self.blindStatus == "closed" and
                    self.beliefTowardsAdjustingBlind_Temperature == "Improve_Temperature" and
                    self.blindIntention >= 4):
                self.blindStatus = "opened"
            if (self.thermalSatisfaction == "Thermally_Satisfied" and
                    self.visualSatisfaction == "Dim_Light_With_No_View" and
                    self.ieqpriority != "Visual_Comfort" and
                    self.blindStatus == "closed" and
                    self.skyCondition == "Cloudy" and
                    self.beliefTowardsAdjustingBlind_Light == "Improve_Light" and
                    self.blindIntention >= 4):
                self.blindStatus = "opened"
            else:
                self.blindStatus = self.blindStatus

    def visual_satisfaction(self):
        self.adjust_blind_status()
        if self.blindStatus == "closed" and self.light == self.preferredLight:
            self.visualSatisfaction = "Sufficient_Light_With_View"

        if (self.blindStatus == "closed" and self.light <= 50):
            self.visualSatisfaction = "Dim_Light_With_No_View"

        if (self.blindStatus == "opened" and self.light <= 50):
            self.visualSatisfaction = "Dim_Light_With_View"

        if (self.blindStatus == "tilted" and self.light <= 50):
            self.visualSatisfaction = "Dim_Light_With_View"

        if (self.blindStatus == "tilted" and self.light >= 50 & self.light <= 100):
            self.visualSatisfaction = "Sufficient_Light_With_View"

        if (self.blindStatus == "opened" and self.light >= 50 & self.light <= 100):
            self.visualSatisfaction = "Sufficient_Light_With_View"

        return self.visualSatisfaction

    def visual_dissatisfaction(self):
        if (self.visualSatisfaction == "Bright_Light_With_View" and self.blindStatus == "opened"):
            self.blindStatus = "closed"
            # self.visualSatisfaction = "Bright_Light_With_View"
        if (self.visualSatisfaction == "Dim_Light_With_No_View" and self.blindStatus == "closed"):
            self.blindStatus = "opened"
            # self.visualSatisfaction = "Dim_Light_With_No_View"

    def AcDecisionMaking(self):
        if (self.temperature != self.preferredTemperature):

            self.airConditionStatus = "On"
            self.windowStatus = "Closed"
            self.temperature = self.preferredTemperature
            self.thermalSatisfaction = "Thermally_Satisfied"
            # print(f"temeprature : {self.temperature}")

        if (self.airConditionStatus == "off"):
            self.check_temperature()
        return self.temperature

    def IEQ_conditiions1(self):
        self.check_thermal_satisfaction()
        self.visual_satisfaction()
        self.adjust_acoustics()
        self.adjust_light()
        if self.thermalSatisfaction != "Thermally_Satisfied":
            print(f"thermal not satisfied")
            self.thermal_dissatisfaction()
            self.check_thermal_satisfaction()
            self.visual_satisfaction()
            self.adjust_light()
        else:
            print("thermal satisfied")
        if self.airQualitySatisfaction != "Air_Quality_Satisfied":
            print("air quality not satisfied")
            self.thermal_dissatisfaction()
            self.check_thermal_satisfaction()
            self.visual_satisfaction()
            self.adjust_light()
        if self.visualSatisfaction == "Sufficient_Light_With_View":
            print("visual not satisfied")
            self.ALdecisionMaking()
            self.thermal_dissatisfaction()
            self.check_thermal_satisfaction()
            self.visual_satisfaction()
            self.adjust_light()
        if self.acoustics != self.preferredAcoustics:
            print("acousariion not satisfied ")
            self.thermal_dissatisfaction()
            self.check_thermal_satisfaction()
            self.visual_satisfaction()
            self.adjust_light()
        else:
            print("accousation staisfied")

    def ALdecisionMaking(self):
        if (self.light != self.preferredLight):
            self.artificialLightStatus = "on"
            self.light = self.preferredLight
            self.visualSatisfaction = "Sufficient_Light_With_View"
            print(f"artificialLightStatus: {self.artificialLightStatus}")
            print(f"light : {self.light}")
        else:
            self.artificialLightStatus ="off"
            print(f"artificialLightStatus: {self.artificialLightStatus}")
        return self.light,self.artificialLightStatus
    
class AgentAdjuster:
    def __init__(self, model):
        self.model = model


    def IEQ_conditiions(self):
        all_agents_at_preferred_state = True
        for agent in self.model.schedule.agents:
                    if agent.agent_type == "light":
                        agent.adjust_light()
                        if agent.preferredLight is not None and agent.light != agent.preferredLight:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "temperature":
                        agent.check_thermal_satisfaction()
                        if agent.thermalSatisfaction != "Thermally_Satisfied":
                            all_agents_at_preferred_state = False
                        else:
                            if (self.thermalSatisfaction != "Thermally_Satisfied"):
                                agent.AcDecisionMaking()
                                agent.check_air_quality()
                                agent.adjust_light()
                                agent.check_thermal_satisfaction()
                                agent.adjust_acoustics()
                            
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "air_quality":
                        agent.check_air_quality()
                        if agent.airQualitySatisfaction != "Air_Quality_Satisfied":
                            all_agents_at_preferred_state = False
                        else:
                            agent.check_air_quality()
                            agent.check_light()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "acoustics":
                        agent.adjust_acoustics()
                        if agent.preferredAcoustics is not None and agent.acoustics == agent.preferredAcoustics:
                            all_agents_at_preferred_state = False
                        else:
                            agent.check_air_quality()
                            agent.adjust_light()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "window":
                        agent.adjust_window_status()
                        if agent.preferredWindowStatus is not None and agent.windowStatus == agent.preferredWindowStatus:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "blind":
                        agent.adjust_blind_status()
                        if agent.preferredBlindStatus is not None and agent.blindStatus == agent.preferredBlindStatus:
                            all_agents_at_preferred_state = False
                    elif agent.agent_type == "visual_satisfaction":
                        agent.visual_satisfaction()
                        if agent.visualSatisfaction == "Sufficient_Light_With_View":
                            all_agents_at_preferred_state = False
                        else:
                            agent.visual_dissatisfaction()
                            agent.check_air_quality()
                            agent.adjust_light()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False

        return all_agents_at_preferred_state

class RoomModel(Model):

    def __init__(self, width, height, day_night_cycle):
        self.num_agents = 8  # Occupant, light, temperature, air quality, and acoustics
        self.grid = SingleGrid(width, height, True)
        self.day_night_cycle = day_night_cycle
        self.current_step = 0
        self.schedule = RandomActivation(self)
        self.environment_data = pd.read_csv(r'/Users/shaikmohammadshaid/Documents/projects/updated_Dataset.csv')
        self.environment_data_index = 0  # To keep track of the current row
        #file paths 
        self.osm_path = "openstudio_model.osm"   #dxf  another model 
        self.osw_path = "workflow.osw"
        self.sql_path = "eplusout.sql"


        self.openstudio_model = openstudio.model.Model()
        # Create the occupant agent
        occupant = EnvironmentalAgent(0, self, "occupant")
        x, y = 3, 3  # Replace with your desired coordinates
        self.grid.place_agent(occupant, (x, y))
        self.schedule.add(occupant)
        self.occupant = occupant  # Store reference to the occupant

        # Create the temperature agent
        temperature = EnvironmentalAgent(1, self, "temperature", occupant)
        self.temperature_position = (1, 6)  # Position where the temperature agent is placed
        self.grid.place_agent(temperature, self.temperature_position)
        self.schedule.add(temperature)
        self.temperature = temperature  # Store reference to the temperature agent

        # Create the air quality agent
        air_quality = EnvironmentalAgent(3, self, "air_quality", occupant)
        self.air_quality_position = (2, 5)  # Choose appropriate position
        self.grid.place_agent(air_quality, self.air_quality_position)
        self.schedule.add(air_quality)
        self.air_quality = air_quality  # Store reference to the air quality agent

        # Create the acoustics agent
        acoustics = EnvironmentalAgent(4, self, "acoustics", occupant)
        self.acoustics_position = (3, 5)  # Choose appropriate position
        self.grid.place_agent(acoustics, self.acoustics_position)
        self.schedule.add(acoustics)
        self.acoustics = acoustics  # Store reference to the acoustics agent

        # Create the window agent
        window = EnvironmentalAgent(5, self, "window", occupant)
        self.window_position = (4, 5)  # Choose appropriate position
        self.grid.place_agent(window, self.window_position)
        self.schedule.add(window)
        self.window = window  # Store reference to the window agent

        # Create the blind agent
        blind = EnvironmentalAgent(6, self, "blind", occupant)
        self.blind_position = (5, 5)  # Choose appropriate position
        self.grid.place_agent(blind, self.blind_position)
        self.schedule.add(blind)
        self.blind = blind  # Store reference to the blind agent

        # ac =EnvironmentalAgent(9,self,"airConditionStatus",occupant)
        # self.ac_position = (6,5)
        # self.grid.place_agent(ac, self.ac_position)
        # self.schedule.add(ac)
        # self.airConditionStatus = ac

        # Create the light agent
        artificialLightStatus = EnvironmentalAgent(2, self, "light", occupant)
        self.artificialLightStatus_position = (7, 5)  # Choose appropriate position
        self.grid.place_agent(artificialLightStatus, self.artificialLightStatus_position)
        self.schedule.add(artificialLightStatus)
        self.light = artificialLightStatus  # Store reference to the light agent

        # Create the visual satisfaction agent
        visual_satisfaction = EnvironmentalAgent(7, self, "visual_satisfaction", self.occupant)
        self.visualSatisfaction_position = (8, 5)  # Choose appropriate position
        self.grid.place_agent(visual_satisfaction, self.visualSatisfaction_position)
        self.schedule.add(visual_satisfaction)
        self.visual_satisfaction = visual_satisfaction  # Store reference to the visual satisfaction agent

        self.agent_adjuster = AgentAdjuster(self)

    def get_environmental_data(self):
        if self.environment_data_index < len(self.environment_data):
            row = self.environment_data.iloc[self.environment_data_index]
            self.environment_data_index += 1  # Move to the next row for the next step
            return row.to_dict()
        else:
            return None
    
    def create_openstudio_model(self):
        # Create OpenStudio elements and add them to the model
        space = openstudio.model.Space(self.openstudio_model)
        thermal_zone = openstudio.model.ThermalZone(self.openstudio_model)
        hvac = openstudio.model.AirLoopHVAC(self.openstudio_model)
        hvac.addBranchForZone(thermal_zone)

        # Save the model to an OSM file
        osm_path = openstudio.path("./openstudio_model.osm")
        self.openstudio_model.save(osm_path, True)

    def run_openstudio_simulation(self):
        # Run the OpenStudio simulation and retrieve results
        workflow = openstudio.model.WorkflowJSON(self.openstudio_model)
        workflow.setModel(self.openstudio_model)
        workflow.save(openstudio.path("./workflow.osw"))

        # Run the simulation
        run_manager = openstudio.runmanager.RunManager(True, False, False, 8)
        run_manager.enqueue(workflow)
        run_manager.waitForFinished()

        # Load the simulation results
        sql_file = openstudio.SqlFile(openstudio.path("./eplusout.sql"))
        self.openstudio_model.setSqlFile(sql_file)

        # Process results and update agents
        for agent in self.schedule.agents:
            if agent.agent_type == "temperature":
                query = "SELECT Value FROM ReportVariableData WHERE ReportVariableDataDictionaryIndex=(SELECT ReportVariableDataDictionaryIndex FROM ReportVariableDataDictionary WHERE VariableName='Zone Mean Air Temperature')"
                results = sql_file.execAndReturnFirstDouble(query)
                agent.temperature = results if results.is_initialized() else agent.temperature
            elif agent.agent_type == "light":
                query = "SELECT Value FROM ReportVariableData WHERE ReportVariableDataDictionaryIndex=(SELECT ReportVariableDataDictionaryIndex FROM ReportVariableDataDictionary WHERE VariableName='Zone Lights Electric Power')"
                results = sql_file.execAndReturnFirstDouble(query)
                agent.light = results if results.is_initialized() else agent.light


    def step(self):
        print("Step function called, Current Step:", self.current_step)
        environmental_data = self.get_environmental_data()

        if environmental_data:
            for agent in self.schedule.agents:
                if hasattr(agent, 'update_state'):
                    agent.update_state(environmental_data)
                    
            self.create_openstudio_model()
            self.run_openstudio_simulation()

            all_agents_at_preferred_state = False
            max_iterations = 3  # Set a maximum number of iterations to avoid infinite loops
            iteration = 0

            while not all_agents_at_preferred_state and iteration < max_iterations:
                all_agents_at_preferred_state = True  # comment this if function is used 
                iteration += 1
                # all_agents_at_preferred_state = self.agent_adjuster.IEQ_conditiions()
                for agent in self.schedule.agents:
                    # agent.IEQ_conditiions1()
                    all_agents_at_preferred_state = True
                    # print(f"light:{agent.light},visual_satisfaction:{agent.visualSatisfaction},air quality:{agent.airQuality},accosution:{agent.acoustics}")
                    # print(f"blind status :{agent.blindStatus}, window status :{agent.windowStatus}, air conditionar:{agent.airConditionStatus}")
                    agent.visual_satisfaction()
                    agent.check_air_quality()
                    agent.check_light()
                    agent.check_temperature()
                    agent.check_thermal_satisfaction()
                    agent.adjust_acoustics()
                    # print(f"light:{agent.light},visual_satisfaction:{agent.visualSatisfaction},air quality:{agent.airQuality},accosution:{agent.acoustics}")
                    # print(f"blind status :{agent.blindStatus}, window status :{agent.windowStatus}, air conditionar:{agent.airConditionStatus}")
                    if agent.agent_type == "temperature":
                        agent.check_thermal_satisfaction()
                        if agent.thermalSatisfaction != "Thermally_Satisfied":
                            agent.AcDecisionMaking()
                            agent.check_air_quality()
                            agent.check_light()
                            agent.check_temperature()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                        else:
                            all_agents_at_preferred_state = True

                    elif agent.agent_type == "air_quality":
                        agent.check_air_quality()
                        if agent.airQualitySatisfaction != "Air_Quality_Satisfied":
                            agent.check_air_quality()
                            agent.check_light()
                            agent.check_temperature()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                        else:
                            all_agents_at_preferred_state = True

                    elif agent.agent_type == "acoustics":
                        agent.adjust_acoustics()
                        if agent.preferredAcoustics is not None and agent.acoustics != agent.preferredAcoustics:
                            agent.check_air_quality()
                            agent.check_light()
                            agent.check_temperature()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                        else:
                            all_agents_at_preferred_state = True

                    elif agent.agent_type == "visual_satisfaction":
                        agent.visual_satisfaction()
                        if agent.visualSatisfaction != "Sufficient_Light_With_View":
                            agent.ALdecisionMaking()
                            agent.visual_dissatisfaction()
                            agent.check_air_quality()
                            agent.check_light()
                            agent.check_temperature()
                            agent.check_thermal_satisfaction()
                            agent.adjust_acoustics()
                            all_agents_at_preferred_state = False
                        else:
                            all_agents_at_preferred_state = True

                    # Other agent types can be similarly handled as needed

                    # if agent.agent_type == "light":
                    #     agent.adjust_light()
                    #     if agent.preferredLight is not None and agent.light == agent.preferredLight:
                    #         all_agents_at_preferred_state = False
                    #     else:
                    #         # agent.ALdecisionMaking()
                    #         all_agents_at_preferred_state = False
                    # elif agent.agent_type == "window":
                    #     agent.adjust_window_status()
                    #     if agent.preferredWindowStatus is not None and agent.windowStatus != agent.preferredWindowStatus:
                    #         all_agents_at_preferred_state = False
                    # elif agent.agent_type == "blind":
                    #     agent.adjust_blind_status()
                    #     if agent.preferredBlindStatus is not None and agent.blindStatus != agent.preferredBlindStatus:
                    #         all_agents_at_preferred_state = False
            print(f"temperature: {agent.temperature},light:{agent.light},visual_satisfaction:{agent.visualSatisfaction},air quality:{agent.airQuality},accosution:{agent.acoustics}")
            print(f"blind status :{agent.blindStatus}, window status :{agent.windowStatus}, air conditionar:{agent.airConditionStatus}")
                    
            if iteration >= max_iterations:
                print("Reached maximum iterations in while loop. Exiting to avoid infinite loop.")

        self.schedule.step()
        self.current_step += 1
        print(f"Step function called, Current Step: {self.current_step}")

def agent_portrayal(agent):
    portrayal = {"Shape": "circle", "Filled": "true", "r": 0.5, "Layer": 0}
    if agent.agent_type == "occupant":
        portrayal["Color"] = "blue"
    elif agent.agent_type == "temperature":
        if agent.preferredTemperature is not None and agent.thermalSatisfaction == "Thermally_Satisfied":
            portrayal["Color"] = "green"
        elif agent.thermalSatisfaction == "Thermally_Hot":
            portrayal["Color"] = "gray"
        elif agent.thermalSatisfaction == "Thermally_Cold":
            portrayal["Color"] = "black"
    elif agent.agent_type == "air_quality":
        portrayal["Color"] = "yellow" if agent.airQualitySatisfaction == "Air_Quality_Satisfied" else "brown"
    elif agent.agent_type == "acoustics":
        portrayal["Color"] = "purple" if agent.acoustics == agent.preferredAcoustics else "orange"
    elif agent.agent_type == "window":
        portrayal = {"Shape": "rect", "Filled": "true", "w": 0.5, "h": 0.5, "Layer": 0}
        portrayal["Color"] = "black" if agent.windowStatus == "Open" else "gray"
    elif agent.agent_type == "blind":
        if agent.blindStatus == "opened":
            portrayal["Color"] = "yellow" 
        elif  agent.blindStatus =="Closed":
            portrayal["Color"] = "black"
        else:
            portrayal["Color"] = "gray" 
    elif agent.agent_type == "light":
        portrayal["Color"] = "green" if agent.artificialLightStatus == "on" else "black"
    elif agent.agent_type == "visual_satisfaction":
        portrayal["Color"] = "pink" if agent.visualSatisfaction == "Sufficient_Light_With_View" else "black"
    elif agent.agent_type == "ac":
        portrayal["Color"] = "green" if agent.airConditionStatus == "on" else "black"
    portrayal["text"] = agent.name
    portrayal["text_color"] = "white"
    return portrayal

def main():
    # Parameters for the grid
    width, height = 10, 10
    day_night_cycle = 24  # Example value

    # Create the model
    model = RoomModel(width, height, day_night_cycle)

    # Define the portrayal method and the canvas grid
    grid = CanvasGrid(agent_portrayal, width, height, 500, 500)

    # Create the server for visualization
    server = ModularServer(
        RoomModel,
        [grid],
        "Room Model",
        {"width": width, "height": height, "day_night_cycle": day_night_cycle}
    )

    # Launch the server
    server.port = 8521  # Set the port number to something unused
    server.launch()

if __name__ == "__main__":
    main()

