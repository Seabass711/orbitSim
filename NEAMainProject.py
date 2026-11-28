import pygame as pg
from pygame.locals import *
from sys import exit
import random
import planetClasses
import uiClasses
import wireframe
import numpy as np

pg.init()

screenWidth = 1400
screenHeight = 800

clock = pg.time.Clock()

#print(pg.font.get_fonts())

ROTATESENSITIVITY = 100
MOVEMENTSENSITIVITY=100
PI = np.pi
viewMode = 'Rotate'

preset = 'Blank'

class masterRenderer():
    def __init__(self, width, height, startUI, uiHandler, planetHandler):
        self.screen = pg.display.set_mode((width, height))
        pg.display.set_caption('Orbit Simulator')
        self.currentUI = startUI
        self.prevUI = 'None'
        self.uiHandler = uiHandler
        self.planetHandler = planetHandler
        self.pitch, self.roll, self.yaw = (0,0,0)
        self.targetPitch, self.targetRoll, self.targetYaw = (0,0,0)
        self.snapping = False
        self.smoothFactor = 3
        self.timeScalar = 0.855
        self.focus = [0,0,0]
        self.date = [1,1,2000]
        self.focusList = ['Free', 'Centre']
        self.focusMode = 'Free'
        self.focusPointer = 0
        self.zoom = 400
        self.FPS = 240
        startUI.show()
    def render(self): #renders the visible UIs, as well as the planets or wireframes given the correct scene.
        self.screen.fill((0,0,0))
        if self.currentUI.name == 'Sim':
            self.matchFocus()
            self.updateFocus()
            if paused:
                self.planetHandler.renderAll(self.focus, self.pitch, self.roll, self.yaw, self.zoom, camOffset)
            else:
                self.planetHandler.frameProcess(self.FPS/timeFactor, self.focus, self.pitch, self.roll, self.yaw, self.zoom, camOffset)
                self.date = incrementDate(self.date, timeFactor/self.FPS * self.timeScalar)
                dateDisplay.text = getDisplayDate(self.date)
            if self.snapping:
                self.smooth()
            pg.draw.aacircle(self.screen, (255,255,255), np.add((550, 400, 0), camOffset)[:2], 3)
        if self.currentUI.name == 'Main Menu':
            pass
        self.uiHandler.render()
        pg.display.flip()
    def flipMenus(self, menu1, menu2):
        for ui in self.uiHandler.UIs:
            if ui.name == menu1:
                ui.hide()
                self.prevUI = ui
            if ui.name == menu2:
                ui.show()
                self.currentUI = ui
    def snap(self, pitch, roll, yaw):
        self.pitch, self.roll, self.yaw = (pitch, roll, yaw)
    def smoothSnap(self, targetPitch, targetRoll, targetYaw):
        self.targetPitch, self.targetRoll, self.targetYaw = (targetPitch, targetRoll, targetYaw)
        self.snapping = True
    def smooth(self):
        pitchD, rollD, yawD = self.targetPitch-self.pitch, self.targetRoll-self.roll, self.targetYaw - self.yaw
        self.snap(self.pitch + pitchD/self.smoothFactor, self.roll + rollD/self.smoothFactor, self.yaw + yawD/self.smoothFactor)
        if np.linalg.norm([pitchD, rollD, yawD]) < 0.05:
            self.snap(self.targetPitch, self.targetRoll, self.targetYaw)
            self.snapping = False
    def deleteSelected(self):
        self.planetHandler.deleteSelected()
    def inspectSelected(self):
        selected = self.planetHandler.returnSelected()
        if selected != False:
            self.flipMenus('Sim', 'Inspector')
            self.uiHandler.updateInspectionUI(selected)
        else:
            print('no planet selected.')
    def handleInput(self, input):
        self.uiHandler.handleInput(input)
    def selectRecent(self):
        self.planetHandler.selectRecent()
    def deselectAll(self):
        self.planetHandler.deselectAll()
    def cycleFocus(self, increment):
        self.focusPointer =(self.focusPointer + increment)%len(self.focusList)
        self.focusMode = self.focusList[self.focusPointer]
        self.currentUI.elements[6].text = self.focusMode
        self.currentUI.elements[6].size = round(30 * (0.95)**-4 * 0.95**len(self.focusMode))
        if self.focusMode not in ['Free, Centre']:
            bodyRadius = self.getBodyRadius(self.focusMode)
            if bodyRadius != 0:
                self.zoom = 20*bodyRadius
    def updateFocus(self):
        if self.focusMode == 'Centre':
            self.focus = self.getCentreOfMass()
        elif self.focusMode == 'Free':
            pass
        else:
            self.focus = self.getBodyPosition(self.focusMode)
    def matchFocus(self):
        self.focusList = ['Free', 'Centre']
        for body in self.planetHandler.bodies:
            self.focusList.append(body.name)
    def getCentreOfMass(self):
        totalMass = 0
        centre = [0,0,0]
        for body in self.planetHandler.bodies:
            centre = np.add(centre, np.multiply(body.position, body.mass))
            totalMass += body.mass
        centre = np.divide(centre, totalMass)
        return centre
    def getBodyPosition(self, name):
        for body in self.planetHandler.bodies:
            #print(body.name)
            if body.name == name:
                return body.nextPosition()
        return ([0,0,0])
    def getBodyRadius(self, name):
        for body in self.planetHandler.bodies:
            if body.name == name:
                return body.radius
        return 0
    def clearTrails(self):
        self.planetHandler.clearTrails()
    def clearSettings(self):
        self.FPS = 240
        self.planetHandler.collisions = True
        self.planetHandler.trailDur = 5
        self.planetHandler.trailFreq = 5
        self.planetHandler.smoothing = True
        self.planetHandler.velIndicators = True
        self.currentUI.matchValues()
    def prevMenu(self):
        if self.prevUI != 'None':
            self.flipMenus(self.currentUI.name, self.prevUI.name)
        else:
            self.flipMenus(self.currentUI.name, 'Main')

#Initialising all UIs: For each subfunction, return a 'uiSection' object which can then be finely controlled
def initUI(UI):
    elements = []
    if UI == 'Main Menu':
        for x in range(100): #stars
            elements.append(uiClasses.circle((random.randint(0, screenWidth), random.randint(0, screenHeight)), (255, 255, 255), False, False, 1))
        elements.append(uiClasses.image((700, 150), False, False, False, 'mainBanner.png', 13)) #main banner
        elements.append(uiClasses.button((700, 300), (0, 0, 0), (255, 255, 255), 8, 'New System', 'Comic Sans MS', 40, (255, 255, 255), (300, 60), 'newSystem')) #New system
        elements.append(uiClasses.button((700, 400), (0, 0, 0), (255, 255, 255), 8, 'Presets', 'Comic Sans MS', 40, (255, 255, 255), (200, 60), 'swapMain+Presets')) #Presets menu
        elements.append(uiClasses.button((700, 500), (0, 0, 0), (255, 255, 255), 8, 'Settings', 'Comic Sans MS', 40, (255, 255, 255), (200, 60), 'swapMain+Settings')) #Options Menu
        elements.append(uiClasses.button((1300, 730), (0, 0, 0), (255, 255, 255), 8, 'Exit', 'Comic Sans MS', 40, (255, 255, 255), (100, 60), 'exit')) #Exit
        return uiClasses.uiSection('Main',elements)
    if UI == 'Simulation Interface':
        elements.append(uiClasses.rectangle((1100,0), (25,25,25), False, False, (300, 800)))
        #Time manipulation menu
        elements.append(uiClasses.button((1175, 120), (50, 50, 50), False, False, '<<', 'arial', 40, (255, 255, 255), (50, 50), 'timeSlow'))
        elements.append(uiClasses.button((1325, 120), (50, 50, 50), False, False, '>>', 'arial', 40, (255, 255, 255), (50, 50), 'timeFast'))
        elements.append(uiClasses.button((1250, 120), (50, 50, 50), False, False, '||', 'Comic Sans MS', 25, (255, 255, 255), (50, 50), 'timePause'))
        #Camera manipulation menu
        elements.append(uiClasses.tickBox((100,50), (25,25,25), False, False, 'Rotating...', 'Moving...', 'Comic Sans MS', 30, (255,255,255), (150, 50), 'modeToggle'))
        elements.append(uiClasses.text((1175, 170), (255,255,255), False, False, 'Camera:', 'Comic Sans MS', 30))
        cameraFocus = uiClasses.text((1275, 170), (255,255,255), False, False, 'Free', 'Comic Sans MS', 30)
        elements.append(cameraFocus)
        elements.append(uiClasses.button((1150, 220), (50, 50, 50), False, False, '<', 'arial', 40, (255, 255, 255), (50, 50), 'nextFocus'))
        elements.append(uiClasses.button((1350, 220), (50, 50, 50), False, False, '>', 'arial', 40, (255, 255, 255), (50, 50), 'prevFocus'))
        elements.append(uiClasses.button((1216, 220), (50, 50, 50), False, False, '', 'Comic Sans MS', 25, (255, 255, 255), (50, 50), 'snapSide'))
        elements.append(uiClasses.button((1282, 220), (50, 50, 50), False, False, '', 'Comic Sans MS', 25, (255, 255, 255), (50, 50), 'snapTop'))  
        elements.append(uiClasses.image((1216, 220), False, False, False, 'sideOn.png', 1))
        elements.append(uiClasses.image((1282, 220), False, False, False, 'topDown.png', 1))
        #Planet adding menu
        elements.append(uiClasses.text((1150, 275), (255,255,255), False, False, 'New:', 'Comic Sans MS', 30))
        elements.append(uiClasses.button((1250, 325), (50, 50, 50), False, False, 'Planet', 'Comic Sans MS', 30, (255, 255, 255), (200, 50), 'newPlanet'))
        elements.append(uiClasses.button((1250, 400), (50, 50, 50), False, False, 'Sun', 'Comic Sans MS', 30, (255, 255, 255), (200, 50), 'newSun'))
        elements.append(uiClasses.button((1250, 475), (50, 50, 50), False, False, 'Satellite', 'Comic Sans MS', 30, (255, 255, 255), (200, 50), 'newSatellite'))
        elements.append(uiClasses.button((1250, 550), (50, 50, 50), False, False, 'Recent', 'Comic Sans MS', 30, (255, 255, 255), (200, 50), 'newRecent'))
        #Planet inspection options
        elements.append(uiClasses.button((1250, 625), (50, 50, 50), False, False, 'Inspect', 'Comic Sans MS', 30, (200, 255, 200), (200, 50), 'inspectPlanet'))
        elements.append(uiClasses.button((1250, 700), (50, 50, 50), False, False, 'Delete', 'Comic Sans MS', 30, (255, 200, 200), (200, 50), 'deletePlanet'))
        #Bottom Bar
        elements.append(uiClasses.button((1150, 775), (50, 50, 50), False, False, '...', 'Comic Sans MS', 30, (255, 255, 255), (50, 50), 'swapSim+Settings'))
        elements.append(uiClasses.button((1216, 775), (50, 50, 50), False, False, '<', 'wingdings', 30, (255, 255, 255), (50, 50), 'swapSim+Main')) #CHANGE TO A SAVE FUNCTIONALITY
        elements.append(uiClasses.button((1282, 775), (50, 50, 50), False, False, 'Q', 'wingdings3', 30, (255, 255, 255), (50, 50), 'reset'))
        elements.append(uiClasses.button((1348, 775), (50, 50, 50), False, False, '?', 'Comic Sans MS', 30, (255, 255, 255), (50, 50), 'tutorial'))
        return uiClasses.uiSection('Sim',elements)
    if UI == 'Preset Interface':
        elements.append(['Solar System','The solar system, as of Jan 1 2000'])
        elements.append(['Two-Star System','An example of a rare stable system with two stars'])
        elements.append(['Collisions!','A demonstration of a system where the bodies are constantly colliding.'])
        elements.append(['Three-Body Problem Solved?!','A fun example of a stable three-body problem'])
        elements.append(['Comet Demo','A demonstration of how a comet orbits.'])
        return uiClasses.presetsInterface('Presets',elements)
    if UI == 'Settings Interface':
        for x in range(100): #stars
            elements.append(uiClasses.circle((random.randint(0, 1400), random.randint(0, 800)), (255, 255, 255), False, False, 1))
        elements.append(uiClasses.text((325, 50), (255,255,255), False, False, 'Settings', 'Comic Sans MS', 70))
        elements.append(uiClasses.rectangle((200, 100), (25, 25, 25), False, False, (1000, 650)))
        elements.append(uiClasses.rectangle((200, 700), (75, 75, 75), False, False, (1000, 50)))
        elements.append(uiClasses.button((310, 725), (50, 50, 50), False, False, 'Clear trails', 'Comic Sans MS', 30, (255, 255, 255), (200, 40), 'clearTrails'))
        elements.append(uiClasses.button((610, 725), (50, 50, 50), False, False, 'Clear settings', 'Comic Sans MS', 30, (255, 255, 255), (200, 40), 'clearSettings'))
        elements.append(uiClasses.button((1300, 725), (50, 50, 50), False, False, 'Back', 'Comic Sans MS', 30, (255, 200, 200), (100, 50), 'prevMenu'))
        #Editables
        elements.append(uiClasses.inputBox((1080, 140), (50, 50, 50), False, 8,'240', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', ''))
        elements.append(uiClasses.tickBox((1080, 210), (50, 50, 50), False, 8, 'True', 'False', 'Comic Sans MS', 30, (255,255,255), (200,50), 'none'))
        elements.append(uiClasses.inputBox((1080, 285), (50, 50, 50), False, 8,'5', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', 's'))
        elements.append(uiClasses.inputBox((1080, 360), (50, 50, 50), False, 8,'5', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', '/s'))
        elements.append(uiClasses.tickBox((1080, 435), (50, 50, 50), False, 8, 'True', 'False', 'Comic Sans MS', 30, (255,255,255), (200,50), 'none'))
        elements.append(uiClasses.tickBox((1080, 510), (50, 50, 50), False, 8, 'True', 'False', 'Comic Sans MS', 30, (255,255,255), (200,50), 'none'))
        elements.append(uiClasses.tickBox((1080, 585), (50, 50, 50), False, 8, 'True', 'False', 'Comic Sans MS', 30, (255,255,255), (200,50), 'none'))
        elements.append(uiClasses.inputBox((1080, 660), (50, 50, 50), False, 8, '1/1/2000', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Date', ''))
        #Editables text
        elements.append(uiClasses.text((265, 135), (255,255,255), False, False, 'FPS', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((310, 210), (255,255,255), False, False, 'Collisions', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((350, 285), (255,255,255), False, False, 'Trail Duration', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((370, 360), (255,255,255), False, False, 'Trail Frequency', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((320, 435), (255,255,255), False, False, 'Smoothing', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((400, 510), (255,255,255), False, False, 'Velocity Indicators', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((350, 585), (255,255,255), False, False, 'Planet Names', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((270, 660), (255,255,255), False, False, 'Date', 'Comic Sans MS', 40))
        return uiClasses.settingsInterface('Settings',elements, 1)
    if UI == 'Planet Inspector':
        elements.append(uiClasses.rectangle((800,0), (25,25,25), False, False, (600, 800)))
        elements.append(uiClasses.inputBox((400, 50), (50, 50, 50), False, 8,'Blank', 'Comic Sans MS', 30, (255,255,255), (200,50), 'String', ''))
        #3D wireframes
        sphere = wireframe.Wireframe()
        sphere.makeSphere(7, 11, 200)
        wireframeRenderer = wireframe.wireframeRenderer()
        wireframeRenderer.addWireframes([sphere])  
        elements.append(wireframeRenderer)      
        #Sidebar editables
        elements.append(uiClasses.inputBox((1250, 50), (50, 50, 50), False, 8,'FFFFFF', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Colour', ''))
        elements.append(uiClasses.inputBox((1250, 125), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', 'x10^24 kg'))
        elements.append(uiClasses.inputBox((1250, 200), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', 'x10^3 km'))
        elements.append(uiClasses.inputBox((1250, 275), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' °C'))
        elements.append(uiClasses.inputBox((1250, 350), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', ' days'))
        elements.append(uiClasses.inputBox((1250, 425), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' x10^6 km'))
        elements.append(uiClasses.inputBox((1250, 475), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' x10^6 km'))
        elements.append(uiClasses.inputBox((1250, 525), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' x10^6 km'))
        elements.append(uiClasses.inputBox((1250, 600), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' km/s'))
        elements.append(uiClasses.inputBox((1250, 650), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' km/s'))
        elements.append(uiClasses.inputBox((1250, 700), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'Number', ' km/s'))
        elements.append(uiClasses.inputBox((1250, 775), (50, 50, 50), False, 8,'0', 'Comic Sans MS', 30, (255,255,255), (200,50), 'posNumber', ' AU'))
        #Sidebar text
        elements.append(uiClasses.text((1050, 50), (255,255,255), False, False, 'Colour:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1050, 125), (255,255,255), False, False, 'Mass:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1050, 200), (255,255,255), False, False, 'Radius:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1050, 275), (255,255,255), False, False, 'Surface Temp:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1050, 350), (255,255,255), False, False, 'Rot. Period:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1025, 425), (255,255,255), False, False, 'Position', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 425), (255,255,255), False, False, 'x:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 475), (255,255,255), False, False, 'y:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 525), (255,255,255), False, False, 'z:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1025, 600), (255,255,255), False, False, 'Velocity', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 600), (255,255,255), False, False, 'x:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 650), (255,255,255), False, False, 'y:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1125, 700), (255,255,255), False, False, 'z:', 'Comic Sans MS', 30))
        elements.append(uiClasses.text((1025, 775), (255,255,255), False, False, 'Emission:', 'Comic Sans MS', 30))
        elements.append(uiClasses.button((125, 775), (50, 50, 50), False, False, 'Back', 'Comic Sans MS', 30, (255, 200, 200), (200, 50), 'swapInspector+Sim'))
        return uiClasses.inspectionInterface('Inspector', elements)

def initPreset(Preset):
    renderer.date = [1, 1, 2000]
    dateDisplay.text = getDisplayDate(renderer.date)
    planetHandler.clearBodies()
    if Preset == 'Blank':
        pass
    if Preset == 'Test':
        planetHandler.addBody(planetClasses.Planet('Jim', [-300,0,0], [0,3,0], (255,0,255), 10, 10, 10, 1))
        planetHandler.addBody(planetClasses.Planet('John', [0,0,0], [0,0,0], (255,255,0), 30, 50, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Janet', [300,0,0], [0,-3,0], (0,255,0), 10, 10, 10, 1))
        renderer.zoom = 400
        renderer.timeScalar = 1
    if Preset == 'Solar System': #Everything here should be scaled by 10**3 to retain accuracy.
        planetHandler.addBody(planetClasses.Sun('Sun', [0,0,0], [0,0,0], (255,255,0), 13914, 1980000, 5500, 1, 100))
        planetHandler.addBody(planetClasses.Planet('Mercury', [57.9*10**3,0,0], [0,48.87,0], (55,55,55), 5, 0.33, 167, 176))
        planetHandler.addBody(planetClasses.Planet('Venus', [108.2*10**3,0,0], [0,35,0], (200,55,55), 12, 4.87, 464, 116))
        planetHandler.addBody(planetClasses.Planet('Earth', [149.6*10**3,0,0], [0,29.78,0], (20,155,155), 13, 5.97, 15, 1))
        planetHandler.addBody(planetClasses.Planet('Mars', [227.9*10**3,0,0], [0,24,0], (100,50,50), 7, 0.642, -65, 1.03))
        planetHandler.addBody(planetClasses.Planet('Jupiter', [778.6*10**3,0,0], [0,13,0], (200,155,155), 143, 1898, -110, 0.4125))
        planetHandler.addBody(planetClasses.Planet('Saturn', [1433.5*10**3,0,0], [0,9.7,0], (200,125,175), 121, 568, -140, 0.4458))
        planetHandler.addBody(planetClasses.Planet('Uranus', [2872.5*10**3,0,0], [0,6.9,0], (20,175,125), 51, 86.8, -195, 0.717))
        planetHandler.addBody(planetClasses.Planet('Neptune', [4495.1*10**3,0,0], [0,5.43,0], (20,125,175), 50, 102, -200, 0.671))
        planetHandler.pitchAll([0, 7, 3.4, 0, 1.8, 1.3, 2.5, 0.8, 1.8])
        renderer.zoom = 4000000
        renderer.timeScalar = 0.855
    if Preset == 'Two-Star System':
        planetHandler.addBody(planetClasses.Sun('Sun 1', [-75, 0, 0], [0, -1.5, 0], (255, 0, 255), 20, 10, 1000, 1, 100))
        planetHandler.addBody(planetClasses.Sun('Sun 2', [75, 0, 0], [0, 1.5, 0], (255, 255, 0), 20, 10, 1000, 1, 100))
        planetHandler.addBody(planetClasses.Planet('Planet 1', [-300,0,0], [0,2.3,0], (0,0,255), 10, 10, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Planet 2', [300,0,0], [0,-2.3,0], (0,255,0), 10, 10, 10, 1))
        renderer.zoom = 400
        renderer.timeScalar = 1
    if Preset == 'Three-Body Problem Solved?!':
        planetHandler.addBody(planetClasses.Planet('Body 1', [-70,70,0], [0,2.5,-2.5], (0,0,255), 10, 20, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Body 2', [0,-70,70], [-2.5,0,2.5], (0,255,0), 10, 20, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Body 3', [70,0,-70], [2.5,-2.5,0], (255,0,0), 10, 20, 10, 1))
        renderer.zoom = 400
        renderer.timeScalar = 1
    if Preset == 'Collisions!':
        planetHandler.addBody(planetClasses.Planet('Body 1', [-100,0,0], [0,0,0], (0,0,255), 10, 30, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Body 2', [100*np.sin(PI/4),100*np.cos(PI/4),0], [0,0,0], (0,255,0), 10, 30, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Body 3', [100*np.sin(PI/4),-100*np.cos(PI/4),0], [0,0,0], (255,0,0), 10, 30, 10, 1))
        renderer.zoom = 400
        renderer.timeScalar = 1
    if Preset == 'Comet Demo':
        planetHandler.addBody(planetClasses.Planet('Star', [0,0,0], [0,0,0], (255,255,0), 30, 30, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Planet', [-150,0,0], [0,3.7,0], (0,255,0), 10, 0.001, 10, 1))
        planetHandler.addBody(planetClasses.Planet('Comet', [500,0,0], [0,-1,0], (100,100,100), 5, 0.001/3, 10, 1))
        renderer.zoom = 400
        renderer.timeScalar = 100
#USE WINGDINGS FOR TEXT IMAGES!

#Handles all button presses: Every button's command code translates to a function performed in here.
def executeCommand(command):
    print(command)
    if command == 'exit':
        exit()
    elif command == 'newSystem':
        initPreset('Test')
        executeCommand('swapMain+Sim')
    elif command[:4] == 'swap': #Syntax: 'swap[Menu1]+[Menu2]'
        breakPoint = command.index("+")
        renderer.flipMenus(command[4:breakPoint], command[breakPoint+1:])
    elif command == 'inspectPlanet':
        renderer.inspectSelected()
    elif command[:4] == 'snap':
        if command[4:] == 'Side':
            renderer.smoothSnap(PI/2,-PI/2,0)
        else:
            renderer.smoothSnap(0,0,0)
    elif command[:4] == 'time':
        global timeFactor, paused
        if command[4:] == 'Slow':
            if timeFactor > 1/128:
                timeFactor /= 2
        elif command[4:] == 'Fast':
            if timeFactor < 256:
                timeFactor *= 2
        else:
            paused = not paused
    elif command[-5:] == 'Focus':
        if command[:4] == 'prev':
            renderer.cycleFocus(-1)
        else:
            renderer.cycleFocus(1)
    elif command[:3] == 'new':
        global adding, tempBody
        if not adding:
            adding = 1
            tempBody = newBody(command[3:])
    elif command[:7] == 'presets':
        if command[7:] == 'Prev':
            presetInterface.prevPage()
        elif command[7:] == 'Next':
            presetInterface.nextPage()
    elif command[:4] == 'load':
        initPreset(command[4:])
        print(renderer.date)
        renderer.flipMenus('Presets', 'Sim')
    elif command == 'inspectPlanet':
        pass
    elif command == 'deletePlanet':
        renderer.deleteSelected()
    elif command == 'modeToggle':
        global viewMode
        if viewMode == 'Rotate':
            viewMode = 'Move'
        else:
            viewMode = 'Rotate'
    elif command == 'clearTrails':
        renderer.clearTrails()
    elif command == 'clearSettings':
        renderer.clearSettings()
    elif command == 'prevMenu':
        renderer.prevMenu()
    elif command == 'reset':
        initPreset(preset)
    elif command == 'blank':
        pass
    else:
        print('Command not recognised.')

def newBody(type): #First, snap to top-down view. Left click to place the body, right click to set its velocity. After the user presses space, snap to side-on view to add a z component to position/velocity as needed, waiting on a space press again.
    #Note: currently, will instantiate a basic planet every time. 
    renderer.smoothSnap(0,0,0)
    if type == 'Planet':
        tempBody = planetClasses.Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 1, 0, 1)
    if type == 'Sun':
        tempBody = planetClasses.Sun('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 1, 0, 1, 0)
    if type == 'Satellite':
        tempBody = planetClasses.Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 0, 0, 1)
    if type == 'Recent':
        recent = planetHandler.returnRecent()
        if recent.__class__.__name__  == 'Planet':
            tempBody = planetClasses.Planet('Left-click to place', [0, 0, 0], [0,0,0], recent.colour, recent.radius, recent.mass, recent.surfaceTemp, recent.rotateSpeed)
        elif recent.__class__.__name__ == 'Sun':
            tempBody = planetClasses.Sun('Left-click to place', [0, 0, 0], [0,0,0], recent.colour, recent.radius, recent.mass, recent.surfaceTemp, recent.rotateSpeed, recent.emissionFactor)
        else:
            tempBody = planetClasses.Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 0, 0, 1)
    tempBody.setAsTemp()
    planetHandler.addBody(tempBody)
    return tempBody

def updateAddingBody(tempBody, stage):
    if stage == 1:
        tempBody.position = [(pg.mouse.get_pos()[0]-camOffset[0]-550)*renderer.zoom/400+renderer.focus[0], (pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[1], 0]
    if stage == 3:
        tempBody.position = [tempBody.position[0], tempBody.position[1],(pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[2]]

def updateAddingVelocity(tempBody, stage):
    if stage == 2:
        tempBody.velocity = np.divide(np.subtract([(pg.mouse.get_pos()[0]-camOffset[0]-550)*renderer.zoom/400+renderer.focus[0], (pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[1], 0], tempBody.position), 10)
    if stage == 4:
        tempBody.velocity = [tempBody.velocity[0], tempBody.velocity[1], np.divide(np.subtract((pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[2], tempBody.position[2]), 10)]

def nextStage(adding, tempBody):
    if adding == 1:
        tempBody.name = 'Left-click to set velocity'
    elif adding == 2:
        renderer.smoothSnap(PI/2,0,0)
        tempBody.name = 'Left-click to confirm Z'
    elif adding == 3:
        tempBody.name = 'Left-click to confirm Z-velocity'

def finishBody(tempBody):
    if tempBody.__class__.__name__  == 'Planet':
        if tempBody.colour == (255,255,255):
            finalBody = planetClasses.Planet('Blank', tempBody.position, tempBody.velocity, randomColour(), tempBody.radius, tempBody.mass, tempBody.surfaceTemp, tempBody.rotateSpeed)
        else:
            finalBody = planetClasses.Planet('Blank', tempBody.position, tempBody.velocity, tempBody.colour, tempBody.radius, tempBody.mass, tempBody.surfaceTemp, tempBody.rotateSpeed)
    elif tempBody.__class__.__name__  == 'Sun':
        if tempBody.colour == (255,255,255):
            finalBody = planetClasses.Sun('Blank', tempBody.position, tempBody.velocity, randomColour(), tempBody.radius, tempBody.mass, tempBody.surfaceTemp, tempBody.rotateSpeed, tempBody.emissionFactor)
        else:
            finalBody = planetClasses.Sun('Blank', tempBody.position, tempBody.velocity, tempBody.colour, tempBody.radius, tempBody.mass, tempBody.surfaceTemp, tempBody.rotateSpeed, tempBody.emissionFactor)
    planetHandler.replaceNewest(finalBody)
    renderer.deselectAll()
    renderer.selectRecent()
    renderer.inspectSelected()

def getDisplayDate(date): #Date is stored as (Day, Month, Year)
    return f'{int(np.floor(date[0]))}/{date[1]}/{date[2]}'

def incrementDate(date, tickSpeed):
    monthToDays = {
        1: 31,
        2: 'Depends',
        3: 31, 
        4: 30, 
        5: 31,
        6: 30,
        7: 31,
        8: 31,
        9: 30,
        10: 31,
        11: 30,
        12: 31
    }
    daysInMonth = monthToDays[date[1]]
    year = date[2]
    if daysInMonth == 'Depends':
        if year % 4 == 0:
            if year % 100 != 0:
                daysInMonth = 29
            elif year % 400 == 0:
                daysInMonth = 29
            else:
                daysInMonth = 28
        else:
            daysInMonth = 28
    date[0] += tickSpeed
    if np.floor(date[0]) > daysInMonth:
        while date[0] > daysInMonth:
            date[1] += 1
            date[0] -= daysInMonth
        while date[1] > 12:
            date[2] += 1
            date[1] -= 12
    return date

def randomColour():
    return (random.randint(0,255), random.randint(0,255), random.randint(0,255))

def withinSim(position): #Checks if a position is within the bounds of the simulation window.
    if 0 <= position[0] <= 1100 and 0 <= position[1] <= 800:
        return True
    return False

mainMenu = initUI('Main Menu')
simInterface = initUI('Simulation Interface')
dateDisplay = uiClasses.text((1250,50), (255, 255, 255), False, False, getDisplayDate([1, 1, 2000]), 'Comic Sans MS', 40)
fpsDisplay = uiClasses.text((50,775), (255, 255, 255), False, False, 'FPS: Giggle', 'Comic Sans MS', 30)
simInterface.addElement(dateDisplay)
simInterface.addElement(fpsDisplay)
presetInterface = initUI('Preset Interface')
settingsInterface = initUI('Settings Interface')
inspecInterface = initUI('Planet Inspector')

uiHandler = uiClasses.uiManager()
planetHandler = planetClasses.bodyManager()
renderer = masterRenderer(screenWidth, screenHeight, mainMenu, uiHandler, planetHandler)

settingsInterface.renderer = renderer

initPreset('Test')

uiHandler.appendUIs([mainMenu, simInterface, presetInterface, settingsInterface, inspecInterface])

camOffset = [0,0,0]
timeFactor = 4
paused = False
transforming = False
adding = False

while True:
    clock.tick(renderer.FPS)
    realFPS = int(np.ceil(1000*(1/clock.get_time())))
    fpsDisplay.text = f'FPS:{realFPS}'
    for event in pg.event.get():
        renderer.handleInput(event)
        if event.type == pg.QUIT:
            exit()
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if adding != False and withinSim(pg.mouse.get_pos()):
                nextStage(adding, tempBody)
                adding += 1
                if adding == 5:
                    renderer.smoothSnap(0,0,0)
                    finishBody(tempBody)
                    adding = False
            else:
                newCommand = renderer.currentUI.detectClicks()
                if newCommand != False:
                    uiHandler.appendFeed(newCommand)
                    executeCommand(uiHandler.executeCommand())
                else:
                    selectedPlanet = planetHandler.detectClicks(pg.mouse.get_pos())
                    if selectedPlanet != False:
                        print(selectedPlanet.name)
                    elif renderer.currentUI == simInterface:
                        mouseStartCoord = pg.mouse.get_pos()
                        currentAngles = [renderer.pitch, renderer.roll, renderer.yaw]
                        currentCamOffset = list(camOffset)
                        transforming = True
        if event.type == pg.MOUSEBUTTONUP and event.button == 1:
            if transforming:
                transforming = False
        if event.type == pg.MOUSEWHEEL:
                    if event.y == 1:
                        renderer.zoom /= 1.2
                    if event.y == -1:
                        renderer.zoom *= 1.2
    if transforming:
        xDiff = pg.mouse.get_pos()[0] - mouseStartCoord[0]
        yDiff = mouseStartCoord[1] - pg.mouse.get_pos()[1]
        if viewMode == 'Rotate':
            renderer.roll = currentAngles[1] + xDiff/ROTATESENSITIVITY
            renderer.pitch = currentAngles[0] + yDiff/ROTATESENSITIVITY
        else:
            camOffset[0] = currentCamOffset[0] + xDiff
            camOffset[1] = currentCamOffset[1] - yDiff
    if adding != False:
        if adding in (1, 3):
            updateAddingBody(tempBody, adding)
        elif adding in (2, 4):
            updateAddingVelocity(tempBody, adding)
    renderer.render()
    #print(pitch, roll, yaw)