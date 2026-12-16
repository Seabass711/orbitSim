#Class file for UI elements
import pygame as pg
import numpy as np
import random
from pygame.locals import *
pg.init()
screen = pg.display.set_mode((1400, 800))

class uiManager():
    def __init__(self):
        self.feed = []
        self.UIs = []
    def appendFeed(self, item):
        self.feed.append(item)
    def executeCommand(self):
        return self.feed.pop(0)
    def appendUIs(self, UIs):
        for ui in UIs:
            self.UIs.append(ui)
    def updateInspectionUI(self, body):
        for ui in self.UIs:
            if ui.name == 'Inspector':
                ui.matchToBody(body)
    def render(self):
        for section in self.UIs:
            section.render()
    def handleInput(self, input):
        for section in self.UIs:
            section.handleInput(input)

class uiSection():
    def __init__(self,name, elements):
        self.name = name
        self.elements = elements
        self.visible = False
        self.clickableThings = ['tickBox', 'inputBox', 'button']
    def addElement(self, element):
        self.elements.append(element)
    def render(self):
        if self.visible:
            for element in self.elements:
                if element.visible:
                    element.render()
    def detectClicks(self):
        returnFeed = []
        if self.visible:
            for element in self.elements:
                if type(element).__name__ in self.clickableThings:
                    returnCommand = element.detectClick()
                    if returnCommand != False:
                        returnFeed.append(returnCommand)
        if len(returnFeed) > 0:
            return returnFeed[0]
        else:
            return False
    def test(self):
        print ('Hello world...', self.name)
    def show(self):
        self.visible = True
        for element in self.elements:
            element.show()
    def hide(self):
        self.visible = False
        for element in self.elements:
            element.hide()
    def handleInput(self, input):
        for element in self.elements:
            if type(element).__name__ == 'inputBox':
                if element.clicked:
                    if element.handleInput(input):
                        pass
                    

class inspectionInterface(uiSection):
    def __init__(self, name, elements):
        super().__init__(name, elements)
    def matchToBody(self, body): #Match inspection UI to the selected body.
        self.body = body
        self.elements[1].text = body.name
        #elements[2] is the wireframe. Other elements referenced are the input boxes.
        self.elements[2].colour = body.colour
        self.elements[2].rotateSpeed = 0.02/body.rotateSpeed
        self.elements[2].radius = body.radius
        self.elements[2].targetZoom = 1/body.radius
        self.elements[2].zoom = self.elements[2].targetZoom
        self.elements[3].text = getHex(body.colour)
        self.elements[4].text = str(body.mass)
        self.elements[5].text = str(body.radius)
        self.elements[6].text = str(body.surfaceTemp)
        if body.rotateSpeed != 0:
            self.elements[7].text = str(body.rotateSpeed)
        else:
            self.elements[7].text = '1'
        self.elements[8].text = str(round(body.position[0], 4))
        self.elements[9].text = str(round(body.position[1]))
        self.elements[10].text = str(round(body.position[2]))
        self.elements[11].text = str(round(body.velocity[0]))
        self.elements[12].text = str(round(body.velocity[1]))
        self.elements[13].text = str(round(body.velocity[2]))
        if body.__class__.__name__ == 'Planet':
            self.elements[14].hide()
            self.elements[28].hide()
        else:
            self.elements[14].text = str(body.emissionFactor)
            self.elements[14].show()
            self.elements[28].show()
            print('FOOLISH')
        self.valuesToText()
    def valuesToText(self):
        for element in self.elements:
            if element.__class__.__name__ == 'inputBox':
                print(element.format)
                if element.format == 'Number' or element.format == 'posNumber': #Ensures the number '1' gets stored as '1', not '1.0' because this makes deleting characters feel irresponsive.
                    if round(float(element.text)) == float(element.text):
                        element.text = str(int(float(element.text)))
                element.value = element.text
    def updateWireframe(self): #Match the body to the input boxes.
        self.elements[1].value = self.elements[1].text
        self.body.name = self.elements[1].value
        self.elements[2].colour = getColour(self.elements[3].value)
        self.body.colour = getColour(self.elements[3].value)
        self.body.mass = round(float(self.elements[4].value))
        if 0.01< float(self.elements[5].value) < 100000: #Ensures radii that are too big/small cannot be set
            self.body.radius = np.ceil(float(self.elements[5].value))
            self.elements[2].radius = np.ceil(float(self.elements[5].value))
            self.elements[2].targetZoom = 1/np.ceil(float(self.elements[5].value))   
        self.body.surfaceTemp = float(self.elements[6].value)
        if float(self.elements[7].value) != 0: #Avoids div0 error
            self.body.rotateSpeed = float(self.elements[7].value)
            self.elements[2].rotateSpeed = 0.02/float(self.elements[7].value)
        self.body.position = [float(self.elements[8].value), float(self.elements[9].value), float(self.elements[10].value)]
        self.body.velocity = [float(self.elements[11].value), float(self.elements[12].value), float(self.elements[13].value)]
        if self.body.__class__.__name__ == 'Planet':
            pass
        else:
            self.body.emissionFactor = float(self.elements[14].value)
    def handleInput(self, input):
        for element in self.elements:
            if type(element).__name__ == 'inputBox':
                if element.clicked:
                    if element.handleInput(input):
                        self.updateWireframe()
    def render(self):
        if self.visible:
            self.elements[2].show()
            self.elements[2].render() #The wireframe must render behind other objects for the zoom to work.
            self.elements[2].hide()
            for element in self.elements:
                if element.visible:
                    element.render()
    def fixRadius(self):
        self.elements[2].radius = np.ceil(float(self.elements[5].value))
        self.elements[2].zoom = 1/np.ceil(float(self.elements[5].value))  
        self.elements[2].targetZoom = 1/np.ceil(float(self.elements[5].value))  

class presetsInterface(uiSection): #Handled a little differently due to dynamic adding/deleting of elements. Each 'Element' is a preset.
    def __init__(self, name, elements):
        super().__init__(name, elements)
        self.page = 1
        self.lastPage = int(np.ceil(len(self.elements)/3))
        print(self.lastPage)
        self.baseElements = []
        for x in range(100): #stars
            self.baseElements.append(circle((random.randint(0, 1400), random.randint(0, 800)), (255, 255, 255), False, False, 1))
        self.baseElements.append(text((325, 50), (255,255,255), False, False, 'Presets', 'Comic Sans MS', 70))
        self.baseElements.append(rectangle((200, 100), (25, 25, 25), False, False, (1000, 650)))
        self.baseElements.append(rectangle((200, 700), (75, 75, 75), False, False, (1000, 50)))
        self.baseElements.append(button((1125, 725), (50, 50, 50), False, False, '<', 'arial', 40, (255, 255, 255), (50, 50), 'presetsPrev'))
        self.baseElements.append(button((1175, 725), (50, 50, 50), False, False, '>', 'arial', 40, (255, 255, 255), (50, 50), 'presetsNext'))
        self.baseElements.append(button((1300, 725), (50, 50, 50), False, False, 'Back', 'Comic Sans MS', 30, (255, 200, 200), (100, 50), 'swapPresets+Main'))
        self.baseElements.append(text((700, 725), (255,255,255), False, False, 'Page 1 of 1', 'Comic Sans MS', 30))
        self.dynamElements = []
    def addPreset(self, preset):
        self.elements.append(preset)
        self.lastPage = int(np.ceil(len(self.elements)/3))
    def render(self): #Split into 3 presets at a time. 
        if self.visible:
            self.baseElements[-1].text = f'Page {str(self.page)} of {str(self.lastPage)}'
            for baseElement in self.baseElements:
                baseElement.render()
            startIndex = 3*(self.page-1)
            if len(self.elements) < 3*self.page: #Generates a list of 3 preset names.
                renderedPresets = [['Blank', 'An empty system.'], ['Blank', 'An empty system.'], ['Blank', 'An empty system.']]
                for x in range(3):
                    if len(self.elements) > 3*(self.page-1) + x:
                        renderedPresets[x] = self.elements[3*(self.page-1) + x]
            else:
                renderedPresets = self.elements[startIndex:startIndex+3]
            self.updateDynamElements(renderedPresets)
            for element in self.dynamElements:
                element.render()
    def updateDynamElements(self, names):
        self.dynamElements = []
        for x in range(3):
            self.dynamElements.append(rectangle((200, 100+200*x), (30+10*x, 30+10*x, 30+10*x), False, False, (1000, 200)))
            self.dynamElements.append(text((700, 125+200*x), (255,255,255), False, False, names[x][0], 'Comic Sans MS', 40))
            self.dynamElements.append(text((700, 175+200*x), (255,255,255), False, False, names[x][1], 'Comic Sans MS', 20))
            self.dynamElements.append(button((1100, 275+200*x), (75, 75, 75), False, False, 'Load', 'Comic Sans MS', 40, (255, 255, 255), (200, 50), 'load'+names[x][0]+':'+names[x][1]))
            self.dynamElements.append(button((225, 275+200*x), (75, 75, 75), False, False, '3', 'wingdings2', 40, (255, 255, 255), (50, 50), 'del'+names[x][0]+':'+names[x][1]))
    def prevPage(self):
        self.page -= 1
        if self.page <= 0:
            print(self.lastPage)
            self.page = self.lastPage
    def nextPage(self):
        self.page  += 1
        if self.page > self.lastPage:
            self.page = 1
    def show(self):
        self.visible = True
        self.page = 1
    def hide(self):
        self.visible = False
    def detectClicks(self):
        returnFeed = []
        if self.visible:
            for element in self.baseElements+self.dynamElements:
                if type(element).__name__ in self.clickableThings:
                    returnCommand = element.detectClick()
                    if returnCommand != False:
                        returnFeed.append(returnCommand)
        if len(returnFeed) > 0:
            return returnFeed[0]
        else:
            return False

class settingsInterface(uiSection): #Needs to pass variables back to the renderer, so a few extra functions are needed.
    def __init__(self, name, elements, type):
        super().__init__(name, elements)
        self.type = type #1 is from the main menu, 2 is from the sim.
    def matchValues(self): #Sets the inputBoxes to match the sim values
        self.elements[106].text = str(self.renderer.FPS)
        self.elements[107].text = str(self.renderer.planetHandler.collisions)
        self.elements[107].altText = str(not self.renderer.planetHandler.collisions)
        self.elements[107].clicked = False
        self.elements[108].text = str(self.renderer.planetHandler.trailDur)
        self.elements[109].text = str(self.renderer.planetHandler.trailFreq)
        self.elements[110].text = str(self.renderer.planetHandler.smoothing)
        self.elements[110].altText = str(not self.renderer.planetHandler.smoothing)
        self.elements[110].clicked = False
        self.elements[111].text = str(self.renderer.planetHandler.velIndicators)
        self.elements[111].altText = str(not self.renderer.planetHandler.velIndicators)
        self.elements[111].clicked = False
        self.elements[112].text = str(self.renderer.planetHandler.nameIndicators)
        self.elements[112].altText = str(not self.renderer.planetHandler.nameIndicators)
        self.elements[112].clicked = False
        self.elements[113].text = convertFromDate(self.renderer.date)
        print(self.elements[111].text, self.elements[111].altText)
        self.valuesToText()
    def updateRenderer(self): #Sets the sim values to match the inputBoxes
        self.renderer.FPS = float(self.elements[106].value)
        self.renderer.planetHandler.collisions = textToBool(self.elements[107].returnCurrentText())
        self.renderer.planetHandler.trailDur = float(self.elements[108].value)
        self.renderer.planetHandler.trailFreq = float(self.elements[109].value)
        self.renderer.planetHandler.smoothing = textToBool(self.elements[110].returnCurrentText())
        self.renderer.planetHandler.velIndicators = textToBool(self.elements[111].returnCurrentText())
        self.renderer.planetHandler.nameIndicators = textToBool(self.elements[112].returnCurrentText())
        self.renderer.date = convertToDate(self.elements[113].text)
    def hide(self):
        self.visible = False
        for element in self.elements:
            element.hide()
        self.updateRenderer()
    def show(self):
        self.visible = True
        for element in self.elements:
            element.show()
        self.matchValues()
    def setRenderer(self, renderer):
        self.renderer = renderer
    def valuesToText(self):
        for element in self.elements:
            if element.__class__.__name__ == 'inputBox':
                print(element.format)
                if element.format == 'Number' or element.format == 'posNumber': #Ensures the number '1' gets stored as '1', not '1.0' because this makes deleting characters feel irresponsive.
                    if round(float(element.text)) == float(element.text):
                        element.text = str(int(float(element.text)))
                element.value = element.text

class uiElement():
    def __init__(self, position, colour, outlineColour, outlineStrength):
        self.position = position
        self.colour = colour
        self.outlineColour = outlineColour
        self.outlineStrength = outlineStrength
        self.visible = True
    def show(self):
        self.visible = True
    def hide(self):
        self.visible = False

class text(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, font, size):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.text = text
        self.font = font
        self.size = size
    def render(self):
        renderFont = pg.font.SysFont(self.font, self.size)
        renderText = renderFont.render(self.text, True, self.colour)
        rect = renderText.get_rect(center = self.position)
        screen.blit(renderText, rect)

class commandLine(text):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, font, size):
        super().__init__(position, colour, outlineColour, outlineStrength, text, font, size)
        self.strength = 2
        self.decay = 0.01
    def newCommand(self, command):
        if command != None:
            self.text = command
            self.strength = 2
    def getColour(self):
        if self.strength >= 1:
            return self.colour
        else:
            return (round(self.colour[0]*self.strength), round(self.colour[1]*self.strength), round(self.colour[2]*self.strength))
    def render(self):
        self.strength -= self.decay
        if self.strength > 0:
            renderFont = pg.font.SysFont(self.font, self.size)
            renderText = renderFont.render(self.text, True, self.getColour())
            rect = renderText.get_rect(center = self.position)
            screen.blit(renderText, rect)        

class image(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, image, size):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.image = pg.image.load(image)
        self.imageRect = self.image.get_rect()
        self.size = size
        self.centredPos = [position[0],position[1]]
        self.centredPos[0] -= self.imageRect[2]/2
        self.centredPos[1] -= self.imageRect[3]/2
    def render(self):
        screen.blit(self.image, self.centredPos, self.imageRect)

class circle(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, radius):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.radius = radius
    def render(self):
        pg.draw.aacircle(screen, self.colour, self.position, self.radius)

class rectangle(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, dimensions):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.dimensions = dimensions
        self.rect = Rect(position, dimensions)
    def render(self):
        pg.draw.rect(screen, self.colour, self.rect)

class polygon(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, points):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.points = points
    def render(self):
        pg.draw.polygon(screen, self.colour, self.points)

class tickBox(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, altText, font, fontSize, fontColour, dimensions, tickCommand):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(((position[0] - dimensions[0]/2), (position[1] - dimensions[1]/2)), dimensions)
        self.text = text
        self.altText = altText
        self.font = font
        self.fontSize = fontSize
        self.fontColour = fontColour
        self.dimensions = dimensions
        self.tickCommand = tickCommand
        self.clicked = False
    def detectClick(self):
        if self.rect.collidepoint(pg.mouse.get_pos()):
            self.clicked = not self.clicked
            return self.tickCommand
        else:
            return False
    def render(self):
        if self.clicked:
            renderText = self.altText
        else:
            renderText = self.text            
        if self.outlineColour != False:
            pg.draw.rect(screen, self.outlineColour, self.rect.inflate(self.outlineStrength,self.outlineStrength), self.outlineStrength)
        pg.draw.rect(screen, self.colour, self.rect)
        renderFont = pg.font.SysFont(self.font, self.fontSize)
        renderText = renderFont.render(renderText, True, self.fontColour)
        rect = renderText.get_rect(center = self.position)
        screen.blit(renderText, rect)
    def returnCurrentText(self):
        if self.clicked:
            return self.altText
        else:
            return self.text

class button(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, font, fontSize, fontColour, dimensions, buttonCommand):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(((position[0] - dimensions[0]/2), (position[1] - dimensions[1]/2)), dimensions)
        self.text = text
        self.font = font
        self.fontSize = fontSize
        self.fontColour = fontColour
        self.dimensions = dimensions
        self.buttonCommand = buttonCommand
    def detectClick(self): #Returns its assigned command string to the uiManager if clicked.
        if self.rect.collidepoint(pg.mouse.get_pos()):
            return(self.buttonProcess())
        else:
            return False
    def buttonProcess(self):
        return self.buttonCommand
    def render(self):
        if self.outlineColour != False:
            pg.draw.rect(screen, self.outlineColour, self.rect.inflate(self.outlineStrength,self.outlineStrength), self.outlineStrength)
        pg.draw.rect(screen, self.colour, self.rect)
        renderFont = pg.font.SysFont(self.font, self.fontSize)
        renderText = renderFont.render(self.text, True, self.fontColour)
        rect = renderText.get_rect(center = self.position)
        screen.blit(renderText, rect)

#Formats
#Colour: 0-9, A-F
#posNumber: 0-9, .
#Number: 0-9, ., -
#String: any
#Date: 0-9, /

class inputBox(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, font, fontSize, fontColour,  dimensions, format, unit):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(((position[0] - dimensions[0]/2), (position[1] - dimensions[1]/2)), dimensions)
        self.font = font
        self.baseFontSize = fontSize
        self.fontSize = fontSize
        self.fontColour = fontColour
        self.dimensions = dimensions
        self.format = format
        self.unit = unit
        self.text = text
        self.value = text
        self.clicked = False
        self.textScalar = 0.973
        self.baseScalar = (1/self.textScalar)**7
    def detectClick(self):
        if self.rect.collidepoint(pg.mouse.get_pos()):
            self.clicked = True
            return 'blank'
        else:
            self.clicked = False
            self.text = self.value
            return False
    def handleInput(self, input):
        if input.type == pg.KEYDOWN:
            if input.key == pg.K_RETURN:
                if self.updateValue():
                    self.clicked = False
                    return True
            elif input.key == pg.K_BACKSPACE:
                if len(self.text) > 0:
                    if self.format == 'Number':
                        self.text = self.text[:-1]
                    else:
                        self.text = self.text[:-1]
            else:
                if self.format == 'String':
                    self.text += input.unicode
                elif input.unicode in formatToChars[self.format]:
                    if input.unicode == '.' and (self.format == 'Number' or self.format == 'posNumber'):
                        if '.' not in self.text and (self.text != '' and self.text != '-'):
                            self.text += input.unicode
                    elif input.unicode == '-':
                        if len(self.text) == 0:
                            self.text += input.unicode
                    else:
                        self.text += input.unicode
            return False
    def updateValue(self):
        if self.format == 'Colour':
            if len(self.text) == 6:
                self.value = self.text
                return True
            else:
                self.text = self.value
                return False
        elif self.format == 'Number' or self.format == 'posNumber':
            if self.text == '.' or self.text == '-' or len(self.text) == 0:
                self.text = self.value
                return False
            else:
                self.value = self.text
                return True
        elif self.format == 'Date':
            if validDate(self.text):
                self.value = self.text
                return True
            else:
                self.text = self.value
                return False
        else:
            if len(self.text) != 0:
                self.value = self.text
                return True
            else:
                self.text = self.value
                return False
    def render(self):
        if self.clicked:
            pg.draw.rect(screen, (255,255,255), self.rect.inflate(self.outlineStrength,self.outlineStrength), self.outlineStrength)
        pg.draw.rect(screen, self.colour, self.rect)
        if self.format == 'Number' or self.format == 'posNumber':
            if len(self.text) == 0:
                fullText = ''
            elif self.text == '-':
                fullText = '-'
            else:
                fullText =str(round(float(self.text), 100))
        else:
            fullText = self.text
        fullText = fullText + self.unit
        renderFont = pg.font.SysFont(self.font, round(self.fontSize*(self.textScalar**len(fullText))*self.baseScalar))
        renderText = renderFont.render(fullText, True, self.fontColour)
        rect = renderText.get_rect(center = self.position)
        screen.blit(renderText, rect)

formatToChars = {
    'Colour': ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F', 'a', 'b', 'c', 'd', 'e', 'f'],
    'posNumber': ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.'],
    'Number' : ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '-'],
    'Date' : ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '/']
}

def getColour(b16):
    return (int(b16[0:2], 16), int(b16[2:4], 16), int(b16[4:], 16))

def getHex(colour):
    ret = ''
    for n in range(3):
        hexVal = hex(round(colour[n]))[2:]
        if len(hexVal) == 1:
            ret += '0'+hexVal
        else:
            ret += hexVal
    return ret

def convertToDate(text):
    date = text.split('/')
    for x in range(3):
        date[x] = round(float(date[x]))
    return date
def convertFromDate(date):
    print(date)
    return f'{int(np.floor(date[0]))}/{int(date[1])}/{int(date[2])}'

def validDate(text):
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
    date = text.split('/')
    print(date)
    if len(date) == 3:
        for x in range(3):
            if date[x] == '':
                return False
            else:
                date[x] = int(date[x])
        if 1 <= date[1] <= 12 and date[1] % 1 == 0:
            daysInMonth = monthToDays[date[1]]
        else:
            return False
        if date[2] >= 0 and date[2] % 1 == 0:
            year = date[2]
        else:
            return False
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
        if 1<=date[0]<=daysInMonth and date[0] % 1 == 0:
            return True
        else:
            return False
    else:
        return False

def textToBool(text):
    if text == 'True':
        return True
    else:
        return False

uiHandler = uiManager()

if __name__ == "__main__":
    testManager = uiManager()
    testText = text((800, 450), (255, 0, 255), False, False,'Test Text?!', 'Comic Sans MS', 30)
    testImage = image((100,100), False, False, False,"dr freal 2.png", 1000)
    testCircle = circle((300, 600), (255, 0, 100),  False, False, 40)
    testRect = rectangle((1000, 400), (0, 200, 44), False, False,(100, 400))
    testPoly = polygon((300, 0), (255,255,33), False, False,((30,30),(40,40),(80,100)))
    testTickBox = tickBox((800,500), (203,203,90), False, False,'shoe', 'shoe2', 'Comic Sans MS', 30, (255,255,255), (100,100), 'toggle shoe')
    testButton = button((1100, 200), (255, 255, 200), False, False,'Shoe stuff', 'Comic Sans Ms', 20, (30, 30,30), (100, 40), 'eat a shoe')
    testInputBox = inputBox((1250, 50), (50, 50, 50), False, 8, 'Comic Sans MS', 30, (255,255,255), (200,50), 'Normal', '', '')
    testUI = uiSection('giggle', [testText, testImage, testCircle, testRect, testPoly, testTickBox, testButton, testInputBox])
    testManager.appendUIs([testUI])
    testUI.show()
    while True:
        for event in pg.event.get():
            testManager.handleInput(event)
            if event.type == pg.QUIT:
                exit()
            if event.type == pg.MOUSEBUTTONDOWN:
                testUI.detectClicks()
        screen.fill((0,0,0))
        testUI.render()
        pg.display.flip()