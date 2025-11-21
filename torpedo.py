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
M_SUN  = 50000000.0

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

FIRED_TORPEDO = 0
TMAX_TORPEDO = 250
VMAX_TORPEDO = 300
T_TORPEDO = 0
X_TORPEDO = 0.0
Y_TORPEDO = 0.0
VX_TORPEDO = 0.0
VY_TORPEDO = 0.0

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

    c = cos(2*pi*phi/360)
    s = sin(2*pi*phi/360)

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

def draw_torpedo(x, y, color):

    X = int(round(x))
    Y = int(round(y))

    draw(X, Y-1, color); draw(X+1, Y-1, color); draw(X-1, Y-1, color);
    draw(X, Y, color);   draw(X+1, Y, color);   draw(X-1, Y, color);
    draw(X, Y+1, color); draw(X+1, Y+1, color); draw(X-1, Y+1, color);


def enterprise():
    global X_SHIP, Y_SHIP, VX_SHIP, VY_SHIP, DT
    global X_SUN, Y_SUN, M_SUN
    global PHI_SHIP, APHI_SHIP


    dx  = X_SUN - X_SHIP
    dy  = Y_SUN - Y_SHIP
    dt  = DT / 1000.

    r   = sqrt(dx**2 + dy**2)
    a   = M_SUN/r**2

    a_x = a*dx/r + 100*APHI_SHIP*cos(2*pi*PHI_SHIP/360)
    a_y = a*dy/r + 100*APHI_SHIP*sin(2*pi*PHI_SHIP/360)

    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)

    X_SHIP = (a_x*dt + VX_SHIP)*dt + X_SHIP
    Y_SHIP = (a_y*dt + VY_SHIP)*dt + Y_SHIP

    VX_SHIP = VX_SHIP + a_x*dt
    VY_SHIP = VY_SHIP + a_y*dt


    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)

def torpedo():
    global X_TORPEDO, Y_TORPEDO, VX_TORPEDO, VY_TORPEDO
    global TMAX_TORPEDO, T_TORPEDO, FIRED_TORPEDO
    global X_SUN, Y_SUN, M_SUN


    dx  = X_SUN - X_TORPEDO
    dy  = Y_SUN - Y_TORPEDO
    dt  = DT / 1000.

    r   = sqrt(dx**2 + dy**2)
    a   = M_SUN/r**2

    a_x = a*dx/r
    a_y = a*dy/r

    draw_torpedo(X_TORPEDO, Y_TORPEDO, 0)

    X_TORPEDO = (a_x*dt + VX_TORPEDO)*dt + X_TORPEDO
    Y_TORPEDO = (a_y*dt + VY_TORPEDO)*dt + Y_TORPEDO

    VX_TORPEDO = VX_TORPEDO + a_x*dt
    VY_TORPEDO = VY_TORPEDO + a_y*dt

    if T_TORPEDO <= TMAX_TORPEDO:
        draw_torpedo(X_TORPEDO, Y_TORPEDO, 1)
        T_TORPEDO = T_TORPEDO + 1
    else:
        FIRED_TORPEDO = 0
        T_TORPEDO = 0


def move():
    global window
    global FIRED_TORPEDO

    enterprise()
    if FIRED_TORPEDO == 1:
        torpedo()
    window.after(DT, move)

def Fire(event):
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP
    global FIRED_TORPEDO, X_TORPEDO, Y_TORPEDO
    global VX_TORPEDO, VY_TORPEDO, VMAX_TORPEDO

    if FIRED_TORPEDO == 0:
        FIRED_TORPEDO = 1
        X_TORPEDO = X_SHIP
        Y_TORPEDO = Y_SHIP
        v_ship = sqrt(VX_SHIP**2 + VY_SHIP**2)
        VX_TORPEDO = VX_SHIP + VMAX_TORPEDO*cos(2*pi*PHI_SHIP/360)
        VY_TORPEDO = VY_SHIP + VMAX_TORPEDO*sin(2*pi*PHI_SHIP/360)

def TurnLeft(event):
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP
    global FIRED_TORPEDO, X_TORPEDO, Y_TORPEDO
    global VX_TORPEDO, VY_TORPEDO, VMAX_TORPEDO

    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)
    PHI_SHIP = PHI_SHIP+15
    if PHI_SHIP >= 360:
        PHI_SHIP = PHI_SHIP - 360
    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)

def TurnRight(event):
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP
    global FIRED_TORPEDO, X_TORPEDO, Y_TORPEDO
    global VX_TORPEDO, VY_TORPEDO, VMAX_TORPEDO

    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 0)
    PHI_SHIP = PHI_SHIP-15
    if PHI_SHIP < 0:
        PHI_SHIP = PHI_SHIP + 360
    draw_enterprise(X_SHIP, Y_SHIP, PHI_SHIP, 1)

def PunshIt(event):
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP
    global FIRED_TORPEDO, X_TORPEDO, Y_TORPEDO
    global VX_TORPEDO, VY_TORPEDO, VMAX_TORPEDO

    if APHI_SHIP < APHI_MAX:
        APHI_SHIP = APHI_SHIP + 1

def SlowDown(event):
    global X_SHIP, Y_SHIP, PHI_SHIP, APHI_SHIP
    global FIRED_TORPEDO, X_TORPEDO, Y_TORPEDO
    global VX_TORPEDO, VY_TORPEDO, VMAX_TORPEDO

    if APHI_SHIP > 0:
        APHI_SHIP = APHI_SHIP - 1



draw_sun()

window.bind('<Left>', TurnLeft)
window.bind('<Right>', TurnRight)
window.bind('<Up>', PunshIt)
window.bind('<Down>', SlowDown)
window.bind('<space>', Fire)

window.after(2, move)

mainloop()
