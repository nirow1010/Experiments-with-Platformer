import pygame
from pytmx.util_pygame import load_pygame
import fundamental
import sys



if __name__ =="__main__":
    pygame.init() # initiate pygame

    # set screen
    screen_size = (1600, 900)
    screen = pygame.display.set_mode(screen_size)
    tmx_data = load_pygame("tile_map/Tilemap.tmx")

    TILE_WIDTH, TILE_HEIGHT = tmx_data.tilewidth, tmx_data.tileheight
    MAPSIZE = pygame.math.Vector2(tmx_data.width * TILE_WIDTH, tmx_data.height * TILE_HEIGHT)

    sprite_group = fundamental.CameraGroup()
    collision_group = fundamental.CameraGroup()
    object_group = fundamental.CameraGroup()

    # set fps
    clock = pygame.time.Clock()
    FPS = 60

    # define character images variable
    punchingBag = fundamental.PunchingBag(500, 1328, object_group)
    player = fundamental.Player(428, 1328, object_group)
    background_surf = pygame.image.load("tiles/2 Background/Day/Background.png").convert_alpha()
    background_surf = pygame.transform.scale(background_surf, screen_size)
    background_rect = background_surf.get_rect(topleft = (0,0))
    offset = pygame.math.Vector2()

    # set tile
    for layer in tmx_data.visible_layers:
        if hasattr(layer, 'data'):
            for x,y,surf in layer.tiles():
                pos = (TILE_WIDTH * x, TILE_HEIGHT * y)
                if layer.name == "Ground":
                    fundamental.Tile(pos = pos, surf = surf, group = sprite_group)
                elif layer.name == "Collision":
                    fundamental.Tile(pos = pos, surf = surf, group = collision_group)


    # game's main loop
    running = True
    while(running):
        dt = clock.tick(FPS) / 10
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                sys.exit()

        if dt > 5: continue     

        background_offset = background_rect.topleft - offset
        screen.blit(background_surf, background_offset)

        sprite_group.update()
        collision_group.update()
        object_group.update(dt, collision_group)

        sprite_group.center_target_camera(player, MAPSIZE)
        collision_group.center_target_camera(player, MAPSIZE)
        object_group.center_target_camera(player, MAPSIZE)
        
        sprite_group.custom_draw(screen)
        collision_group.custom_draw(screen)
        object_group.custom_draw(screen)

        pygame.display.update()