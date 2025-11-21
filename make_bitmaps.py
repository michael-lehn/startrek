from PIL import Image
import numpy
from math import pi, sin, cos

bitmap_enterprise = numpy.matrix('0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 1 1 1 1 1 0 0 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 0 0 0 0 1 1 1 1 1 0 0 0 0 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 1 1 1 1 1 1 1 1 1 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0 0;\
                                  0 0 1 1 0 0 0 0 0 0 0 0 0 1 1 0 0;\
                                  0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0')

bitmap_birdofpray = numpy.matrix('0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 0 1 1 1 0 0 0 0 0 0 0;\
                                  0 1 0 0 0 0 0 1 1 1 0 0 0 0 0 1 0;\
                                  0 1 0 0 0 0 0 0 1 0 0 0 0 0 0 1 0;\
                                  0 1 0 0 0 0 0 0 1 0 0 0 0 0 0 1 0;\
                                  0 1 0 0 0 0 0 0 1 0 0 0 0 0 0 1 0;\
                                  0 1 1 0 0 0 0 0 1 0 0 0 0 0 1 1 0;\
                                  0 1 1 1 0 0 0 0 1 0 0 0 0 1 1 1 0;\
                                  0 1 1 1 1 0 0 0 1 0 0 0 1 1 1 1 0;\
                                  0 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 0;\
                                  0 0 1 1 1 1 1 1 1 1 1 1 1 1 1 0 0;\
                                  0 0 0 1 1 1 1 1 1 1 1 1 1 1 0 0 0;\
                                  0 0 0 0 1 1 1 0 0 0 1 1 1 0 0 0 0;\
                                  0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0')


img = Image.new('RGB', (25,25), "black")
pixels = img.load()

for r in range (0, 24):
    phi = 15*r - 90
    c = cos(2*pi*phi/360)
    s = sin(2*pi*phi/360)

    for i in range(0,25):
        for j in range(0,25):
            pixels[i, j] = (0, 0, 0)

    for i in range(1,17):
        for j in range(1,17):
            dy = 8-i
            dx = j-8

            if bitmap_enterprise[i,j] == 1:
                J = 12+int(round(c*dx - s*dy))
                I = 12-int(round(s*dx + c*dy))
                pixels[J, I] = (255, 255, 255)
            if phi % 90 != 0:
                if bitmap_enterprise[i,j] + bitmap_enterprise[i,j-1] == 2:
                    J = 12+int(round(c*dx - s*(dy+0.5)))
                    I = 12-int(round(s*dx + c*(dy+0.5)))
                    pixels[J, I] = (255, 255, 255)
                if bitmap_enterprise[i,j] + bitmap_enterprise[i-1,j] == 2:
                    J = 12+int(round(c*(dx+0.5) - s*dy))
                    I = 12-int(round(s*(dx+0.5) + c*dy))
                    pixels[J, I] = (255, 255, 255)
                if bitmap_enterprise[i,j] + bitmap_enterprise[i-1,j-1] == 2:
                    J = 12+int(round(c*(dx+0.5) - s*(dy+0.5)))
                    I = 12-int(round(s*(dx+0.5) + c*(dy+0.5)))
                    pixels[J, I] = (255, 255, 255)

    img.save("enterprise" + str(r) + ".png")

for r in range (0, 24):
    phi = 15*r - 90
    c = cos(2*pi*phi/360)
    s = sin(2*pi*phi/360)

    for i in range(0,25):
        for j in range(0,25):
            pixels[i, j] = (0, 0, 0)

    for i in range(1,17):
        for j in range(1,17):
            dy = 8-i
            dx = j-8

            if bitmap_birdofpray[i,j] == 1:
                J = 12+int(round(c*dx - s*dy))
                I = 12-int(round(s*dx + c*dy))
                pixels[J, I] = (0, 255, 0)
            if phi % 90 != 0:
                if bitmap_birdofpray[i,j] + bitmap_birdofpray[i,j-1] == 2:
                    J = 12+int(round(c*dx - s*(dy+0.5)))
                    I = 12-int(round(s*dx + c*(dy+0.5)))
                    pixels[J, I] = (0, 255, 0)
                if bitmap_birdofpray[i,j] + bitmap_birdofpray[i-1,j] == 2:
                    J = 12+int(round(c*(dx+0.5) - s*dy))
                    I = 12-int(round(s*(dx+0.5) + c*dy))
                    pixels[J, I] = (0, 255, 0)
                if bitmap_birdofpray[i,j] + bitmap_birdofpray[i-1,j-1] == 2:
                    J = 12+int(round(c*(dx+0.5) - s*(dy+0.5)))
                    I = 12-int(round(s*(dx+0.5) + c*(dy+0.5)))
                    pixels[J, I] = (0, 255, 0)

    img.save("birdofpray" + str(r) + ".png")
