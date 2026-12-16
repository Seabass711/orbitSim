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

class masterRenderer():
    def __init__(self, width, height, startUI=uiClasses.uiSection, uiHandler=uiClasses.uiManager, planetHandler=planetClasses.bodyManager):
        self.screen = pg.display.set_mode((width, height), pg.SCALED | pg.RESIZABLE)
        pg.display.set_caption('Orbit Simulator')
        self.currentUI = startUI
        self.prevUI = 'None'
        self.uiHandler = uiHandler
        self.planetHandler = planetHandler
        self.pitch, self.roll, self.yaw = (0,0,0)
        self.targetPitch, self.targetRoll, self.targetYaw = (0,0,0)
        self.adding = False
        self.snapping = False
        self.smoothFactor = 4
        self.timeScalar = 0.855
        self.focus = [0,0,0]
        self.date = [1,1,2000]
        self.focusList = ['Free', 'Centre']
        self.focusMode = 'Free'
        self.focusPointer = 0
        self.zoom = 400
        self.targetZoom = 400
        self.FPS = 240
        self.preset = 'Blank'
        self.viewMode = 'Rotate'
        self.paused = False
        self.timeFactor = 4
        startUI.show()
    def render(self): #renders the visible UIs, as well as the planets or wireframes given the correct scene.
        self.screen.fill((0,0,0))
        if self.currentUI.name == 'Sim':
            self.matchFocus()
            self.fixFPS()
            if self.paused:
                self.updateFocus()
                self.planetHandler.renderAll(self.focus, self.pitch, self.roll, self.yaw, self.zoom, camOffset)
            else:
                if self.planetHandler.collisions:
                    cmdLine.newCommand(self.planetHandler.frameProcess(self.FPS/self.timeFactor))
                else:
                    self.planetHandler.frameProcess(self.FPS/self.timeFactor)
                self.updateFocus()
                self.planetHandler.renderAll(self.focus, self.pitch, self.roll, self.yaw, self.zoom, camOffset)
                self.date = incrementDate(self.date, self.timeFactor/self.FPS * self.timeScalar)
                dateDisplay.text = getDisplayDate(self.date)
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
        cmdLine.decay = 0.01 * 240 / renderer.FPS
    def snap(self, pitch, roll, yaw):
        self.pitch, self.roll, self.yaw = (pitch, roll, yaw)
    def smoothSnap(self, targetPitch, targetRoll, targetYaw):
        self.targetPitch, self.targetRoll, self.targetYaw = (targetPitch, targetRoll, targetYaw)
        self.snapping = True
    def smooth(self):
        if self.snapping:
            pitchD, rollD, yawD = self.targetPitch-self.pitch, self.targetRoll-self.roll, self.targetYaw - self.yaw
            self.snap(self.pitch + pitchD/self.smoothFactor, self.roll + rollD/self.smoothFactor, self.yaw + yawD/self.smoothFactor)
            if np.linalg.norm([pitchD, rollD, yawD]) < 0.05:
                self.snap(self.targetPitch, self.targetRoll, self.targetYaw)
                self.snapping = False
        zoomD = self.targetZoom - self.zoom
        self.zoom += zoomD/self.smoothFactor
    def deleteSelected(self):
        self.planetHandler.deleteSelected()
    def inspectSelected(self):
        selected = self.planetHandler.returnSelected()
        if selected != False:
            self.flipMenus('Sim', 'Inspector')
            self.uiHandler.updateInspectionUI(selected)
        else:
            cmdLine.newCommand('No planet selected')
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
        self.currentUI.elements[6].size = round(30 * (0.93)**-4 * 0.93**len(self.focusMode))
        if self.focusMode not in ['Free, Centre']:
            bodyRadius = self.getBodyRadius(self.focusMode)
            if bodyRadius != 0:
                self.targetZoom = 20*bodyRadius
        if self.focusMode == 'Centre':
            self.targetZoom = 20*self.planetHandler.returnLargest()
    def setFocus(self, index):
        self.focusPointer = index
        self.focusMode = self.focusList[self.focusPointer]
        if self.currentUI.name == 'Sim':
            self.currentUI.elements[6].text = self.focusMode
            self.currentUI.elements[6].size = round(30 * (0.95)**-4 * 0.95**len(self.focusMode))
        if self.focusMode not in ['Free, Centre']:
            bodyRadius = self.getBodyRadius(self.focusPointer)
            if bodyRadius != 0:
                self.targetZoom = 20*bodyRadius
    def updateFocus(self): #Updates focus point as needed.
        if self.focusMode == 'Centre':
            self.focus = self.getCentreOfMass()
        elif self.focusMode == 'Free':
            pass
        else:
            self.focus = self.getBodyPosition(self.focusPointer)
    def matchFocus(self): #Determines what the user can choose to focus on.
        self.focusList = ['Free', 'Centre']
        for body in self.planetHandler.bodies:
            self.focusList.append(body.name)
        if not self.focusMode in self.focusList:
            self.setFocus(1)
    def getCentreOfMass(self):
        totalMass = 0
        centre = [0,0,0]
        for body in self.planetHandler.bodies:
            if body.adding != True:
                centre = np.add(centre, np.multiply(body.position, body.mass))
                totalMass += body.mass
        if totalMass == 0:
            return [0,0,0]
        else:
            centre = np.divide(centre, totalMass)
        return centre
    def getBodyPosition(self, pointer):
        if pointer-2 >= len(self.planetHandler.bodies):
            print('AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAaa')
            return ([0,0,0])
        return self.planetHandler.bodies[pointer-2].position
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
    def speedUp(self):
        if self.timeFactor < 1024:
            self.timeFactor *= 2
    def slowDown(self):
        if self.timeFactor > 1/128:
            self.timeFactor /= 2
    def togglePause(self):
        self.paused = not self.paused
    def fixFPS(self): #Stops the user from setting an FPS which softlocks them.
        if self.FPS < 24:
            self.FPS = 24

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
        elements.append(uiClasses.button((1216, 775), (50, 50, 50), False, False, '<', 'wingdings', 30, (255, 255, 255), (50, 50), 'swapSim+Save'))
        elements.append(uiClasses.button((1282, 775), (50, 50, 50), False, False, 'Q', 'wingdings3', 30, (255, 255, 255), (50, 50), 'reset'))
        elements.append(uiClasses.button((1348, 775), (50, 50, 50), False, False, '?', 'Comic Sans MS', 30, (255, 255, 255), (50, 50), 'swapSim+Tutorial'))
        #Command Feed
        elements.append(cmdLine)
        return uiClasses.uiSection('Sim',elements)
    if UI == 'Preset Interface': #Should initialise every preset currently in the presets.txt file
        presetFile = open('presets.txt', 'r')
        presets = presetFile.readlines()
        for line in presets:
            if line[:6] == 'PRESET':
                preset = line[7:-1] #Cuts the space and the \n
                preset = preset.split(':')
                elements.append(preset)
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
        elements.append(uiClasses.text((400, 210), (255,255,255), False, False, 'Accurate Collisions', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((350, 285), (255,255,255), False, False, 'Trail Duration', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((370, 360), (255,255,255), False, False, 'Trail Frequency', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((320, 435), (255,255,255), False, False, 'Smoothing', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((400, 510), (255,255,255), False, False, 'Velocity Indicators', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((350, 585), (255,255,255), False, False, 'Planet Names', 'Comic Sans MS', 40))
        elements.append(uiClasses.text((270, 660), (255,255,255), False, False, 'Date', 'Comic Sans MS', 40))
        #Back
        elements.append(uiClasses.button((910, 725), (50, 50, 50), False, False, 'Back to menu', 'Comic Sans MS', 30, (255, 255, 255), (200, 40), 'swapSettings+Main'))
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
    if UI == 'Save Menu':
        elements.append(uiClasses.text((700, 100), (255,255,255), False, False, 'What will you name this system?', 'Comic Sans MS', 60))
        elements.append(uiClasses.inputBox((700, 200), (50, 50, 50), False, 8,'', 'Comic Sans MS', 50, (255,255,255), (400,75), 'String', ''))
        elements.append(uiClasses.text((700, 400), (255,255,255), False, False, 'Description:', 'Comic Sans MS', 60))
        elements.append(uiClasses.inputBox((700, 500), (50, 50, 50), False, 8,'', 'Comic Sans MS', 50, (255,255,255), (400,75), 'String', ''))
        elements.append(uiClasses.button((700, 700), (50, 50, 50), False, False, 'Confirm', 'Comic Sans MS', 50, (200, 255, 200), (300, 75), 'save'))
        elements.append(uiClasses.button((1100, 700), (50, 50, 50), False, False, 'Back', 'Comic Sans MS', 50, (255, 200, 200), (300, 75), 'swapSave+Sim'))
        return uiClasses.uiSection('Save', elements)
    if UI == 'Tutorial':
        elements.append(uiClasses.image((700,400), False, False, False, 'tutorial.png', 1))
        elements.append(uiClasses.button((100, 775), (50, 50, 50), False, False, 'Back', 'Comic Sans MS', 30, (255, 200, 200), (200, 50), 'swapTutorial+Sim'))
        return uiClasses.uiSection('Tutorial', elements)

def initPresetV2(Preset): #Reads a given preset from the presets file
    renderer.preset = Preset
    planetHandler.clearBodies()
    planetHandler.collisions = True
    presetFile = open('presets.txt', 'r')
    presets = presetFile.readlines()
    keyTerm = 'PRESET ' + Preset
    found = False
    firstLine = 0
    while not found and firstLine < len(presets): #Finds the line number of the first entry.
        if presets[firstLine][:-1] == keyTerm: #Strips the \n
            found = True
        firstLine += 1
    readLine = firstLine
    done = False
    while not done and readLine < len(presets):
        if presets[readLine][:6] == 'PRESET':
            done = True
        else:
            planetData = presets[readLine][:-1]
            planetData = planetData.split(':')
            if planetData[0] == 'Planet':
                planetHandler.addBody(planetClasses.Planet(planetData[1], textToList(planetData[2]), textToList(planetData[3]), textToList(planetData[4]), float(planetData[5]), float(planetData[6]), float(planetData[7]), float(planetData[8])))
            elif planetData[0] == 'Sun':
                planetHandler.addBody(planetClasses.Sun(planetData[1], textToList(planetData[2]), textToList(planetData[3]), textToList(planetData[4]), float(planetData[5]), float(planetData[6]), float(planetData[7]), float(planetData[8]), float(planetData[9])))
            elif planetData[0] == 'Zoom':
                renderer.zoom = float(planetData[1])
                renderer.targetZoom = float(planetData[1])
            elif planetData[0] == 'TimeScalar':
                renderer.timeScalar = float(planetData[1])
            elif planetData[0] == 'Date':
                renderer.date = textToList(planetData[1])
                dateDisplay.text = getDisplayDate(renderer.date)
            elif planetData[0] == 'Collisions':
                planetHandler.collisions = strToBool(planetData[1])
        readLine += 1
    presetFile.close()
    renderer.paused = True
    renderer.setFocus(1)
    renderer.render()

def writeToSave(preset): #Writes a given system into the presets file
    title = preset[0]+':'+preset[1]
    version = 0
    presetExists = scanForTitle(title) #Checks if the preset name already exists; appends number to end to avoid duplicates.
    while presetExists:
        version += 1
        title = preset[0]+f' {version}:'+preset[1]
        presetExists = scanForTitle(title)
    presetFile = open('presets.txt', 'a')
    presetFile.write('PRESET '+title+'\n')
    for body in (planetHandler.bodies):
        presetFile.write(returnLine(body))
    presetFile.write('Zoom:'+str(renderer.zoom)+'\n')
    presetFile.write('TimeScalar:'+str(renderer.timeScalar)+'\n')
    presetFile.write(f'Date:{listToText(renderer.date)}\n')
    presetFile.write(f'Collisions:{str(renderer.planetHandler.collisions)}\n')
    presetFile.close()
    split = title.split(':')
    presetInterface.addPreset([split[0], split[1]])

def deletePreset(preset): #Read all lines, identify the first one of a given preset, and stop writing lines until another preset is identified.
    presetFile = open('presets.txt', 'r')
    lines = presetFile.readlines()
    presetFile.close()
    presetFile = open('presets.txt', 'w')
    atPreset = False
    for line in lines:
        if line[:-1] != 'PRESET ' + preset:
            if line[:6] == 'PRESET':
                atPreset = False
            if not atPreset:
                presetFile.write(line)
        else:
            print('FOUND YOU!')
            atPreset = True
    presetFile.close()
    if preset.split(':') in presetInterface.elements:
        presetInterface.elements.remove(preset.split(':'))

def returnLine(body): #Returns the line that should be written to the text file for a given body
    if body.__class__.__name__ == 'Planet':
        return f'Planet:{body.name}:{listToText(body.position)}:{listToText(body.velocity)}:{listToText(body.colour)}:{str(body.radius)}:{str(body.mass)}:{str(body.surfaceTemp)}:{str(body.rotateSpeed)}\n'
    if body.__class__.__name__ == 'Sun':
        return f'Sun:{body.name}:{listToText(body.position)}:{listToText(body.velocity)}:{listToText(body.colour)}:{str(body.radius)}:{str(body.mass)}:{str(body.surfaceTemp)}:{str(body.rotateSpeed)}:{str(body.emissionFactor)}\n'

def textToList(string): #assumes a list of integers stored as a string, converts it to a list.
    returnString = string[1:-1]
    returnString = returnString.split(',')
    for x in range(len(returnString)):
        returnString[x] = float(returnString[x])
    return returnString

def listToText(list): #converts a list of integers into a string
    returnList = []
    for x in range(len(list)):
        returnList.append(float(str(round(list[x], 1))))
    return returnList

def scanForTitle(title):
    presetFile = open('presets.txt', 'r')
    presets = presetFile.readlines()
    keyTerm = 'PRESET '+title
    for line in presets:
        if line[:-1] == keyTerm:
            presetFile.close()
            return True
    presetFile.close()
    return False

#USE WINGDINGS FOR TEXT IMAGES!

#Handles all button presses: Every button's command code translates to a function performed in here.
def executeCommand(command):
    #cmdLine.newCommand(command)
    print(command)
    if command == 'exit':
        exit()
    elif command == 'newSystem':
        executeCommand('swapMain+Sim')
        initPresetV2('Test:A basic system.')
    elif command[:4] == 'swap': #Syntax: 'swap[Menu1]+[Menu2]'
        breakPoint = command.index("+")
        renderer.flipMenus(command[4:breakPoint], command[breakPoint+1:])
    elif command == 'inspectPlanet':
        renderer.inspectSelected()
    elif command[:4] == 'snap':
        if command[4:] == 'Side':
            renderer.smoothSnap(PI/2,0,0)
            cmdLine.newCommand('Side View')
        else:
            renderer.smoothSnap(0,0,0)
            cmdLine.newCommand('Top-down View')
    elif command[:4] == 'time':
        if command[4:] == 'Fast':
            renderer.speedUp()
            cmdLine.newCommand('Speed Up')
        elif command[4:] == 'Slow':
            renderer.slowDown()
            cmdLine.newCommand('Slowed Down')
        else:
            renderer.togglePause()
            if renderer.paused:
                cmdLine.newCommand('Paused')
            else:
                cmdLine.newCommand('Unpaused')
    elif command[-5:] == 'Focus':
        if command[:4] == 'prev':
            renderer.cycleFocus(1)
        else:
            renderer.cycleFocus(-1)
    elif command[:3] == 'new':
        if not renderer.adding:
            renderer.adding = 1
            renderer.tempBody = newBody(command[3:])
    elif command[:7] == 'presets':
        if command[7:] == 'Prev':
            presetInterface.prevPage()
        elif command[7:] == 'Next':
            presetInterface.nextPage()
    elif command[:4] == 'load':
        initPresetV2(command[4:])
        renderer.flipMenus('Presets', 'Sim')
    elif command == 'inspectPlanet':
        pass
    elif command == 'deletePlanet':
        renderer.deleteSelected()
    elif command == 'modeToggle':
        if renderer.viewMode == 'Rotate':
            renderer.viewMode = 'Move'
        else:
            renderer.viewMode = 'Rotate'
    elif command == 'clearTrails':
        renderer.clearTrails()
    elif command == 'clearSettings':
        renderer.clearSettings()
    elif command == 'prevMenu':
        renderer.prevMenu()
    elif command == 'save':
        systemName = saveInterface.elements[1].value
        systemDesc = saveInterface.elements[3].value
        writeToSave([systemName, systemDesc])
        renderer.flipMenus('Save', 'Main')
    elif command[:3] == 'del':
        deletePreset(command[3:])
    elif command == 'reset':
        initPresetV2(renderer.preset)
    elif command == 'blank' or command == 'none':
        pass
    else:
        cmdLine.newCommand('Command not recognised')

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
            tempBody = planetClasses.Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 1, 0, 1)
    tempBody.setAsTemp()
    planetHandler.addBody(tempBody)
    return tempBody

def updateAddingBody(tempBody, stage):
    if stage == 1:
        tempBody.position = [(pg.mouse.get_pos()[0]-camOffset[0]-550)*renderer.zoom/400+renderer.focus[0], (pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[1], renderer.focus[2]]
    if stage == 3:
        tempBody.position = [tempBody.position[0], tempBody.position[1],(pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[2]]

def updateAddingVelocity(tempBody, stage):
    if stage == 2:
        tempBody.velocity = np.divide(np.subtract([(pg.mouse.get_pos()[0]-camOffset[0]-550)*renderer.zoom/400+renderer.focus[0], (pg.mouse.get_pos()[1]-camOffset[1]-400)*renderer.zoom/400+renderer.focus[1], renderer.focus[2]], tempBody.position), 10)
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
    for x in range(3):
        tempBody.position[x] = round(tempBody.position[x], 4)
        tempBody.velocity[x] = round(tempBody.velocity[x], 4)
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
    return f'{int(np.floor(date[0]))}/{int(round(date[1]))}/{int(round(date[2]))}'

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

def strToBool(text):
    if text == 'True':
        return True
    else:
        return False


cmdLine = uiClasses.commandLine((550, 775), (255,0,0), False, False, '', 'Comic Sans MS', 30)
dateDisplay = uiClasses.text((1250,50), (255, 255, 255), False, False, getDisplayDate([1, 1, 2000]), 'Comic Sans MS', 40)
fpsDisplay = uiClasses.text((50,775), (255, 255, 255), False, False, 'FPS: Giggle', 'Comic Sans MS', 30)

mainMenu = initUI('Main Menu')
simInterface = initUI('Simulation Interface')
presetInterface = initUI('Preset Interface')
settingsInterface = initUI('Settings Interface')
inspecInterface = initUI('Planet Inspector')
saveInterface = initUI('Save Menu')
tutorialInterface = initUI('Tutorial')
simInterface.addElement(dateDisplay)
simInterface.addElement(fpsDisplay)


uiHandler = uiClasses.uiManager()
planetHandler = planetClasses.bodyManager()
renderer = masterRenderer(screenWidth, screenHeight, mainMenu, uiHandler, planetHandler)

settingsInterface.renderer = renderer


uiHandler.appendUIs([mainMenu, simInterface, presetInterface, settingsInterface, inspecInterface, saveInterface, tutorialInterface])

camOffset = [0,0,0]
transforming = False

while True:
    clock.tick(renderer.FPS)
    realFPS = 1000*(1/clock.get_time())
    fpsDisplay.text = f'FPS:{int(np.ceil(realFPS))}'
    for event in pg.event.get(): #Input Handling
        renderer.handleInput(event) #For input boxes specifically
        if event.type == pg.QUIT:
            exit()
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1: #Either increment planet adding process, or check for any buttons being pressed.
            if renderer.adding != False: 
                if planetClasses.withinSim(pg.mouse.get_pos(), 0):
                    nextStage(renderer.adding, renderer.tempBody)
                    renderer.adding += 1
                    if renderer.adding == 5:
                        renderer.smoothSnap(0,0,0)
                        finishBody(renderer.tempBody)
                        renderer.adding = False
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
                        renderer.targetZoom /= 1.2
                    if event.y == -1:
                        renderer.targetZoom *= 1.2
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_SPACE:
                executeCommand('timePause')
            if event.key == pg.K_f:
                renderer.setFocus(0)
    if transforming:
        xDiff = pg.mouse.get_pos()[0] - mouseStartCoord[0]
        yDiff = mouseStartCoord[1] - pg.mouse.get_pos()[1]
        if renderer.viewMode == 'Rotate':
            renderer.roll = currentAngles[1] + xDiff/ROTATESENSITIVITY
            renderer.pitch = currentAngles[0] + yDiff/ROTATESENSITIVITY
        else:
            camOffset[0] = currentCamOffset[0] + xDiff
            camOffset[1] = currentCamOffset[1] - yDiff
    if renderer.adding != False:
        if renderer.adding in (1, 3):
            updateAddingBody(renderer.tempBody, renderer.adding)
        elif renderer.adding in (2, 4):
            updateAddingVelocity(renderer.tempBody, renderer.adding)
    renderer.render()
    #print(pitch, roll, yaw)