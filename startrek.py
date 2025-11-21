#! /usr/local/bin/python3
import sys, pygame
import numpy
from math import sqrt, pi, sin, cos, log, exp, ceil
from _thread import start_new_thread
from time import sleep

pygame.init()

x_min = -500
y_min = -400
x_max =  500
y_max =  400



max_torpedo  = 5000
vmax_torpedo = 70
amax_torpedo = 35
tmax_torpedo = 800


r_sun = 40
x_sun = 0.0
y_sun = 0.0
m_sun = 10000000.0
r_delay = 1
f_delay = 3
a_delay = 15

record          = 0
record_counter  = 0

def init():
    global r_ship1, dr_ship1, df_ship1, da_ship1, x_ship1, y_ship1
    global aphi_ship1, vx_ship1, vy_ship1
    global r_ship2, dr_ship2, df_ship2, da_ship2, x_ship2, y_ship2
    global aphi_ship2, vx_ship2, vy_ship2
    global dead1, dead2

    r_ship1    = 0

    dr_ship1   = 0.0
    df_ship1   = 0.0
    da_ship1   = 0.0
    x_ship1    = 0.0
    y_ship1    = 400.0
    aphi_ship1 = 0
    vx_ship1   = 120.0
    vy_ship1   = 0.0

    r_ship2    = 15
    dr_ship2   = 0.0
    df_ship2   = 0.0
    da_ship2   = 0.0
    x_ship2    = 0.0
    y_ship2    =-400.0
    aphi_ship2 = 0
    vx_ship2   =-120.0
    vy_ship2   = 0.0

    dead1      = 0
    dead2      = 0

init()

b_torpedo1   = 0
e_torpedo1   = b_torpedo1
t_torpedo1   = numpy.arange(max_torpedo)
x_torpedo1   = numpy.zeros(max_torpedo)
y_torpedo1   = numpy.zeros(max_torpedo)
vx_torpedo1  = numpy.zeros(max_torpedo)
vy_torpedo1  = numpy.zeros(max_torpedo)
phi_torpedo1 = numpy.zeros(max_torpedo)
phi_torpedo2 = numpy.zeros(max_torpedo)

b_torpedo2   = 0
e_torpedo2   = b_torpedo2
t_torpedo2   = numpy.arange(max_torpedo)
x_torpedo2   = numpy.zeros(max_torpedo)
y_torpedo2   = numpy.zeros(max_torpedo)
vx_torpedo2  = numpy.zeros(max_torpedo)
vy_torpedo2  = numpy.zeros(max_torpedo)

x_est_ship1  = numpy.zeros(tmax_torpedo)
y_est_ship1  = numpy.zeros(tmax_torpedo)
vx_est_ship1 = numpy.zeros(tmax_torpedo)
vy_est_ship1 = numpy.zeros(tmax_torpedo)

x_est_torpedo2  = numpy.zeros(tmax_torpedo)
y_est_torpedo2  = numpy.zeros(tmax_torpedo)
vx_est_torpedo2 = numpy.zeros(tmax_torpedo)
vy_est_torpedo2 = numpy.zeros(tmax_torpedo)
i_est           = -1
auto_count      = 0
auto_fire       = 0
minDist         = 0
auto_dx         = 0
auto_dy         = 0

dt      = 1.0/2**5

screen        = pygame.display.set_mode([x_max-x_min+1, y_max-y_min+1])
font          = pygame.font.SysFont("andale mono",18)
font2         = pygame.font.SysFont("helvetica",60)
report1_msg   = font.render("", 0, (255,255,255), (0,0,0))
report2_msg   = font.render("", 0, (255,255,255), (0,0,0))
dead_msg      = font2.render("", 0, (255,255,255), (0,0,0))
ping          = pygame.mixer.music.load("pin_dropping-Brian_Rocca-2084700791.wav")

report1_rect  = report1_msg.get_rect()
report1_rect.topleft = (10,10)

report2_rect  = report2_msg.get_rect()
report2_rect.topleft = (10, y_max-y_min-30)

dead_rect        = dead_msg.get_rect()
dead_rect.center = (-x_min, y_max)

ship1_fnames  = ["enterprise" + str(r) + ".png" for r in range(0,24)]
ships1        = [pygame.image.load(fname) for fname in ship1_fnames]
ship1rect     = ships1[r_ship1].get_rect()
ship1rect0    = ship1rect.copy()

ship2_fnames  = ["birdofpray" + str(r) + ".png" for r in range(0,24)]
ships2        = [pygame.image.load(fname) for fname in ship2_fnames]
ship2rect     = ships2[r_ship2].get_rect()
ship2rect0    = ship1rect.copy()

def draw_sun():
    global screen, x_min, y_max, x_sun, y_sun, r_sun

    X = int(x_sun-x_min)
    Y = int(y_max-y_sun)

#screen.fill((0,0,0))
    pygame.draw.circle(screen, (255, 255, 0), (X, Y), r_sun)

def report():
    global x_ship1, y_ship1, r_ship1, aphi_ship1
    global x_ship2, y_ship2, r_ship2, aphi_ship2
    global b_torpedo1, e_torpedo1
    global font, screen, report1_msg, report1_rect, report2_msg
    global dead1, dead2, dead_rect, dead_msg
    global minDist, auto_dx, auto_dy

    pygame.draw.rect(screen, (0, 0, 0), report1_rect)
    pygame.draw.rect(screen, (0, 0, 0), report2_rect)

    phi1 = r_ship1*15
    if phi1 > 180:
        phi1 = phi1 - 360
    phi2 = r_ship2*15
    if phi2 > 180:
        phi2 = phi2 - 360

    fmt1 = "x: %5d  y: %5d  phi: %4d impulse: %d"
    fmt2 = "x: %5d  y: %5d  phi: %4d impulse: %d EST: dist= %5d dx= %3d dy=%3d"

    text1 = fmt1 % (int(x_ship1), int(y_ship1), phi1, aphi_ship1)
    text2 = fmt2 % (int(x_ship2), int(y_ship2), phi2, aphi_ship2, int(minDist),\
                    int(ceil(abs(auto_dx))), int(ceil(abs(auto_dy))))

    new_end1 = e_torpedo1 + 1
    if new_end1>=max_torpedo:
        new_end1 = 0
    if new_end1 == b_torpedo1:
        text1 += " [RELAODING]"
    else:
        text1 += "            "

    new_end2 = e_torpedo2 + 1
    if new_end2>=max_torpedo:
        new_end2 = 0
    if new_end2 == b_torpedo2:
        text2 += " [RELAODING]"
    else:
        text2 += "            "

    if dead1 == 1:
        dead_msg = font2.render("Picard Sucks!", 0, (255,255,255), (0,0,0))
    elif dead2 == 1:
        dead_msg = font2.render("Kirk Rules!", 0, (255,255,255), (0,0,0))
    if dead1==1 or dead2==1:
        dead_rect.center = (-x_min, y_max)
        pygame.draw.rect(screen, (0, 0, 0), dead_rect)
        screen.blit(dead_msg, dead_rect)

    report1_msg = font.render(text1, 0, (255,255,255), (0,0,0))
    report2_msg = font.render(text2, 0, (  0,255,  0), (0,0,0))
    screen.blit(report1_msg, report1_rect)
    screen.blit(report2_msg, report2_rect)

def draw_ship():
    global screen, x_min, y_max
    global x_ship1, y_ship1, r_ship1
    global x_ship2, y_ship2, r_ship2
    global ships, shiprect0, shiprect

    ship1rect.centerx = int(x_ship1-x_min)
    ship1rect.centery = int(y_max-y_ship1)

    dx = ship1rect.centerx-ship1rect0.centerx
    dy = ship1rect.centery-ship1rect0.centery

    if dx!=0 or dy!=0:
        pygame.draw.rect(screen, (0, 0, 0), ship1rect0)
        screen.blit(ships1[r_ship1], ship1rect)
        ship1rect0.centerx = ship1rect.centerx
        ship1rect0.centery = ship1rect.centery

    ship2rect.centerx = int(x_ship2-x_min)
    ship2rect.centery = int(y_max-y_ship2)

    dx = ship2rect.centerx-ship2rect0.centerx
    dy = ship2rect.centery-ship2rect0.centery

    if dx!=0 or dy!=0:
        pygame.draw.rect(screen, (0, 0, 0), ship2rect0)
        screen.blit(ships2[r_ship2], ship2rect)
        ship2rect0.centerx = ship2rect.centerx
        ship2rect0.centery = ship2rect.centery

def draw_torpedo(color):
    global screen, x_min, y_max, x_ship, y_ship, r_ship
    global max_torpedo, vmax_torpedo
    global b_torpedo1, e_torpedo1, t_torpedo1, x_torpedo1, y_torpedo1
    global b_torpedo2, e_torpedo2, t_torpedo2, x_torpedo2, y_torpedo2
    global phi_torpedo1, phi_torpedo2

    i = b_torpedo1

    while i != e_torpedo1:

        X = int(x_torpedo1[i]-x_min)
        Y = int(y_max-y_torpedo1[i])
        DX =  int(10*cos(2*pi*phi_torpedo1[i]/360))
        DY = -int(10*sin(2*pi*phi_torpedo1[i]/360))
        if color == 0:
#           pygame.draw.circle(screen, (0, 0, 0), (X+DX, Y+DY), 3)
            pygame.draw.line(screen, (0, 0, 0), (X,Y), (X+DX,Y+DY), 3)
        elif t_torpedo1[i]>0:
#           pygame.draw.circle(screen, (255, 0, 0), (X+DX, Y+DY), 3)
            pygame.draw.line(screen, (255, 0, 0), (X,Y), (X+DX,Y+DY), 3)

        i += 1
        if i>=max_torpedo:
            i = 0

    i = b_torpedo2

    while i != e_torpedo2:

        X = int(x_torpedo2[i]-x_min)
        Y = int(y_max-y_torpedo2[i])
        DX =  int(10*cos(2*pi*phi_torpedo2[i]/360))
        DY = -int(10*sin(2*pi*phi_torpedo2[i]/360))
        if color == 0:
#           pygame.draw.circle(screen, (0, 0, 0), (X+DX, Y+DY), 3)
            pygame.draw.line(screen, (0, 0, 0), (X,Y), (X+DX,Y+DY), 3)
        elif t_torpedo2[i]>0:
#           pygame.draw.circle(screen, (0, 255, 0), (X+DX, Y+DY), 3)
            pygame.draw.line(screen, (0, 255, 0), (X,Y), (X+DX,Y+DY), 3)

        i += 1
        if i>=max_torpedo:
            i = 0

def move_ship():
    global x_sun, y_sun, m_sun, r_sun
    global x_ship1, y_ship1, vx_ship1, vy_ship1, r_ship1, aphi_ship1
    global x_ship2, y_ship2, vx_ship2, vy_ship2, r_ship2, aphi_ship2
    global x_max, x_min, y_max, y_min
    global dt
    global da_ship1, da_ship2, dr_ship1, dr_ship2
    global dead1, dead2

    if dr_ship1>0:
        dr_ship1 -= dt
    if da_ship1>0:
        da_ship1 -= dt

    if dr_ship2>0:
        dr_ship2 -= dt
    if da_ship2>0:
        da_ship2 -= dt

#   ship1
    dx  = x_sun - x_ship1
    dy  = y_sun - y_ship1

    r   = sqrt(dx**2 + dy**2)
    a   = m_sun/r**2

    if r<=r_sun+14:
        dead1 = 1

    a_x = a*dx/r + 30*aphi_ship1*cos(2*pi*r_ship1*15/360)
    a_y = a*dy/r + 30*aphi_ship1*sin(2*pi*r_ship1*15/360)

    x_ship1 += (a_x*dt + vx_ship1)*dt
    y_ship1 += (a_y*dt + vy_ship1)*dt

    vx_ship1 += a_x*dt
    vy_ship1 += a_y*dt

#   ship2
    dx  = x_sun - x_ship2
    dy  = y_sun - y_ship2

    r   = sqrt(dx**2 + dy**2)
    a   = m_sun/r**2

    if r<=r_sun+14:
        dead2 = 1

    a_x = a*dx/r + 30*aphi_ship2*cos(2*pi*r_ship2*15/360)
    a_y = a*dy/r + 30*aphi_ship2*sin(2*pi*r_ship2*15/360)


    x_ship2 += (a_x*dt + vx_ship2)*dt
    y_ship2 += (a_y*dt + vy_ship2)*dt

    vx_ship2 += a_x*dt
    vy_ship2 += a_y*dt

    if (x_ship1-x_ship2)**2 + (y_ship1-y_ship2)**2 < 22**2:
        dead1 = 1
        dead2 = 1

#    if(x_ship1>x_max or x_ship1<x_min):
#        vx_ship1 = -vx_ship1
#    if(y_ship1>y_max or y_ship1<y_min):
#        vy_ship1 = -vy_ship1
#
#    if(x_ship2>x_max or x_ship2<x_min):
#        vx_ship2 = -vx_ship2
#    if(y_ship2>y_max or y_ship2<y_min):
#        vy_ship2 = -vy_ship2
#


    draw_ship()

def move_torpedo():
    global x_sun, y_sun, m_sun, r_sun
    global max_torpedo, vmax_torpedo, amax_torpedo
    global t_torpedo1, b_torpedo1, e_torpedo1
    global x_torpedo1, y_torpedo1, vx_torpedo1, vy_torpedo1, phi_torpedo1
    global t_torpedo2, b_torpedo2, e_torpedo2
    global x_torpedo2, y_torpedo2, vx_torpedo2, vy_torpedo2, phi_torpedo2
    global dt, df_ship1, df_ship2
    global dead1, dead2
    global x_ship1, y_ship1, x_ship2, y_ship2
    global vx_ship1, vy_ship1, vx_ship2, vy_ship2

    if df_ship1>0:
        df_ship1 -= dt

    if df_ship2>0:
        df_ship2 -= dt

    draw_torpedo(0)

    sun_collision = 0

    i = b_torpedo1
    while i != e_torpedo1:
        t_torpedo1[i] -= 1

        dx  = x_sun - x_torpedo1[i]
        dy  = y_sun - y_torpedo1[i]

        r   = sqrt(dx**2 + dy**2)
        a   = m_sun/r**2

        if (r<=r_sun):
            t_torpedo1[i]  = 0
            sun_collision = 1

        v = sqrt(vx_torpedo1[i]**2 + vy_torpedo1[i]**2)

        a_x = a*dx/r + amax_torpedo*cos(2*pi*phi_torpedo1[i]/360)
        a_y = a*dy/r + amax_torpedo*sin(2*pi*phi_torpedo1[i]/360)

        x_torpedo1[i] += (a_x*dt + vx_torpedo1[i])*dt
        y_torpedo1[i] += (a_y*dt + vy_torpedo1[i])*dt

        if (x_torpedo1[i]-x_ship2)**2 + (y_torpedo1[i]-y_ship2)**2 < 10**2:
            t_torpedo1[i] = 0
            dead2 = 1
            vx_ship2 = 0
            vy_ship2 = 0

        vx_torpedo1[i] += a_x*dt
        vy_torpedo1[i] += a_y*dt

        i += 1
        if i>=max_torpedo:
            i = 0

    i = b_torpedo1
    while b_torpedo1 != e_torpedo1:
        if t_torpedo1[b_torpedo1] <= 0:
            b_torpedo1 += 1
            if b_torpedo1>=max_torpedo:
                b_torpedo1 = 0
        else:
            break

    i = b_torpedo2
    while i != e_torpedo2:
        t_torpedo2[i] -= 1

        dx  = x_sun - x_torpedo2[i]
        dy  = y_sun - y_torpedo2[i]

        r   = sqrt(dx**2 + dy**2)
        a   = m_sun/r**2

        if (r<=r_sun):
            t_torpedo2[i]  = 0
            sun_collision = 1

        a_x = a*dx/r + amax_torpedo*cos(2*pi*phi_torpedo2[i]/360)
        a_y = a*dy/r + amax_torpedo*sin(2*pi*phi_torpedo2[i]/360)

        x_torpedo2[i] += (a_x*dt + vx_torpedo2[i])*dt
        y_torpedo2[i] += (a_y*dt + vy_torpedo2[i])*dt

        if (x_torpedo2[i]-x_ship1)**2 + (y_torpedo2[i]-y_ship1)**2 < 10**2:
            t_torpedo2[i] = 0
            dead1 = 1
            vx_ship1 = 0
            vy_ship1 = 0

        vx_torpedo2[i] += a_x*dt
        vy_torpedo2[i] += a_y*dt

        i += 1
        if i>=max_torpedo:
            i = 0

    i = b_torpedo2
    while b_torpedo2 != e_torpedo2:
        if t_torpedo2[b_torpedo2] <= 0:
            b_torpedo2 += 1
            if b_torpedo2>=max_torpedo:
                b_torpedo2 = 0
        else:
            break

    if sun_collision == 1:
        draw_ship()
        draw_sun()
        report()

    draw_torpedo(1)

def fire_torpedo1():
    global x_ship1, y_ship1, vx_ship1, vy_ship1, r_ship1, df_ship1
    global max_torpedo, b_torpedo1, e_torpedo1
    global vmax_torpedo, tmax_torpedo
    global x_torpedo1, y_torpedo1, vx_torpedo1, vy_torpedo1, t_torpedo1
    global phi_torpedo1

    df_ship1 = f_delay*dt

    new_end1 = e_torpedo1 + 1
    if new_end1>=max_torpedo:
        new_end1 = 0

    if new_end1 == b_torpedo1:
        return

    x_torpedo1[e_torpedo1] = x_ship1
    y_torpedo1[e_torpedo1] = y_ship1
    t_torpedo1[e_torpedo1] = tmax_torpedo

    phi = r_ship1*15
    vx_torpedo1[e_torpedo1]  = vx_ship1 + vmax_torpedo*cos(2*pi*phi/360)
    vy_torpedo1[e_torpedo1]  = vy_ship1 + vmax_torpedo*sin(2*pi*phi/360)
    phi_torpedo1[e_torpedo1] = phi

    e_torpedo1 = new_end1

def fire_torpedo2():
    global x_ship2, y_ship2, vx_ship2, vy_ship2, r_ship2, df_ship2
    global max_torpedo, b_torpedo2, e_torpedo2
    global vmax_torpedo, tmax_torpedo
    global x_torpedo2, y_torpedo2, vx_torpedo2, vy_torpedo2, t_torpedo2
    global phi_torpedo2

    df_ship2 = f_delay*dt

    new_end2 = e_torpedo2 + 1
    if new_end2>=max_torpedo:
        new_end2 = 0

    if new_end2 == b_torpedo2:
        return

    x_torpedo2[e_torpedo2] = x_ship2
    y_torpedo2[e_torpedo2] = y_ship2
    t_torpedo2[e_torpedo2] = tmax_torpedo

    phi = r_ship2*15
    vx_torpedo2[e_torpedo2] = vx_ship2 + vmax_torpedo*cos(2*pi*phi/360)
    vy_torpedo2[e_torpedo2] = vy_ship2 + vmax_torpedo*sin(2*pi*phi/360)
    phi_torpedo2[e_torpedo2] = phi

    e_torpedo2 = new_end2

def draw_est2(color, last):
    global screen, x_min, y_max
    global x_est_torpedo2, y_est_torpedo2
    global x_est_ship1, y_est_ship1

    X1 = int(x_est_torpedo2[0]-x_min)
    Y1 = int(y_max-y_est_torpedo2[0])

    for i in range(1,last+1):
        X2 = int(x_est_torpedo2[i]-x_min)
        Y2 = int(y_max-y_est_torpedo2[i])
        if color == 0:
            pygame.draw.line(screen, (0, 0, 0), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (0, 0, 0), (X2, Y2), 2)
            pygame.draw.circle(screen, (0, 0, 0), (X2, Y2), 4, 1)
        elif color == 2:
            pygame.draw.line(screen, (0, 0, 255), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (0, 255, 255), (X2, Y2), 2)
            pygame.draw.circle(screen, (0, 55, 55), (X2, Y2), 4, 1)
        else:
            pygame.draw.line(screen, (255, 0, 0), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (255, 0, 0), (X2, Y2), 2)
            pygame.draw.circle(screen, (55, 0, 0), (X2, Y2), 4, 1)
        X1 = X2
        Y1 = Y2

    X1 = int(x_est_ship1[0]-x_min)
    Y1 = int(y_max-y_est_ship1[0])
    for i in range(1,last+1):
        X2 = int(x_est_ship1[i]-x_min)
        Y2 = int(y_max-y_est_ship1[i])
        if color == 0:
            pygame.draw.line(screen, (0, 0, 0), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (0, 0, 0), (X2, Y2), 2)
            pygame.draw.circle(screen, (0, 0, 0), (X2, Y2), 4, 1)
        elif color == 2:
            pygame.draw.line(screen, (255, 0, 0), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (255, 255, 0), (X2, Y2), 2)
            pygame.draw.circle(screen, (55, 55, 0), (X2, Y2), 4, 1)
        else:
            pygame.draw.line(screen, (0, 255, 0), (X1,Y1), (X2,Y2), 1)
            pygame.draw.circle(screen, (0, 255, 0), (X2, Y2), 2)
            pygame.draw.circle(screen, (0, 55, 0), (X2, Y2), 4, 1)
        X1 = X2
        Y1 = Y2


def timeStep(dt, x0, y0, vx0, vy0, ax0, ay0):
    global x_sun, y_sun, m_sun, r_sun

    dx  = x_sun - x0
    dy  = y_sun - y0

    r   = sqrt(dx**2 + dy**2)
    a   = m_sun/r**2

    a_x = a*dx/r + ax0
    a_y = a*dy/r + ay0

    dx1 = (a_x*dt + vx0)*dt
    dy1 = (a_y*dt + vy0)*dt

    r = dx*dy1 - dy*dx1
    hitSun = 0
    if r<=r_sun*sqrt(dx1**2+dy1**2):
        hitSun = 1

    dvx1 = a_x*dt
    dvy1 = a_y*dt

    return dx1, dy1, dvx1, dvy1, hitSun


def auto_torpedo2():
    global dt
    global x_sun, y_sun, m_sun, r_sun
    global x_ship1, y_ship1, x_ship2, y_ship2, r_ship2
    global vx_ship1, vy_ship1, vx_ship2, vy_ship2
    global x_est_torpedo2, y_est_torpedo2, vx_est_torpedo2, vy_est_torpedo2
    global x_est_ship1, y_est_ship1, vx_est_ship1, vy_est_ship1
    global i_est, auto_count, auto_fire
    global tmax_torpedo, vmax_torpedo, amax_torpedo
    global record, minDist, auto_dx, auto_dy

    while 1:
        while auto_count != 0:
            # do nothing until torpedo hits target
            sleep(0.1)

        sleep(0.1)
        x_est_torpedo2[0] = x_ship2
        y_est_torpedo2[0] = y_ship2

        phi = r_ship2*15
        vx_est_torpedo2[0] = vx_ship2 + vmax_torpedo*cos(2*pi*phi/360)
        vy_est_torpedo2[0] = vy_ship2 + vmax_torpedo*sin(2*pi*phi/360)

        x_est_ship1[0] = x_ship1
        y_est_ship1[0] = y_ship1

        vx_est_ship1[0] = vx_ship1
        vy_est_ship1[0] = vy_ship1

        minDist = sqrt((x_ship2-x_ship1)**2 + (y_ship2-y_ship1)**2)

        DT         = dt*1

        for i in range(1, int(tmax_torpedo*dt/DT)):

            x0 = x_est_torpedo2[i-1]
            y0 = y_est_torpedo2[i-1]

            vx0 = vx_est_torpedo2[i-1]
            vy0 = vy_est_torpedo2[i-1]

            ax0 = amax_torpedo*cos(2*pi*phi/360)
            ay0 = amax_torpedo*sin(2*pi*phi/360)

            dx, dy, dvx, dvy, hitSun = timeStep(DT, x0, y0, vx0, vy0, ax0, ay0)

            if hitSun:
                break

            x_est_torpedo2[i]  = x0  + dx
            y_est_torpedo2[i]  = y0  + dy

            vx_est_torpedo2[i] = vx0 + dvx
            vy_est_torpedo2[i] = vy0 + dvy

#           estimate route of ship1

            x0 = x_est_ship1[i-1]
            y0 = y_est_ship1[i-1]

            vx0 = vx_est_ship1[i-1]
            vy0 = vy_est_ship1[i-1]

            ax0 = 0.0
            ay0 = 0.0

            dx, dy, dvx, dvy, hitSun = timeStep(DT, x0, y0, vx0, vy0, ax0, ay0)

            if hitSun:
                break

            x_est_ship1[i] = x0 + dx
            y_est_ship1[i] = y0 + dy

            vx_est_ship1[i] = vx0 + dvx
            vy_est_ship1[i] = vy0 + dvy

##           check for intersection
            x_b = x_est_ship1[i-1] - x_est_torpedo2[i-1]
            y_b = y_est_ship1[i-1] - y_est_torpedo2[i-1]
#
#            x_u = x_est_ship1[i] - x_est_ship1[i-1]
#            y_u = y_est_ship1[i] - y_est_ship1[i-1]
#
#            x_v = x_est_torpedo2[i] - x_est_torpedo2[i-1]
#            y_v = y_est_torpedo2[i] - y_est_torpedo2[i-1]
#
#            det = y_v*x_u - x_v*y_u
#            s   = x_u*y_b - x_b*y_u
#            t   = y_v*x_b - x_v*y_b

            minDist = min(minDist, x_b**2 + y_b**2)

            if minDist<10**2: #or (det!=0.0 and 0<=s<=det and 0<=t<=det):
                auto_fire = i
                auto_count = int(auto_fire*DT/dt)

                auto_dx  = abs(x_est_torpedo2[0] - x_ship2)
                auto_dx += abs(x_est_ship1[0] - x_ship1)
                auto_dy  = abs(y_est_torpedo2[0] - y_ship2)
                auto_dy += abs(y_est_ship1[0] - y_ship1)
                break


def destroy(ship):
    global screen, x_min, y_max, x_ship, y_ship, r_ship
    global x_ship1, y_ship1
    global x_ship2, y_ship2

    if ship==1:
        X = int(x_ship1-x_min)
        Y = int(y_max-y_ship1)
        pygame.draw.circle(screen, (255, 0, 0), (X, Y), 8)
    else:
        X = int(x_ship2-x_min)
        Y = int(y_max-y_ship2)
        pygame.draw.circle(screen, (255, 0, 0), (X, Y), 8)

start_new_thread(auto_torpedo2, ())
draw_sun()
pygame.display.flip()
#pygame.key.set_repeat(200, 40)
pygame.time.set_timer(pygame.USEREVENT+1, 100)
report()


while 1:
    if dead1 == 0 or dead2 == 1:
        if pygame.key.get_pressed()[pygame.K_RETURN] != 0:
            dead1 = 1
            dead2 = 1

    if dead1 == 0:
        if pygame.key.get_pressed()[pygame.K_LEFT] != 0:
            if dr_ship1 <= 0:
                r_ship1 += 1
                if r_ship1>23:
                    r_ship1 = 0
                dr_ship1 = r_delay*dt
        if pygame.key.get_pressed()[pygame.K_RIGHT] != 0:
            if dr_ship1 <= 0:
                r_ship1 -= 1
                if r_ship1<0:
                    r_ship1 = 23
                dr_ship1 = r_delay*dt
        if pygame.key.get_pressed()[pygame.K_UP] != 0:
            if da_ship1 <= 0:
                aphi_ship1 += 1
                if aphi_ship1 > 5:
                    aphi_ship1 = 5
                da_ship1 = a_delay*dt
        if pygame.key.get_pressed()[pygame.K_DOWN] != 0:
            if da_ship1 <= 0:
                aphi_ship1 -= 1
                if aphi_ship1 < 0:
                    aphi_ship1 = 0
                da_ship1 = a_delay*dt
        if pygame.key.get_pressed()[pygame.K_l] != 0:
            if df_ship1 <= 0 and dead1 == 0:
                fire_torpedo1()
                df_ship1 = f_delay*dt

    if dead2 == 0:
        if pygame.key.get_pressed()[pygame.K_a] != 0:
            if dr_ship2 <= 0:
                r_ship2 += 1
                if r_ship2>23:
                    r_ship2 = 0
                dr_ship2 = r_delay*dt
        if pygame.key.get_pressed()[pygame.K_d] != 0:
            if dr_ship2 <= 0:
                r_ship2 -= 1
                if r_ship2<0:
                    r_ship2 = 23
                dr_ship2 = r_delay*dt
        if pygame.key.get_pressed()[pygame.K_w] != 0:
            if da_ship2 <= 0:
                aphi_ship2 += 1
                if aphi_ship2 > 5:
                    aphi_ship2 = 5
                da_ship2 = a_delay*dt
        if pygame.key.get_pressed()[pygame.K_s] != 0:
            if da_ship2 <= 0:
                aphi_ship2 -= 1
                if aphi_ship2 < 0:
                    aphi_ship2 = 0
                da_ship2 = a_delay*dt
        if pygame.key.get_pressed()[pygame.K_SPACE] != 0:
            if df_ship2 <= 0 and dead2 == 0:
                fire_torpedo2()

    if pygame.key.get_pressed()[pygame.K_RETURN] != 0:
        if dead1==1 or dead2 ==1:
            screen.fill((0,0,0))
            init()
            draw_ship()
            draw_sun()
            pygame.mixer.music.stop()

    for event in pygame.event.get():
        if event.type == pygame.USEREVENT+1:
            report()
        if event.type == pygame.QUIT: sys.exit()
        if event.type == pygame.KEYDOWN:
            if pygame.key.name(event.key) == 'q':
                sys.exit()

    move_ship()
    if dead1==1:
        destroy(1)
    if dead2==1:
        destroy(2)

    move_torpedo()

    if auto_count != 0:
        auto_count -= 1
        if auto_count == 0:
            screen.fill((0,0,0))
            draw_sun()
            pygame.mixer.music.stop()
            auto_dx = 0
            auto_dy = 0

    if auto_fire != 0:
        screen.fill((0,0,0))
        draw_sun()
        fire_torpedo2()
        draw_est2(1, auto_fire)
        pygame.mixer.music.play(-1)
        auto_fire = 0

    pygame.display.flip()
    if record == 1:
        filename = "startrek%04d.png" % record_counter
        record_counter += 1
        pygame.image.save(screen, filename)
    pygame.time.wait(20)


