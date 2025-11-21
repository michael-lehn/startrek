from Tkinter import Tk, Canvas, PhotoImage, mainloop
import time
from math import sqrt, pi, sin, cos
import numpy
from numpy import arange, array


bitmap_enterprise = numpy.matrix('0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0;\
                                  0 0 0 0 0 0 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0;\
                                  0 0 0 0 0 1 1 1 1 1 1 1 0 0 0 0;\
                                  0 0 0 0 0 0 1 1 1 1 1 0 0 0 0 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 1 1 1 1 1 1 1 1 1 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 1 1 1 0 0 0 1 1 0;\
                                  0 0 1 1 0 0 0 0 0 0 0 0 0 1 1 0')

X_MIN = -500
X_MAX =  500
Y_MIN = -500
Y_MAX =  500

WIDTH  = X_MAX-X_MIN+1
HEIGHT = Y_MAX-Y_MIN+1

window = Tk()
canvas = Canvas(window, width=WIDTH, height=HEIGHT, bg="#FFFFFF")
canvas.pack()

img = PhotoImage(width=WIDTH, height=HEIGHT)
canvas.create_image((WIDTH/2, HEIGHT/2), image=img, state="normal")

R_SUN  = 40.0
X_SUN  = 0.0
Y_SUN  = 0.0
M_SUN  = 10000000.0

X_SHIP    = 0.0
Y_SHIP    = 400.0
VX_SHIP   = 90.0
VY_SHIP   = -10.0
AX_SHIP   = 0.0
AY_SHIP   = 0.0
M_SHIP    = 1.0
PHI_SHIP  = 0;
APHI_SHIP = 0;
APHI_MAX  = 6;

DT     = 10

def draw(x,y, color):
    global window, img

    if (x>=X_MIN and x<=X_MAX and y>=Y_MIN and y<=Y_MAX):
        x = x - X_MIN
        y = Y_MAX - y

        if color == 0:
            img.put("#FFFFFF", (int(x), int(y)))
        else:
            img.put("#000000", (int(x), int(y)))


def draw_sun():
    global window, img
    global WIDTH
    global HEIGHT

    for y in range(int(Y_SUN-R_SUN), int(Y_SUN+R_SUN)+1):
        for x in range(int(X_SUN-R_SUN), int(X_SUN+R_SUN)+1):
            if (x-X_SUN)**2 + (y-Y_SUN)**2 < R_SUN**2:
                draw(x, y, 1);

def draw_enterprise(x, y, phi, color):
    global MAX_TRACE, LEN_TRACE, BEG_TRACE, END_TRACE, X_TRACE, Y_TRACE

#
#   Hier cosinus und sinus von Phi berechnen.  Achtung Phi muss erst in
#   Bogenmass umgerechnet werden.  Im Moment ist c = cos(0), s = sin(0).
#
    c = 1
    s = 0

    for i in range(1,15):
        for j in range(1,15):
            dx = 8-i
            dy = 8-j

            if bitmap_enterprise[i,j] == 1:
                X = int(round(x + c*dx - s*dy))
                Y = int(round(y + s*dx + c*dy))
                draw(X, Y, color)
            if bitmap_enterprise[i,j] == 1 and bitmap_enterprise[i,j-1] == 1:
                X = int(round(x + c*dx - s*(dy+0.5)))
                Y = int(round(y + s*dx + c*(dy+0.5)))
                draw(X, Y, color)
            if bitmap_enterprise[i,j] == 1 and bitmap_enterprise[i-1,j] == 1:
                X = int(round(x + c*(dx+0.5) - s*dy))
                Y = int(round(y + s*(dx+0.5) + c*dy))
                draw(X, Y, color)
            if bitmap_enterprise[i,j] == 1 and bitmap_enterprise[i-1,j-1] == 1:
                X = int(round(x + c*(dx+0.5) - s*(dy+0.5)))
                Y = int(round(y + s*(dx+0.5) + c*(dy+0.5)))
                draw(X, Y, color)

def enterprise():
    global X_SHIP, Y_SHIP, VX_SHIP, VY_SHIP, DT
    global X_SUN, Y_SUN, M_SUN
    global PHI_SHIP, APHI_SHIP


    dx  = X_SUN - X_SHIP
    dy  = Y_SUN - Y_SHIP
    dt  = DT / 1000.

    r   = sqrt(dx**2 + dy**2)
    a   = M_SUN/r**2

#
#   Bei a_x und a_y muss noch die Beschleunigung des Antriebes dazugerechnet
#   werden
#
    a_x = a*dx/r;
    a_y = a*dy/r;

    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)

    X_SHIP = (a_x*dt + VX_SHIP)*dt + X_SHIP
    Y_SHIP = (a_y*dt + VY_SHIP)*dt + Y_SHIP

    VX_SHIP = VX_SHIP + a_x*dt
    VY_SHIP = VY_SHIP + a_y*dt


    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)

def move():
    global window

    enterprise()
    window.after(DT, move)

def KeyPressed(event):
    global window
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP

    if (event.char=='a'):
        draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)
        PHI_SHIP = PHI_SHIP+15
        if PHI_SHIP >= 360:
            PHI_SHIP = PHI_SHIP - 360
        draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)
    if (event.char=='d'):
        draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)
        PHI_SHIP = PHI_SHIP-15
        if PHI_SHIP < 0:
            PHI_SHIP = PHI_SHIP + 360
        draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)
    if (event.char=='w'):
        if APHI_SHIP < APHI_MAX:
            APHI_SHIP = APHI_SHIP + 1
        print("APHI_SHIP = ", APHI_SHIP)
    if (event.char=='s'):
        APHI_SHIP = 0
        print("APHI_SHIP = ", APHI_SHIP)
    if (event.char=='x'):
        if APHI_SHIP > 0:
            APHI_SHIP = APHI_SHIP -1
        print("APHI_SHIP = ", APHI_SHIP)

draw_sun()

window.bind("<Key>", KeyPressed)

window.after(2, move)

mainloop()
