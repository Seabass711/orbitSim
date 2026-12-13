#based on tutorial: https://www.petercollingridge.co.uk/explorations/pygame/nodes-and-edges/

import numpy as np
import pygame as pg
import random

clock = pg.time.Clock()

pg.init()

pi = np.pi

screen = pg.display.set_mode((1400,800))

class wireframeRenderer():
    def __init__(self):
        self.wireframes = []
        self.colour = (255, 0, 0)
        self.lineWidth = 2
        self.rotateSpeed = 0.02
        self.visible = False
        self.radius = 1
        self.zoom = 1
        self.targetZoom = 1
        self.drawingNodes = False #Don't need to draw nodes if lines are being rendered over them anyways.
    def addWireframes(self, wireframes):
        for wireframe in wireframes:
            self.wireframes.append(wireframe)
    def rotateAll(self, pitch, roll, yaw):
        for wireframe in self.wireframes:
            for x in range (len(wireframe.nodes)):
                wireframe.nodes[x] = rotate(wireframe.nodes[x], pitch, roll, yaw)
    def show(self):
        self.visible = True
    def hide(self):
        self.visible = False
    def render(self):
        self.smoothZoom()
        self.rotateAll(0, self.rotateSpeed, 0)
        self.rotateAll(0, 0, 0.4)
        self.rotateAll(0.4, 0, 0)
        for wireframe in self.wireframes:
            if self.drawingNodes:
                for node in wireframe.nodes:
                    pg.draw.aacircle(screen, self.colour, (centreFrame((int(node[0]), int(node[1]), int(node[2])), self.zoom*self.radius)), 1, 0)
            for point1, point2 in wireframe.edges:
                pg.draw.line(screen, self.colour, centreFrame(wireframe.nodes[point1], self.zoom*self.radius), centreFrame(wireframe.nodes[point2], self.zoom*self.radius), self.lineWidth)
        self.rotateAll(-0.4, 0, 0)
        self.rotateAll(0, 0, -0.4)
    def smoothZoom(self): #Smoothly zooms the camera in/out to capture the whole planet to account for radius changes.
        diff = self.targetZoom - self.zoom
        self.zoom += diff/4

class Wireframe():
    def __init__(self):
        self.nodes = np.zeros((0,4))
        self.edges = []
    def addNodes(self, nodeArray):
        onesColumn = np.ones((len(nodeArray), 1))
        onesAdded = np.hstack((nodeArray, onesColumn))
        self.nodes = np.vstack((self.nodes, onesAdded))
    def addEdges(self, newEdges):
        self.edges += newEdges
    def makeSphere(self, xRays, yRays, radius):
        yRays *= 2
        points = []
        edges = []    
        xAngle = 0 #angle between width and depth
        yAngle = 0 #angle between height and width
        xDiff =  pi/xRays
        yDiff =  2* pi/yRays
        for x in range(xRays):
            for y in range(yRays):
                points.append((radius * np.sin(yAngle) * np.sin(xAngle),radius * np.cos(yAngle) ,radius * np.sin(yAngle) * np.cos(xAngle)))
                yAngle += yDiff
                if y+1 < yRays:
                    edges.append((yRays*x + y, yRays*x +y +1))
                else:
                    edges.append((yRays*x, yRays*x + y))
                if x+1 < xRays:
                    edges.append((yRays*x + y, yRays*x +y + yRays))
                else:
                    edges.append((yRays-y, yRays*x + y))
            xAngle += xDiff
        self.addNodes(points)
        self.addEdges(edges)

def centreFrame(coordinate, zoom):
    return [coordinate[0]*zoom+400, coordinate[1]*zoom+400]

def rotateXMatrix(radians):        
    c = np.cos(radians)
    s = np.sin(radians)
    return np.array([[1, 0, 0, 0],
                        [0, c,-s, 0],
                        [0, s, c, 0],
                        [0, 0, 0, 1]])

def rotateYMatrix(radians):        
    c = np.cos(radians)
    s = np.sin(radians)
    return np.array([[c, 0, s, 0],
                        [0, 1, 0, 0],
                        [-s, 0, c, 0],
                        [0, 0, 0, 1]])

def rotateZMatrix(radians):        
    c = np.cos(radians)
    s = np.sin(radians)
    return np.array([[c,-s, 0, 0],
                        [s, c, 0, 0],
                        [0, 0, 1, 0],
                        [0, 0, 0, 1]])

def rotate(matrix, pitch, roll, yaw):
    temp = np.dot(matrix, rotateXMatrix(pitch))
    temp = np.dot(temp, rotateYMatrix(roll))
    temp = np.dot(temp, rotateZMatrix(yaw))
    return temp

if __name__ == '__main__':
    sphere = Wireframe()
    sphere.makeSphere(7, 11, 100)
    wireframeRenderer = wireframeRenderer()
    wireframeRenderer.addWireframes([sphere])
    while True:
        clock.tick(60)
        print(clock.get_fps())
        for event in pg.event.get():
            if event.type == pg.QUIT:
                exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_p:
                    wireframeRenderer.targetZoom = random.randint(1, 2000)/200
        screen.fill((0,0,0))
        wireframeRenderer.rotateAll(0, 0.02, 0)
        wireframeRenderer.rotateAll(0, 0, 0.4)
        wireframeRenderer.rotateAll(0.4, 0, 0)
        wireframeRenderer.render()
        wireframeRenderer.rotateAll(-0.4, 0, 0)
        wireframeRenderer.rotateAll(0, 0, -0.4)
        pg.display.flip()