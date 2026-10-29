#Class file for UI elements
import pygame as pg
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
    def render(self):
        for section in self.UIs:
            section.render()

class uiSection():
    def __init__(self,name, elements):
        self.name = name
        self.elements = elements
        self.visible = False
        self.clickableThings = ['tickBox', 'inputBox', 'button']
    def addElements(self):
        pass
    def render(self):
        if self.visible:
            for element in self.elements:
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

class uiElement():
    def __init__(self, position, colour, outlineColour, outlineStrength):
        self.position = position
        self.colour = colour
        self.outlineColour = outlineColour
        self.outlineStrength = outlineStrength
        self.visible = False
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
        screen.blit(renderFont.render(self.text, True, self.colour), self.position)

class image(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, image, size):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.image = pg.image.load(image)
        self.imageRect = self.image.get_rect()
        self.size = size
    def render(self):
        screen.blit(self.image, self.position, self.imageRect)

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
    def __init__(self, position, colour, outlineColour, outlineStrength, dimensions):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(position, dimensions)
        self.dimensions = dimensions
        self.clicked = False
    def detectClick(self):
        if self.rect.collidepoint(pg.mouse.get_pos()):
            self.clicked = not self.clicked
    def render(self):
        if self.clicked:
            renderColour = (0, 255,0)
        else:
            renderColour = self.colour            
        pg.draw.rect(screen, renderColour, self.rect)

class button(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, text, font, fontSize, fontColour, dimensions, buttonCommand):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(position, dimensions)
        self.text = text
        self.font = font
        self.fontSize = fontSize
        self.fontColour = fontColour
        self.dimensions = dimensions
        self.buttonCommand = buttonCommand
    def detectClick(self):
        if self.rect.collidepoint(pg.mouse.get_pos()):
            return(self.buttonProcess())
        else:
            return False
    def buttonProcess(self):
        return self.buttonCommand
    def render(self):
        renderFont = pg.font.SysFont(self.font, self.fontSize)
        if self.outlineColour != False:
            pg.draw.rect(screen, self.outlineColour, self.rect.inflate(self.outlineStrength,self.outlineStrength), self.outlineStrength)
        pg.draw.rect(screen, self.colour, self.rect)
        screen.blit(renderFont.render(self.text, True, self.fontColour), (self.position[0] + self.dimensions[0]/10, self.position[1]))
        

class inputBox(uiElement):
    def __init__(self, position, colour, outlineColour, outlineStrength, dimensions, format, unit):
        super().__init__(position, colour, outlineColour, outlineStrength)
        self.rect = Rect(position, dimensions)
        self.dimensions = dimensions
        self.format = format
        self.unit = unit
    def detectClick(self):
        if self.rect.collidepoint(pg.mouse.get_pos()):
            self.clicked = not self.clicked
    def updateText(self):
        pass
    def enterEdit(self):
        pass
    def exitEdit(self):
        pass

uiHandler = uiManager()

if __name__ == "__main__":
    testManager = uiManager()
    testText = text((800, 450), (255, 0, 255), False, False,'Test Text?!', 'Comic Sans MS', 30)
    testImage = image((100,100), False, False, False,"dr freal 2.png", 1000)
    testCircle = circle((300, 600), (255, 0, 100),  False, False, 40)
    testRect = rectangle((1000, 400), (0, 200, 44), False, False,(100, 400))
    testPoly = polygon((300, 0), (255,255,33), False, False,((30,30),(40,40),(80,100)))
    testTickBox = tickBox((800,500), (33,33,90), False, False,(10,10))
    testButton = button((1100, 200), (255, 255, 200), False, False,'Shoe stuff', 'Comic Sans Ms', 20, (30, 30,30), (100, 40), 'eat a shoe')
    testUI = uiSection([testText, testImage, testCircle, testRect, testPoly, testTickBox, testButton])
    testUI.show()
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                exit()
            if event.type == pg.MOUSEBUTTONDOWN:
                testUI.detectClicks()
        screen.fill((0,0,0))
        testUI.render()
        pg.display.flip()