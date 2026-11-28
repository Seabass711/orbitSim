
#based on tutorial: https://www.petercollingridge.co.uk/explorations/pygame/nodes-and-edges/

import numpy as np
import pygame as pg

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
        self.rotateAll(0, self.rotateSpeed, 0)
        self.rotateAll(0, 0, 0.4)
        self.rotateAll(0.4, 0, 0)
        for wireframe in self.wireframes:
            for node in wireframe.nodes:
                pg.draw.aacircle(screen, self.colour, (centreFrame((int(node[0]), int(node[1])))), 1, 0)
            for point1, point2 in wireframe.edges:
                pg.draw.line(screen, self.colour, centreFrame(wireframe.nodes[point1][:2]), centreFrame(wireframe.nodes[point2][:2]), self.lineWidth)
        self.rotateAll(-0.4, 0, 0)
        self.rotateAll(0, 0, -0.4)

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

def centreFrame(coordinate):
    return ([coordinate[0]+400, coordinate[1]+400])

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
        clock.tick(30)
        print(clock.get_fps())
        for event in pg.event.get():
            if event.type == pg.QUIT:
                exit()
        screen.fill((0,0,0))
        wireframeRenderer.rotateAll(0, 0.02, 0)
        wireframeRenderer.rotateAll(0, 0, 0.4)
        wireframeRenderer.rotateAll(0.4, 0, 0)
        wireframeRenderer.render()
        wireframeRenderer.rotateAll(-0.4, 0, 0)
        wireframeRenderer.rotateAll(0, 0, -0.4)
        pg.display.flip()

if False:
    import math

    class Node:
        def __init__(self, coordinates):
            self.x = coordinates[0]
            self.y = coordinates[1]
            self.z = coordinates[2]

    class Edge:
        def __init__(self, start, stop):
            self.start = start
            self.stop = stop

    class Wireframe:
        def __init__(self):
            self.nodes = []
            self.edges = []
        def addNodes(self, nodeList):
            for node in nodeList:
                self.nodes.append(Node(node))
        def addEdges(self, edgeList):
            for (start, stop) in edgeList:
                self.edges.append(Edge(self.nodes[start], self.nodes[stop]))
        def translate(self, axis, d):        
            if axis in ['x', 'y', 'z']:
                for node in self.nodes:
                    setattr(node, axis, getattr(node, axis) + d)
        def setpos(self, x, y, z):
            baseNode = self.findCentre()
            offset = [x-baseNode[0], y-baseNode[1], z-baseNode[2]]
            for node in self.nodes:
                setattr(node, 'x', getattr(node, 'x') + offset[0])
                setattr(node, 'y', getattr(node, 'y') + offset[1])
                setattr(node, 'z', getattr(node, 'z') + offset[2])                    
        def scale(self, centre_x, centre_y, scale):
            for node in self.nodes:
                node.x = centre_x + scale * (node.x - centre_x)
                node.y = centre_y + scale * (node.y - centre_y)
                node.z *= scale
        def findCentre(self):
            num_nodes = len(self.nodes)
            meanX = sum([node.x for node in self.nodes]) / num_nodes
            meanY = sum([node.y for node in self.nodes]) / num_nodes
            meanZ = sum([node.z for node in self.nodes]) / num_nodes
            return meanX, meanY, meanZ
        def rotateZ(self, cx,cy,cz, radians):        
            for node in self.nodes:
                x      = node.x - cx
                y      = node.y - cy
                d      = math.hypot(y, x)
                theta  = math.atan2(y, x) + radians
                node.x = cx + d * math.cos(theta)
                node.y = cy + d * math.sin(theta)
        def rotateX(self, cx,cy,cz, radians):
            for node in self.nodes:
                y      = node.y - cy
                z      = node.z - cz
                d      = math.hypot(y, z)
                theta  = math.atan2(y, z) + radians
                node.z = cz + d * math.cos(theta)
                node.y = cy + d * math.sin(theta)

        def rotateY(self, cx,cy,cz, radians):
            for node in self.nodes:
                x      = node.x - cx
                z      = node.z - cz
                d      = math.hypot(x, z)
                theta  = math.atan2(x, z) + radians
                node.z = cz + d * math.cos(theta)
                node.x = cx + d * math.sin(theta)

    cube_nodes = [(x,y,z) for x in (0,1) for y in (0,1) for z in (0,1)]


    #if __name__ == "__main__" checks if it is run directly or as a module.
    if __name__ == "__main__":
        cube = Wireframe()
        cube.addNodes(cube_nodes)

        #(I will need to find a better way to connect edges myself)
        cube.addEdges([(n,n+4) for n in range(0,4)])
        cube.addEdges([(n,n+1) for n in range(0,8,2)])
        cube.addEdges([(n,n+2) for n in (0,1,4,5)])
        for edge in cube.edges:
            print(edge.start.z)

