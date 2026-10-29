#Class file for planet bodies
import pygame as pg
import numpy as np

pg.init()
screen = pg.display.set_mode((1400, 800))
clock = pg.time.Clock()

pi = np.pi

POSITIONSCALAR = 1
VELOCITYSCALAR = 60
RADIUSSCALAR = 400
MASSSCALAR = 1
ROTATESPEEDSCALAR = 1
POINTERSCALAR = 10
CENTRETENDSCALAR = 1000
FONTSCALAR = 1

class bodyManager():
    def __init__(self):
        self.bodies = []
    def addBody(self, body):
        self.bodies.append(body)
    def moveAll(self, FPS):
        for body in self.bodies:
            body.updatePosition(FPS)
    def calcAll(self, FPS):
        for body in self.bodies:
            body.updateVelocity(FPS, self.bodies)
    def trailAll(self, FPS):
        for body in self.bodies:
            body.updateTrail(FPS)
    def renderAll(self, focus, pitch, roll, yaw, zoom):
        for body in self.bodies:
            body.render(focus, pitch, roll, yaw, zoom)
    def returnObjects(self):
        return self.bodies
    def frameProcess(self, FPS, focus, pitch, roll, yaw, zoom):
        self.trailAll(FPS)
        self.calcAll(FPS)
        self.moveAll(FPS)
        self.renderAll(focus, pitch,roll, yaw, zoom)



class Body():
    def __init__(self, name, position, velocity, colour):
        self.name = name
        self.position = np.array(position, float)
        self.velocity= np.array(velocity, float)
        self.colour = colour
        self.radius = 1
        self.mass = 0
        self.trail = []
        self.trailTick = 0
    def updateVelocity(self, FPS, bodies):
        accel = [0,0,0]
        for body in bodies:
            mass = body.mass
            displacement = np.subtract(body.position, self.position)
            dist = np.linalg.norm(displacement)
            if dist != 0:
                dir = np.divide(displacement, dist**3)
                accelAdd = np.multiply(dir, mass/FPS*VELOCITYSCALAR)
                accel = np.add(accel, accelAdd)
        self.velocity = np.add(self.velocity, accel)
    def updatePosition(self, FPS):
        scaledVelocity = np.divide(self.velocity, FPS/VELOCITYSCALAR)
        self.position = np.add(self.position, scaledVelocity)
    def updateTrail(self, FPS):
        self.trailTick += 1
        if self.trailTick >= FPS / 10:
            self.trailTick = 0
            self.trail.append(Trail(self.position, self.radius/3, self.colour))
        for trail in self.trail:
            if trail.shrink(FPS) < 0:
                self.trail.pop(0)
                del trail
    def render(self,focus, pitch, roll, yaw, zoom):
        renderFont = pg.font.SysFont('Comic Sans MS', self.radius * FONTSCALAR)
        screen.blit(renderFont.render(self.name, True, (255,255,255)), alignText(self.radius, self.position))
        screenPos = realToScreen(self.position, focus, pitch, roll, yaw, zoom)
        if screenPos[2] > 0: #Objects should only be rendered if they would be visible.
            pg.draw.aacircle(screen, self.colour, screenPos[:2] , self.radius/screenPos[2]*RADIUSSCALAR)
            self.renderLine(focus, pitch, roll, yaw, zoom)
            for trail in self.trail:
                trail.render(focus, pitch, roll, yaw, zoom)
    def renderLine(self, focus, pitch, roll, yaw, zoom):
        startPos = realToScreen(self.position, focus, pitch, roll, yaw, zoom)[:2]
        scaledVelocity = np.multiply(self.velocity, POINTERSCALAR)
        endPos = realToScreen(np.add(self.position, scaledVelocity), focus, pitch, roll, yaw, zoom)[:2]
        pg.draw.aaline(screen, self.colour, startPos, endPos)
    def detectCollision(self):
        pass

class Planet(Body):
    def __init__(self, name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed):
        super().__init__(name, position, velocity, colour)
        self.radius = radius
        self.mass = mass
        self.surfaceTemp = surfaceTemp
        self.rotateSpeed = rotateSpeed
        self.moons = []
    def updateTemp(self):
        pass
    def addMoons(self):
        pass

class Sun(Planet):
    def __init__(self, name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed, emmisionFactor):
        super().__init__(name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed)
        self.emmisionFactor = emmisionFactor

class Trail():
    def __init__(self, position, size, colour):
        self.position = position
        self.size = size
        self.colour = colour
        self.shrinkFactor = size/3
    def shrink(self, FPS):
        self.size -= (self.shrinkFactor/FPS)
        return self.size
    def render(self, focus, pitch, roll, yaw, zoom):
        screenPos = realToScreen(self.position, focus, pitch, roll, yaw, zoom)
        if screenPos[2] > 0:
            pg.draw.aacircle(screen, self.colour, screenPos[:2] , np.ceil(self.size/screenPos[2]*RADIUSSCALAR))

def realToScreen(point, focus, pitch, roll, yaw, zoom): #Converts a 3D position to 2D
    screenPos = np.subtract(point, focus) #Translate point such that the point is centred around the focus point.
    screenPos = round(screenPos)
    screenPos = rotateAll(screenPos, pitch, roll, yaw) #Rotate about all three axis using the assigned pitch, roll and yaw.
    screenPos = persProject(screenPos, zoom)
    #screenPos = np.add(screenPos, getCameraPoint(focus, pitch, roll, yaw, zoom))
    screenPos = np.add(screenPos, [0,0,zoom])
    screenPos = centre(screenPos) #Finally, add (700,400) as this is the centre of the screen.
    return screenPos

def round(point):
    return np.round(point, 1)

def getRotMatrix(axis, degree):
    if axis == 'X':
        return np.matrix([[1, 0, 0], [0, np.cos(degree), -np.sin(degree)], [0, np.sin(degree), np.cos(degree)]], float)
    if axis == 'Y':
        return np.matrix([[np.cos(degree), 0, np.sin(degree)], [0,1,0], [(np.sin(degree) *  -1), 0, np.cos(degree)]], float)
    if axis == 'Z':
        return np.matrix([[np.cos(degree), -np.sin(degree), 0], [np.sin(degree), np.cos(degree), 0], [0, 0, 1]])

def rotateAll(point, pitch, roll, yaw):
    xMat = getRotMatrix('X', pitch)
    yMat = getRotMatrix('Y', roll)
    zMat = getRotMatrix('Z', yaw)
    return multiply(point, [xMat, yMat, zMat])

def multiply(point, matrices):
    returnMat = point
    for matrix in matrices:
        returnMat = np.matmul(returnMat, matrix)
    return [returnMat.item(0), returnMat.item(1), returnMat.item(2)]

def persProject(point, zoom): #Objects tend towards (0,0) the further you are from them. higher zoom here indicates higher distance.
    return np.divide(point, zoom/CENTRETENDSCALAR)

def centre(point):
    point[0] += 700
    point[1] += 400
    return point

def getCameraPoint(focus, pitch, roll, yaw, zoom): #zoom is distance, pitch, roll and yaw are direction. Focus is a translation.
    returnCoord = [0,0,zoom] #matrix steps directly back.
    returnCoord = rotateAll(returnCoord, pitch, roll, yaw)
    returnCoord = np.subtract(returnCoord, focus)
    print(returnCoord)
    #return [0, -356.48294402, -181.43844857]
    return returnCoord

def alignText(radius, position): #returns a coordinate where text would be rendered such that it is centred below a sphere of a certain radius and position
    pass

if __name__ == "__main__":
    FPS = 60
    zoom = 400
    focusPoint = [0,0,0]
    pitch, roll, yaw = 0, 0, 0
    planetManager = bodyManager()
    planetManager.addBody(Planet('Jim', [-100,0,0], [0,0,2], (255,0,255), 10, 0, 10, 10))
    planetManager.addBody(Planet('John', [0,0,0], [0,0,0], (255,255,0), 10, 400, 10, 10))
    planetManager.addBody(Planet('Janet', [100,0,0], [0,0,-2], (0,255,0), 10, 0, 10, 10))
    planetManager.addBody(Planet('Stephaniel', [0, -100, 0], [2,0,0], (0,0,255), 10, 0, 10, 10))
    planetManager.addBody(Planet('Jeffaniel', [0, 100, 0], [-2,0,0], (0,255,255), 10, 0, 10, 10))
    while True:
            clock.tick(FPS)
            #roll += 1/FPS
            #pitch += 1/FPS
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    exit()
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_w:
                        focusPoint[1] -= 10
                    if event.key == pg.K_s:
                        focusPoint[1] += 10
                    if event.key == pg.K_a:
                        focusPoint[0] -= 10
                    if event.key == pg.K_d:
                        focusPoint[0] += 10
                    if event.key == pg.K_i:
                        pitch += 0.1
                    if event.key == pg.K_o:
                        roll += 0.1
                    if event.key == pg.K_p:
                        yaw += 0.1
                    if event.key == pg.K_j:
                        pitch -= 0.1
                    if event.key == pg.K_k:
                        roll -= 0.1
                    if event.key == pg.K_l:
                        yaw -= 0.1
                    if event.key == pg.K_z:
                        zoom = np.round(zoom*1.5, 1)
                    if event.key == pg.K_x:
                        zoom = np.round(zoom/1.5, 1)
            screen.fill((0,0,0))
            planetManager.trailAll(FPS)
            planetManager.calcAll(FPS)
            planetManager.moveAll(FPS)
            planetManager.renderAll(focusPoint, pitch,roll,yaw, zoom)
            pg.display.flip()