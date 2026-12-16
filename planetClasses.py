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
    def clearBodies(self): #Delete all planets
        self.bodies = []
    def clearTrails(self): #Delete all trail objects
        for body in self.bodies:
            body.clearTrail()
    def moveAll(self, FPS): #Update positions
        for body in self.bodies:
            if not body.adding:
                body.updatePosition(FPS)
    def calcAll(self, FPS): #Update velocities
        for body in self.bodies:
            if not body.adding:
                body.updateVelocity(FPS, self.bodies)
    def collideAll(self, FPS): #Get all collisions occuring this frame and act on them.
        for body in self.bodies:
            if not body.adding:
                collision = body.detectCollisions(FPS, self.bodies)
                if collision != False:
                    return self.doCollision(collision, FPS)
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
    def frameProcess(self, FPS):
        self.trailAll(FPS)
        collision = self.collideAll(FPS)
        self.calcAll(FPS)
        if self.smoothing:
            self.smoothAll()
        self.moveAll(FPS)
        if collision != None: #Returns a collision if it happened.
            return collision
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
            return Planet('Left-click to place', [0, 0, 0], [0,0,0], (255,255,255), 10, 1, 0, 1)
    def returnObjects(self):
        return self.bodies
    def returnLargest(self):
        topRad = 1
        for body in self.bodies:
            if body.radius > topRad:
                topRad = body.radius
        return topRad
    def deselectAll(self):
        for body in self.bodies:
            body.selected = False
    def toggleSmooth(self):
        self.smoothing = not self.smoothing
    def doCollision(self, command, FPS):
        action = command[0]
        body1 = command[1]
        body2 = command[2]
        if self.collisions:
            if action == 'bounce':
                bounce(body1, body2, 1, FPS)
            elif action == 'merge': # Less massive planet deleted. A more massive planet receives its volume and mass, and has its colour and temperature averaged.
                if body1.__class__.__name__ == 'Sun':
                    self.merge(body1, body2)
                elif body2.__class__.__name__ == 'Sun':
                    self.merge(body2, body1)
                elif body1.mass >= body2.mass:
                    self.merge(body1, body2)
                else:
                    self.merge(body2, body1)
            elif action == 'deleteBoth':
                self.deleteBoth(body1, body2)
            else:
                bounce(body1, body2, 1, FPS)
        else:
            bounce(body1, body2, 1, FPS)
        return f'{body1.name} has collided with {body2.name} ({action})'

    def merge(self, big, small):
        big.velocity = getPostmergeVelocity(big, small)
        big.position = getPostmergePosition(big, small)
        big.mass += small.mass
        big.radius = np.round(np.cbrt(big.radius ** 3 + small.radius ** 3), 4)
        big.colour = getAvgColour(big.colour, small.colour)
        big.temp = (big.surfaceTemp + small.surfaceTemp) /2
        self.bodies.remove(small)
        del small
    def deleteBoth(self, body1, body2):
        self.bodies.remove(body1)
        self.bodies.remove(body2)
        del body1
        del body2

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
        #Will return an array in the following format if collision is detected: [operation, body1, body2]
        for body in bodies:
            if body.adding != True and body != self:
                dist = getDist(self.position, body.position)
                if dist < self.radius + body.radius: #Checks if they are overlapping
                    return [self.doCollision(body, FPS), self, body]   
        return False      
    def updatePosition(self, FPS):
        scaledVelocity = np.divide(self.velocity, FPS/VELOCITYSCALAR)
        self.position = np.add(self.position, scaledVelocity)
    def nextPosition(self, FPS):
        scaledVelocity = np.divide(self.velocity, FPS/VELOCITYSCALAR)
        return np.add(self.position, scaledVelocity)
    def updateTrail(self, FPS, trailDur, trailFreq):
        self.trailTick += 1
        if trailFreq == 0: #0 indicates no trail will ever be instantiated.
            pass
        elif self.trailTick >= FPS / trailFreq:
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
        if self.screenPos[2] > 0 and withinSim(self.screenPos, np.ceil(self.radius/self.screenPos[2]*RADIUSSCALAR)): #Objects should only be rendered if they would be visible.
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
        outcome = getCollisionOutcome(self, body)
        return outcome
    def setAsTemp(self): #Bodies with this tag are considered temporary for the purpose of adding a new body. They do not affect physics, make trails, etc.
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
        if self.screenPos[2] > 0 and self.size < self.startSize - self.shrinkFactor/self.FPS and withinSim(self.screenPos, np.ceil(self.size/self.screenPos[2]*RADIUSSCALAR)):
            pg.draw.aacircle(screen, self.colour, self.screenPos[:2] , np.ceil(self.size/self.screenPos[2]*RADIUSSCALAR))

def realToScreen(point, focus, pitch, roll, yaw, zoom, camOffset): #Converts a 3D position to 2D
    screenPos = np.subtract(point, focus) #Translate point such that the point is centred around the focus point.
    screenPos = round(screenPos)
    if pitch == 0 and roll == 0 and yaw == 0: #Can skip rotation if not needed.
        pass
    else:
        screenPos = rotateAll(screenPos, pitch, roll, yaw) #Rotate about all three axis using the assigned pitch, roll and yaw.
    screenPos = np.add(screenPos, [0,0,zoom])
    screenPos[:2] = np.divide(screenPos[:2], screenPos[2]/ZOOMSCALAR)
    screenPos = centre(screenPos, False) #Finally, add (500,400) as this is the centre of the displayed area, or (700,400) if the sidebar is not visible.
    screenPos = np.add(screenPos, camOffset)
    return screenPos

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

def withinSim(position, forgiveness): #Checks if a position is within the bounds of the simulation window.
    if 0-forgiveness <= position[0] <= 1100+forgiveness and 0-forgiveness <= position[1] <= 800+forgiveness:
        return True
    return False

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

def getCollisionOutcome(body1, body2):
    criticalAngle = 55 #(more = better)
    criticalVelocity = 1.5
    type1 = body1.__class__.__name__
    type2 = body2.__class__.__name__
    mass1 = body1.mass
    mass2 = body2.mass
    if type1 == 'Sun' or type2 == 'Sun':
        return 'merge'
    incidentAngle = getIncidentAngle(body1, body2)
    if incidentAngle > criticalAngle:
        print(incidentAngle)
        return 'bounce'
    massRatio = getMassRatio(mass1, mass2)
    if massRatio > 3:
        return 'merge'
    relVel = np.linalg.norm(body1.velocity) + np.linalg.norm(body2.velocity)
    if relVel > criticalVelocity*(body1.radius+body2.radius):
        return 'deleteBoth'
    return 'merge'

def getIncidentAngle(body1, body2):
    v1 = body1.velocity
    magnitude = np.linalg.norm(v1)
    r1 = body1.position
    r2 = body2.position
    displacement = np.subtract(r2, r1)
    dist = np.linalg.norm(displacement)
    dot = np.dot(v1, displacement)
    totalMagnitude = np.multiply(magnitude, dist)
    product = np.divide(dot, totalMagnitude)
    return np.rad2deg(np.arccos(abs(product)))

def getMassRatio(m1, m2):
    if m1 == 0 and m2 == 0:
        return 1
    if m1 == 0 or m2 == 0:
        return 4 #Just needs to be above 3 to trigger a merger.
    if m1 > m2:
        return m1/m2
    else:
        return m2/m1

def getAvgColour(colour1, colour2):
    returnColour = [0,0,0]
    for x in range(3):
        returnColour[x] += colour1[x]
        returnColour[x] += colour2[x]        
        returnColour[x] /= 2
    return returnColour

def getPostmergeVelocity(big, small):
    momentum1 = np.multiply(big.velocity, big.mass)
    momentum2 = np.multiply(small.velocity, small.mass)
    finalMomentum = np.add(momentum1, momentum2)
    finalVelocity = np.divide(finalMomentum, big.mass+small.mass)
    return finalVelocity

def getPostmergePosition(big, small):
    return np.divide(np.add(big.position*big.mass, small.position*small.mass), (big.mass+small.mass))

def round(point):
    return np.round(point, 1)

def bounce(body1, body2, e, FPS):
    v1 = body1.velocity
    v2 = body2.velocity
    m1 = body1.mass
    m2 = body2.mass
    displacement = body1.position - body2.position
    body1.velocity = v1 + np.round(np.multiply(np.multiply(np.divide(np.multiply(1+e, m2), m1+m2), np.divide(np.dot(v2-v1, displacement), np.linalg.norm(displacement)**2)), displacement), 4)
    body2.velocity = v2 + np.round(np.multiply(np.multiply(np.divide(np.multiply(1+e, m1), m1+m2), np.divide(np.dot(v1-v2, -displacement), np.linalg.norm(displacement)**2)), -displacement), 4)
    while getDist(body1.position, body2.position) < body1.radius + body2.radius:
        body1.updatePosition(FPS)
        body2.updatePosition(FPS)

if __name__ == "__main__":
    FPS = 60
    zoom = 400
    focusPoint = [0,0,0]
    pitch, roll, yaw = 0, 0, 0
    planetManager = bodyManager()
    #planetManager.collisions = False
    if False:
        planetManager.addBody(Planet('1', [-100,0,0], [0,0,5], (255,0,255), 10, 0, 10, 10))
        planetManager.addBody(Planet('2', [0,0,0], [0,0,0], (255,255,0), 30, 30, 10, 10))
        planetManager.addBody(Planet('3', [100,0,0], [0,0,-5], (0,255,0), 10, 0, 10, 10))
        planetManager.addBody(Planet('4', [0, -100, 0], [5,0,0], (0,0,255), 10, 0, 10, 10))
        planetManager.addBody(Planet('5', [0, 100, 0], [-5,0,0], (0,255,255), 10, 0, 10, 10))
    if True:
        planetManager.addBody(Planet('1', [-200,0,0], [1,0,0], (255,0,255), 30, 100, 10, 10))
        planetManager.addBody(Planet('2', [200,0,0], [-1,0,0], (0,255,255), 30, 100, 10, 10))

    while True:
            clock.tick(60)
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
            planetManager.frameProcess(FPS)
            planetManager.renderAll(focusPoint, pitch,roll,yaw, zoom, [0,0,0])
            pg.display.flip()