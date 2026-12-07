import pygame
import math
import sys

pygame.init()

FPS_LIMIT = 144

MOUSE_SENSITIVITY = 0.003

MOVE_SPEED = 6
SPRINT_SPEED = 10000

GRAVITY = 28
JUMP_FORCE = -14

WIDTH = 1600
HEIGHT = 900

FPS_LIMIT = 144

BACKGROUND = (25, 25, 25)
WHITE = (255, 255, 255)
GRID = (50, 50, 50)

PLAYER_WIDTH = 0.4
PLAYER_HEIGHT = 1.8
EYE_HEIGHT = 1.6

MOVE_SPEED = 6
SPRINT_SPEED = 10

GRAVITY = 28
JUMP_FORCE = -16

COYOTE_TIME = 0.15
JUMP_BUFFER_TIME = 0.15

BLOCK_SIZE = 1.5

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wireframe Parkour")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

pygame.mouse.set_visible(False)
pygame.event.set_grab(True)

player_x = 0
player_y = -1.8
player_z = -5

yaw = 0
pitch = 0

y_velocity = 0

coyote_timer = 0
jump_buffer = 0

vertices = [
    (-1, -1, -1),
    (1, -1, -1),
    (1, 1, -1),
    (-1, 1, -1),
    (-1, -1, 1),
    (1, -1, 1),
    (1, 1, 1),
    (-1, 1, 1)
]

edges = [
    (0,1),(1,2),(2,3),(3,0),
    (4,5),(5,6),(6,7),(7,4),
    (0,4),(1,5),(2,6),(3,7)
]

platforms = [
    (0,0,8),
    (2,-1,12),
    (4,-2,16),
    (2,-3,20),
    (-1,-4,24),
    (-3,-5,29),
    (0,-6,34),
    (4,-7,39),
    (1,-8,45),
    (-3,-9,51),
    (-7,-10,58),
    (-3,-11,65),
    (3,-12,72),
    (8,-13,80),
    (12,-14,89),
    (8,-15,98),
    (0,-16,108)
]

def camera_pos():
    return (
        player_x,
        player_y - EYE_HEIGHT,
        player_z
    )

def project(point):

    cam_x, cam_y, cam_z = camera_pos()

    x, y, z = point

    x -= cam_x
    y -= cam_y
    z -= cam_z

    cosy = math.cos(yaw)
    siny = math.sin(yaw)

    x, z = (
        x * cosy - z * siny,
        x * siny + z * cosy
    )

    cosp = math.cos(pitch)
    sinp = math.sin(pitch)

    y, z = (
        y * cosp + z * sinp,
        -y * sinp + z * cosp
    )

    if z <= 0.1:
        return None

    focal_length = 700

    return (
        WIDTH // 2 + int(x * focal_length / z),
        HEIGHT // 2 + int(y * focal_length / z)
    )
def cube_vertices(cx, cy, cz, size):

    verts = []

    for vx, vy, vz in vertices:

        verts.append(
            (
                cx + vx * size,
                cy + vy * size,
                cz + vz * size
            )
        )

    return verts


def draw_cube(cx, cy, cz, size):

    cam_x, _, cam_z = camera_pos()

    dx = cx - cam_x
    dz = cz - cam_z

    if dx * dx + dz * dz > 1600:
        return

    verts = cube_vertices(
        cx,
        cy,
        cz,
        size
    )

    projected = []

    visible = False

    for vert in verts:

        p = project(vert)

        projected.append(p)

        if p:
            visible = True

    if not visible:
        return

    for edge in edges:

        p1 = projected[edge[0]]
        p2 = projected[edge[1]]

        if p1 and p2:

            pygame.draw.line(
                screen,
                WHITE,
                p1,
                p2,
                2
            )


def aabb_overlap(
    ax1,
    ay1,
    az1,
    ax2,
    ay2,
    az2,
    bx1,
    by1,
    bz1,
    bx2,
    by2,
    bz2
):

    return (
        ax1 < bx2 and
        ax2 > bx1 and
        ay1 < by2 and
        ay2 > by1 and
        az1 < bz2 and
        az2 > bz1
    )


def colliding_blocks(px, py, pz):

    hits = []

    player_min_x = px - PLAYER_WIDTH
    player_max_x = px + PLAYER_WIDTH

    player_min_y = py - PLAYER_HEIGHT
    player_max_y = py

    player_min_z = pz - PLAYER_WIDTH
    player_max_z = pz + PLAYER_WIDTH

    for bx, by, bz in platforms:

        if abs(px - bx) > 5:
            continue

        if abs(py - by) > 5:
            continue

        if abs(pz - bz) > 5:
            continue

        half = BLOCK_SIZE

        block_min_x = bx - half
        block_max_x = bx + half

        block_min_y = by - half
        block_max_y = by + half

        block_min_z = bz - half
        block_max_z = bz + half

        if aabb_overlap(
            player_min_x,
            player_min_y,
            player_min_z,
            player_max_x,
            player_max_y,
            player_max_z,
            block_min_x,
            block_min_y,
            block_min_z,
            block_max_x,
            block_max_y,
            block_max_z
        ):
            hits.append(
                (
                    bx,
                    by,
                    bz,
                    half
                )
            )

    return hits


def draw_ground():

    for x in range(-40, 41):

        p1 = project(
            (
                x,
                0,
                -40
            )
        )

        p2 = project(
            (
                x,
                0,
                140
            )
        )

        if p1 and p2:

            pygame.draw.line(
                screen,
                GRID,
                p1,
                p2
            )

    for z in range(-40, 141):

        p1 = project(
            (
                -40,
                0,
                z
            )
        )

        p2 = project(
            (
                40,
                0,
                z
            )
        )

        if p1 and p2:

            pygame.draw.line(
                screen,
                GRID,
                p1,
                p2
            )


def draw_crosshair():

    pygame.draw.line(
        screen,
        WHITE,
        (
            WIDTH // 2 - 10,
            HEIGHT // 2
        ),
        (
            WIDTH // 2 + 10,
            HEIGHT // 2
        ),
        2
    )

    pygame.draw.line(
        screen,
        WHITE,
        (
            WIDTH // 2,
            HEIGHT // 2 - 10
        ),
        (
            WIDTH // 2,
            HEIGHT // 2 + 10
        ),
        2
    )


def draw_fps():

    fps_text = font.render(
        f"FPS: {int(clock.get_fps())}/{FPS_LIMIT}",
        True,
        WHITE
    )

    screen.blit(
        fps_text,
        (
            10,
            10
        )
    )


ground_level = -1.8

running = True
while running:

    dt = clock.tick(FPS_LIMIT) / 1000

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                pygame.mouse.set_visible(True)
                pygame.event.set_grab(False)

                running = False

    mx, my = pygame.mouse.get_rel()

    yaw += mx * 0.003
    pitch -= my * 0.003

    pitch = max(
        -1.5,
        min(
            1.5,
            pitch
        )
    )

    keys = pygame.key.get_pressed()

    speed = MOVE_SPEED

    if keys[pygame.K_LSHIFT]:
        speed = SPRINT_SPEED

    speed *= dt

    move_x = 0
    move_z = 0

    if keys[pygame.K_w]:

        move_x += math.sin(yaw) * speed
        move_z += math.cos(yaw) * speed

    if keys[pygame.K_s]:

        move_x -= math.sin(yaw) * speed
        move_z -= math.cos(yaw) * speed

    if keys[pygame.K_a]:

        move_x -= math.cos(yaw) * speed
        move_z += math.sin(yaw) * speed

    if keys[pygame.K_d]:

        move_x += math.cos(yaw) * speed
        move_z -= math.sin(yaw) * speed

    if keys[pygame.K_SPACE]:

        jump_buffer = JUMP_BUFFER_TIME

    else:

        jump_buffer = max(
            0,
            jump_buffer - dt
        )

    grounded = False
    wall_contact = False

    player_x += move_x

    collisions = colliding_blocks(
        player_x,
        player_y,
        player_z
    )

    for bx, by, bz, half in collisions:

        wall_contact = True

        if move_x > 0:

            player_x = (
                bx -
                half -
                PLAYER_WIDTH
            )

        elif move_x < 0:

            player_x = (
                bx +
                half +
                PLAYER_WIDTH
            )

    player_z += move_z

    collisions = colliding_blocks(
        player_x,
        player_y,
        player_z
    )

    for bx, by, bz, half in collisions:
        wall_contact = True

        if move_z > 0:

            player_z = (
                bz -
                half -
                PLAYER_WIDTH
            )

        elif move_z < 0:

            player_z = (
                bz +
                half +
                PLAYER_WIDTH
            )

    y_velocity += GRAVITY * dt

    if wall_contact and y_velocity > 4:

        y_velocity = 4

    old_y = player_y

    player_y += y_velocity * dt

    collisions = colliding_blocks(
        player_x,
        player_y,
        player_z
    )

    for bx, by, bz, half in collisions:

        block_top = by - half
        block_bottom = by + half

        if (
            old_y <= block_top
            and
            y_velocity > 0
        ):

            player_y = block_top
            y_velocity = 0
            grounded = True

        elif (
            old_y - PLAYER_HEIGHT >= block_bottom
            and
            y_velocity < 0
        ):

            player_y = (
                block_bottom +
                PLAYER_HEIGHT
            )

            y_velocity = 0

    if player_y >= ground_level:

        player_y = ground_level
        y_velocity = 0
        grounded = True

    if grounded:

        coyote_timer = COYOTE_TIME

    else:

        coyote_timer = max(
            0,
            coyote_timer - dt
        )

    if (
        jump_buffer > 0
        and
        coyote_timer > 0
    ):

        y_velocity = JUMP_FORCE

        jump_buffer = 0
        coyote_timer = 0

    screen.fill(BACKGROUND)

    draw_ground()

    cubes = []

    for px, py, pz in platforms:

        dx = px - player_x
        dy = py - player_y
        dz = pz - player_z

        dist = (
            dx * dx +
            dy * dy +
            dz * dz
        )

        cubes.append(
            (
                dist,
                px,
                py,
                pz
            )
        )

    cubes.sort(
        key=lambda cube: cube[0],
        reverse=True
    )

    for _, px, py, pz in cubes:

        dx = px - player_x
        dz = pz - player_z

        if dx * dx + dz * dz > 1600:
            continue

        draw_cube(
            px,
            py,
            pz,
            BLOCK_SIZE
        )

    draw_crosshair()

    draw_fps()

    pygame.display.flip()

pygame.quit()
sys.exit()





