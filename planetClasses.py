#Class file for planet bodies
import pygame as pg
import numpy as np
import random

pg.init()
screen = pg.display.set_mode((1400, 800))
clock = pg.time.Clock()

pi = np.pi

POSITIONSCALAR = 1
VELOCITYSCALAR = 60
RADIUSSCALAR = 400
MASSSCALAR = 75
ROTATESPEEDSCALAR = 1
POINTERSCALAR = 10
CENTRETENDSCALAR = 1000
FONTSCALAR = 20
ZOOMSCALAR = 400

class bodyManager():
    def __init__(self):
        self.bodies = []
        self.smoothing = True
        self.trailFreq = 5
        self.trailDur = 5
        self.velIndicators = True
        self.nameIndicators = True
        self.collisions = True
    def addBody(self, body):
        self.bodies.append(body)
    def clearBodies(self):
        self.bodies = []
    def clearTrails(self):
        for body in self.bodies:
            body.clearTrail()
    def moveAll(self, FPS):
        for body in self.bodies:
            if not body.adding:
                body.updatePosition(FPS)
    def calcAll(self, FPS):
        for body in self.bodies:
            if not body.adding:
                body.updateVelocity(FPS, self.bodies)
    def collideAll(self, FPS):
        for body in self.bodies:
            if not body.adding:
                body.detectCollisions(FPS, self.bodies)
    def trailAll(self, FPS):
        for body in self.bodies:
            if not body.adding:
                body.updateTrail(FPS, self.trailDur, self.trailFreq)
    def renderAll(self, focus, pitch, roll, yaw, zoom, camOffset):
        renderQueue = []
        for body in self.bodies:
            renderQueue.append(body)
            returnTrail = body.returnTrail()
            if returnTrail != None:
                renderQueue += (body.returnTrail())
        renderQueue.sort(key = getZ, reverse = True)
        for item in renderQueue:
            item.render(focus, pitch, roll, yaw, zoom, camOffset, self.trailDur, self.trailFreq, self.velIndicators, self.nameIndicators)
    def smoothAll(self):
        for body in self.bodies:
            body.smooth()
    def pitchAll(self, pitches):
        for x in range(len(self.bodies)):
            tiltedPos = rotateAll(self.bodies[x].position, 0, np.deg2rad(pitches[x]), 0)
            tiltedVel = rotateAll(self.bodies[x].velocity, np.deg2rad(pitches[x]), 0, 0)
            self.bodies[x].position = tiltedPos
            self.bodies[x].velocity = tiltedVel
    def returnObjects(self):
        return self.bodies
    def frameProcess(self, FPS, focus, pitch, roll, yaw, zoom, camOffset):
        self.trailAll(FPS)
        if self.collisions:
            self.collideAll(FPS)
        self.calcAll(FPS)
        if self.smoothing:
            self.smoothAll()
        self.moveAll(FPS)
        self.renderAll(focus, pitch,roll, yaw, zoom, camOffset)
    def sortBodies(self):
        self.bodies.sort(key = getZ)
    def detectClicks(self, mPos):
        returnBody = False
        for body in self.bodies:
            if body.detectClick(mPos):
                returnBody = body
        for body in self.bodies:
            if body != returnBody:
                body.selected = False
        return returnBody
    def replaceNewest(self, body):
        self.bodies[-1] = body
    def deleteSelected(self):
        for body in self.bodies:
            if body.selected:
                self.bodies.remove(body)
                del body
    def returnSelected(self):
        for body in self.bodies:
            if body.selected:
                return body
        return False
    def selectRecent(self):
        self.bodies[-1].selected = True
    def returnRecent(self):
        if len(self.bodies) != 0:
            return self.bodies[-1]
        else:
            return Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 0, 0, 0)
    def deselectAll(self):
        for body in self.bodies:
            body.selected = False
    def toggleSmooth(self):
        self.smoothing = not self.smoothing

class Body():
    def __init__(self, name, position, velocity, colour):
        self.name = name
        self.position = np.array(position, float)
        self.velocity= np.array(velocity, float)
        self.colour = colour
        self.radius = 1
        self.mass = 0
        self.trail = []
        self.moons = []
        self.trailTick = 0
        self.selected = False
        self.adding = False
        self.screenPos = [0,0,-100]
    def updateVelocity(self, FPS, bodies):
        accel = [0,0,0]
        for body in bodies:
            if body.adding != True and body != self and getDist(body.position, self.position) >= body.radius + self.radius:
                mass = body.mass * MASSSCALAR
                displacement = np.subtract(body.position, self.position)
                dist = getDist(self.position, body.position)  
                dir = np.divide(displacement, dist**3)
                accelAdd = np.multiply(dir, mass/FPS*VELOCITYSCALAR)
                accel = np.add(accel, accelAdd)
        self.velocity = np.add(self.velocity, accel)
    def detectCollisions(self, FPS, bodies):
        for body in bodies:
            if body.adding != True and body != self:
                dist = getDist(self.position, body.position)
                if dist < self.radius + body.radius: #Checks if they are overlapping
                    print(self.name, 'has collided with', body.name)
                    self.doCollision(body, FPS)            
    def updatePosition(self, FPS):
        scaledVelocity = np.divide(self.velocity, FPS/VELOCITYSCALAR)
        self.position = np.add(self.position, scaledVelocity)
    def nextPosition(self):
        scaledVelocity = np.divide(self.velocity, FPS/VELOCITYSCALAR)
        return np.add(self.position, scaledVelocity)
    def updateTrail(self, FPS, trailDur, trailFreq):
        self.trailTick += 1
        if self.trailTick >= FPS / trailFreq:
            self.trailTick = 0
            self.trail.append(Trail(self.position, self.radius/3, self.colour))
        for trail in self.trail:
            if trail.shrink(FPS, trailDur) <= 0:
                self.trail.pop(0)
                del trail
    def returnTrail(self):
        if len(self.trail) != 0:
            return self.trail
    def clearTrail(self):
        if len(self.trail) != 0:
            for x in range(len(self.trail)):
                trail = self.trail[0]
                self.trail.pop(0)
                del trail
    def render(self,focus, pitch, roll, yaw, zoom, camOffset, trailDur, trailFreq, velIndicators, nameIndicators):
        self.screenPos = realToScreen(self.position, focus, pitch, roll, yaw, zoom, camOffset)
        if self.screenPos[2] > 0: #Objects should only be rendered if they would be visible.
            if self.selected:
                pg.draw.aacircle(screen, (255,255,255), self.screenPos[:2] , np.ceil(self.radius/self.screenPos[2]*RADIUSSCALAR*1.1 + 1))
            pg.draw.aacircle(screen, self.colour, self.screenPos[:2] , np.ceil(self.radius/self.screenPos[2]*RADIUSSCALAR))
            if nameIndicators:
                self.renderText()
            if velIndicators:
                self.renderLine(focus, pitch, roll, yaw, zoom, camOffset)
    def renderLine(self, focus, pitch, roll, yaw, zoom, camOffset):
        scaledVelocity = np.multiply(self.velocity, POINTERSCALAR)
        endPos = realToScreen(np.add(self.position, scaledVelocity), focus, pitch, roll, yaw, zoom, camOffset)
        if endPos[2] < 0:
            difference = np.add(-endPos[:2], self.screenPos[:2])
            pg.draw.aaline(screen, self.colour, self.screenPos[:2], np.add(self.screenPos[:2], difference))
        else:
            pg.draw.aaline(screen, self.colour, self.screenPos[:2], endPos[:2])
    def renderText(self):
        renderFont = pg.font.SysFont('Comic Sans MS', FONTSCALAR)
        text = renderFont.render(self.name, True, (255,255,255))
        rect = text.get_rect(center=(self.screenPos[0], self.screenPos[1] + self.radius/self.screenPos[2]*RADIUSSCALAR + 10))
        screen.blit(text, rect)
    def detectClick(self, pos):
        mouseDisp = np.subtract(self.screenPos[:2], pos)
        mouseDist = np.linalg.norm(mouseDisp)
        if mouseDist < self.radius/self.screenPos[2]*RADIUSSCALAR:
            self.selected = True
            return True
    def doCollision(self, body, FPS):
        bounce(self, body, 1, FPS)
    def setAsTemp(self):
        self.adding = True
    def addMoon(self, name, radius, colour, orbitSpeed, orbitDist):
        self.moons.append(Moon(name, radius, colour, orbitSpeed, orbitDist))
    def smooth(self): #Should round all the planet's figures to a certain accuracy. This is to avoid weird errors with math causing 'stable' systems to break.
        self.velocity = np.round(self.velocity, 4)

class Planet(Body):
    def __init__(self, name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed):
        super().__init__(name, position, velocity, colour)
        self.radius = radius
        self.mass = mass
        self.surfaceTemp = surfaceTemp
        self.rotateSpeed = rotateSpeed

class Sun(Planet):
    def __init__(self, name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed, emissionFactor):
        super().__init__(name, position, velocity, colour, radius, mass, surfaceTemp, rotateSpeed)
        self.emissionFactor = emissionFactor

class Moon():
    def __init__(self, name, radius, colour, orbitSpeed, orbitDist):
        self.name = name
        self.radius = radius
        self.colour = colour
        self.orbitSpeed = orbitSpeed
        self.orbitDist = orbitDist

class Trail():
    def __init__(self, position, size, colour):
        self.position = position
        self.size = size
        self.startSize = size
        self.colour = colour
        self.shrinkFactor = size/5
        self.screenPos = [0,0,-100]
        self.FPS = 30
    def shrink(self, FPS, trailDur):
        if trailDur == 0:
            self.size = 0
        else:
            self.shrinkFactor = self.startSize/trailDur
            self.size -= (self.shrinkFactor/FPS)
        self.FPS = FPS
        return self.size
    def render(self, focus, pitch, roll, yaw, zoom, camOffset, trailDur, trailFreq, velIndicators, nameIndicators):
        self.screenPos = realToScreen(self.position, focus, pitch, roll, yaw, zoom, camOffset)
        if self.screenPos[2] > 0 and self.size < self.startSize - self.shrinkFactor/self.FPS:
            pg.draw.aacircle(screen, self.colour, self.screenPos[:2] , np.ceil(self.size/self.screenPos[2]*RADIUSSCALAR))

def realToScreen(point, focus, pitch, roll, yaw, zoom, camOffset): #Converts a 3D position to 2D
    screenPos = np.subtract(point, focus) #Translate point such that the point is centred around the focus point.
    screenPos = round(screenPos)
    screenPos = rotateAll(screenPos, pitch, roll, yaw) #Rotate about all three axis using the assigned pitch, roll and yaw.
    #screenPos = persProject(screenPos, zoom)
    #screenPos = np.add(screenPos, getCameraPoint(focus, pitch, roll, yaw, zoom))
    screenPos = np.add(screenPos, [0,0,zoom])
    screenPos[:2] = np.divide(screenPos[:2], screenPos[2]/ZOOMSCALAR)
    screenPos = centre(screenPos, False) #Finally, add (500,400) as this is the centre of the displayed area, or (700,400) if the sidebar is not visible.
    screenPos = np.add(screenPos, camOffset)
    return screenPos

def round(point):
    return np.round(point, 1)

def getRotMatrix(axis, degree):
    c = np.cos(degree)
    s = np.sin(degree)
    if axis == 'X':
        return np.matrix([[1, 0, 0],
                          [0, c, -s],
                          [0, s, c]],
                         float)
    if axis == 'Y':
        return np.matrix([[c, 0, s],
                          [0, 1, 0],
                          [-s, 0, c]],
                         float)
    if axis == 'Z':
        return np.matrix([[c, -s, 0],
                          [s, c, 0],
                          [0, 0, 1]])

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

def centre(point, fullscreen):
    if fullscreen:
        point[0] += 700
    else:
        point[0] += 550
    point[1] += 400
    return point

def getCameraPoint(focus, pitch, roll, yaw, zoom): #zoom is distance, pitch, roll and yaw are direction. Focus is a translation.
    returnCoord = [0,0,zoom] #matrix steps directly back.
    returnCoord = rotateAll(returnCoord, pitch, roll, yaw)
    returnCoord = np.subtract(returnCoord, focus)
    print(returnCoord)
    #return [0, -356.48294402, -181.43844857]
    return returnCoord

def getDist(point1, point2):
    return np.linalg.norm(np.subtract(point1, point2))

def getZ(body):
    return body.screenPos[2]

def bounce(object1, object2, e, FPS):
    v1 = object1.velocity
    v2 = object2.velocity
    m1 = object1.mass
    m2 = object2.mass
    displacement = object1.position - object2.position
    object1.velocity = v1 + np.round(np.multiply(np.multiply(np.divide(np.multiply(1+e, m2), m1+m2), np.divide(np.dot(v2-v1, displacement), np.linalg.norm(displacement)**2)), displacement), 4)
    object2.velocity = v2 + np.round(np.multiply(np.multiply(np.divide(np.multiply(1+e, m1), m1+m2), np.divide(np.dot(v1-v2, -displacement), np.linalg.norm(displacement)**2)), -displacement), 4)
    while getDist(object1.position, object2.position) < object1.radius + object2.radius:
        object1.updatePosition(FPS)
        object2.updatePosition(FPS)

if __name__ == "__main__":
    FPS = 60
    zoom = 400
    focusPoint = [0,0,0]
    pitch, roll, yaw = 0, 0, 0
    planetManager = bodyManager()
    if False:
        planetManager.addBody(Planet('Jim', [-100,0,0], [0,0,2], (255,0,255), 10, 0, 10, 10))
        planetManager.addBody(Planet('John', [0,0,0], [0,0,0], (255,255,0), 30, 400, 10, 10))
        planetManager.addBody(Planet('Janet', [100,0,0], [0,0,-2], (0,255,0), 10, 0, 10, 10))
        planetManager.addBody(Planet('Stephaniel', [0, -100, 0], [2,0,0], (0,0,255), 10, 0, 10, 10))
        planetManager.addBody(Planet('Jeffaniel', [0, 100, 0], [-2,0,0], (0,255,255), 10, 0, 10, 10))
    if True:
        planetManager.addBody(Planet('Jim', [-100,0,0], [1,0,0], (255,0,255), 30, 1000, 10, 10))
        planetManager.addBody(Planet('Jimmeee', [100,0,0], [-1,0,0], (255,0,255), 30, 1000, 10, 10))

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
            planetManager.frameProcess(FPS, focusPoint, pitch,roll,yaw, zoom, [0,0,0])
            pg.display.flip()