import sys, pygame
pygame.init()

size = width, height = 320, 240
speed = [0, 0]
black = 0, 0, 0

screen = pygame.display.set_mode(size)

pygame.draw.circle(screen, (255, 255, 0), (150, 180), 50)

ball = pygame.image.load("ball.gif")
ballrect = ball.get_rect()

print pygame.image.tostring(ball, "RGB")

while 1:
    for event in pygame.event.get():
        if event.type == pygame.QUIT: sys.exit()

    ballrect = ballrect.move(speed)
    if ballrect.left < 0 or ballrect.right > width:
        speed[0] = -speed[0]
    if ballrect.top < 0 or ballrect.bottom > height:
        speed[1] = -speed[1]

    screen.fill(black)
    pygame.draw.circle(screen, (255, 255, 0), (150, 180), 150)
    #screen.blit(ball, ballrect)
    pygame.display.flip()
