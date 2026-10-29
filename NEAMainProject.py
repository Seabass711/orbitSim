import pygame as pg
from pygame.locals import *
from sys import exit
import random
import planetClasses
import uiClasses
import numpy as np

pg.init()

screenWidth = 1400
screenHeight = 800
uiHandler = uiClasses.uiManager()

clock = pg.time.Clock()

FPS = 60

class masterRenderer():
    def __init__(self, width, height, startUI, uiHandler, planetHandler):
        self.screen = pg.display.set_mode((width, height))
        self.currentUI = startUI
        self.uiHandler = uiHandler
        self.planetHandler = planetHandler
        startUI.show()
    def render(self): #renders the visible UIs, as well as the planets or wireframes given the correct scene.
        self.screen.fill((0,0,0))
        if self.currentUI.name == 'Sim':
            self.planetHandler.frameProcess(FPS, focus, pitch, roll, yaw, zoom)
        self.uiHandler.render()
        pg.display.flip()
    def flipMenus(self, menu1, menu2):
        for ui in self.uiHandler.UIs:
            if ui.name == menu1:
                ui.hide()
            if ui.name == menu2:
                ui.show()
                self.currentUI = ui

#Initialising all UIs: For each subfunction, return a 'uiSection' object which can then be finely controlled
def initUI(UI):
    elements = []
    if UI == 'Main Menu':
        for x in range(100): #stars
            elements.append(uiClasses.circle((random.randint(0, screenWidth), random.randint(0, screenHeight)), (255, 255, 255), False, False, 1))
        elements.append(uiClasses.image((480, 100), False, False, False, 'mainBanner.png', 13)) #main banner
        elements.append(uiClasses.button((550, 300), (0, 0, 0), (255, 255, 255), 8, 'New System', 'Comic Sans MS', 40, (255, 255, 255), (300, 60), 'SwapMain+Sim')) #New system
        elements.append(uiClasses.button((600, 400), (0, 0, 0), (255, 255, 255), 8, 'Presets', 'Comic Sans MS', 40, (255, 255, 255), (200, 60), 'SwapMain+Presets')) #Presets menu
        elements.append(uiClasses.button((600, 500), (0, 0, 0), (255, 255, 255), 8, 'Options', 'Comic Sans MS', 40, (255, 255, 255), (200, 60), 'SwapMain+Settings')) #Options Menu
        elements.append(uiClasses.button((1250, 700), (0, 0, 0), (255, 255, 255), 8, 'Exit', 'Comic Sans MS', 40, (255, 255, 255), (100, 60), 'Exit')) #Exit
        return uiClasses.uiSection('Main',elements)
    if UI == 'Simulation Interface':
        elements.append(uiClasses.text((400,400), (255,255,255), False, False, "You're in the simulation...", 'Comic Sans MS', 40))
        return uiClasses.uiSection('Sim',elements)
    if UI == 'Preset Interface':
        elements.append(uiClasses.text((400,400), (255,255,255), False, False, "You're in the presets...", 'Comic Sans MS', 40))
        return uiClasses.uiSection('Presets',elements)
    if UI == 'Settings Interface':
        elements.append(uiClasses.text((400,400), (255,255,255), False, False, "You're in the settings...", 'Comic Sans MS', 40))
        return uiClasses.uiSection('Settings',elements)

#Handles all button presses: Every button's command code translates to a function performed in here
def executeCommand(command):
    if command == 'Exit':
        exit()
    if command[:4] == 'Swap': #Syntax: 'Swap[Menu1]+[Menu2]'
        breakPoint = command.index("+")
        renderer.flipMenus(command[4:breakPoint], command[breakPoint+1:])

mainMenu = initUI('Main Menu')
simInterface = initUI('Simulation Interface')
presetInterface = initUI('Preset Interface')
settingsInterface = initUI('Settings Interface')

uiHandler.appendUIs([mainMenu, simInterface, presetInterface, settingsInterface])
planetHandler = planetClasses.bodyManager()
planetHandler.addBody(planetClasses.Planet('Jim', [-100,0,0], [0,1,0], (255,0,255), 10, 100, 10, 10))
planetHandler.addBody(planetClasses.Planet('John', [0,0,0], [0,0,0], (255,255,0), 10, 100, 10, 10))
planetHandler.addBody(planetClasses.Planet('Janet', [100,0,0], [0,-1,0], (0,255,0), 10, 100, 10, 10))

renderer = masterRenderer(screenWidth, screenHeight, mainMenu, uiHandler, planetHandler)

focus = [0,0,-400]
pitch, roll, yaw = 0,0,0
zoom = 1

while True:
    clock.tick(FPS)
    for event in pg.event.get():
        if event.type == pg.QUIT:
            exit()
        if event.type == pg.MOUSEBUTTONDOWN:
            newCommand = mainMenu.detectClicks()
            if newCommand != False:
                uiHandler.appendFeed(newCommand)
                executeCommand(uiHandler.executeCommand())
    #screen.fill((0,0,0))
    renderer.render()