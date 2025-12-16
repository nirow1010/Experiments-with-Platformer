import pygame



class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, surf, group):
        super().__init__(group)
        self.image = surf
        self.rect = self.image.get_rect(topleft = pos)



class CameraGroup(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.math.Vector2()
        self.half_w = self.display_surface.get_size()[0] // 2
        self.half_h = self.display_surface.get_size()[1] // 2

    def center_target_camera(self, target, mapSize):
        self.offset.x = pygame.math.clamp(target.rect.centerx - self.half_w, 0, mapSize.x - self.half_w * 2)
        self.offset.y = pygame.math.clamp(target.rect.centery - self.half_h, 0, mapSize.y - self.half_h * 2)

    def custom_draw(self, screen):
        for sprite in self.sprites():
            offset_pos = sprite.rect.topleft - self.offset
            if hasattr(sprite, "image"): self.display_surface.blit(sprite.image, offset_pos)
            if hasattr(sprite, "attack_collision_rect"):
                temp_rect = pygame.Rect((sprite.attack_collision_rect.x - self.offset.x, sprite.attack_collision_rect.y - self.offset.y, sprite.attack_collision_rect.w, sprite.attack_collision_rect.h))
            else:
                temp_rect = pygame.Rect((sprite.rect.x - self.offset.x, sprite.rect.y - self.offset.y, sprite.rect.w, sprite.rect.h))

            if hasattr(sprite, "image"): 
                pygame.draw.rect(screen, (255, 0, 0), temp_rect, 1)
            else:
                pygame.draw.rect(screen, (255, 0, 0), temp_rect)



class Spritesheet():
    def __init__(self, image, sprite_size, delay_time, scale = 1, colour_key = None):
        self.sheet = image
        self.sprite_size = sprite_size

        self.delta_time = 0
        self.delay_time = delay_time
        self.scale = scale
        self.colour_key = colour_key

        self.sprite_index = 0
        self.total_sprite_count = self.sheet.get_width() // self.sprite_size[0]

    def get_image(self, facing_left):
        image = pygame.Surface(self.sprite_size).convert_alpha()
        image.blit(self.sheet, (0, 0), ((self.sprite_index * self.sprite_size[0]), 0, *self.sprite_size))
        image = pygame.transform.scale_by(image, self.scale)
        image = pygame.transform.flip(image, facing_left, False)
        image.set_colorkey(self.colour_key)
        return image
    
    def get_next_image(self, dt, facing_left):
        self.delta_time += dt
        if self.delta_time >= self.delay_time:
            self.delta_time = 0
            self.sprite_index += 1
            if self.sprite_index >= self.total_sprite_count: self.reset_sprite_index()
        return self.get_image(facing_left)
    
    def reset_sprite_index(self):
        self.sprite_index = 0



class UnrepeatableSpritesheet(Spritesheet):
    def __init__(self, image, sprite_size, delay_time, scale, colour_key):
        super().__init__(image, sprite_size, delay_time, scale, colour_key)
    
    def get_next_image(self, dt, facing_right):
        self.delta_time += dt
        if self.delta_time >= self.delay_time:
            self.delta_time = 0
            self.sprite_index += 1
            if self.sprite_index >= self.total_sprite_count: self.sprite_index = self.total_sprite_count - 1
        return self.get_image(facing_right)



class PartialRect(pygame.Rect):
    def __init__(self, standard_rect, offset_lefttop, offset_rightbottom):
        super().__init__(standard_rect.x + standard_rect.w * offset_lefttop[0],
                         standard_rect.y + standard_rect.h * offset_lefttop[1], 
                         (offset_rightbottom[0] - offset_lefttop[0]) * standard_rect.w, 
                         (offset_rightbottom[1] - offset_lefttop[1]) * standard_rect.h)
        self.standard_rect = standard_rect
        self.offset_pos = offset_lefttop
        
    def get_main_rect_location(self):
        return (self.x - self.standard_rect.w * self.offset_pos[0], self.y - self.standard_rect.h * self.offset_pos[1])
    
    def set_location_by_standard_rect(self, facing_left = False):
        offset_width, offset_height = self.standard_rect.w * self.offset_pos[0], self.standard_rect.h * self.offset_pos[1]
        if not facing_left: 
            self.topleft = self.standard_rect.x + offset_width, self.standard_rect.y + offset_height
        else:
            self.topright = self.standard_rect.right - offset_width, self.standard_rect.y + offset_height



class InputHandler:
    def __init__(self):
        self.xInput = 0
        self.yInput = 0
        self.attackInput = False

    def checkKeyInput(self):
        self.resetInput()
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT]:
            self.xInput -= 1
        if key[pygame.K_RIGHT]:
            self.xInput += 1
        if key[pygame.K_UP]:
            self.yInput += 1
        if key[pygame.K_SPACE]:
            self.attackInput = True
    
    def resetInput(self):
        self.xInput = 0
        self.yInput = 0
        self.attackInput = False



class Weapon():
    def __init__(self, spritesheets, user_rect, offset_lefttop, offset_rightbottom):
        self.attack_range_rect = PartialRect(user_rect, offset_lefttop, offset_rightbottom)
        self.combo_able, self.shouldCombo = False, False
        self.attack_index, self.attacking_time = 0, 0
        self.spritesheets = spritesheets

    def using(self, dt, user):
        delayTime = self.spritesheets[self.attack_index].delay_time * (self.spritesheets[self.attack_index].total_sprite_count - 1)
        normalizedTime = self.attacking_time / delayTime
        nextAttackableTime = 0.6

        self.attacking_time += dt
        self.attack_able = False
        self.combo_able = False
        if normalizedTime >= nextAttackableTime:
            self.combo_able = True

        if normalizedTime >= 1:
            if self.shouldCombo and self.attack_index < len(self.spritesheets) - 1:
                self.attacking_time = 0
                self.attack_index += 1
                self.shouldCombo = False
            else:
                self.reset_attack(user)

    def use_ability(self):
        return
    
    def set_location(self, facing_left):
        self.attack_range_rect.set_location_by_standard_rect(facing_left)

    def reset_attack(self, user):
        user.is_attacking = False
        user.attack_able = True
        self.combo_able, self.shouldCombo = False, False
        self.attack_index = 0
        self.attacking_time = 0
        self.spritesheets[self.attack_index].reset_sprite_index()



class Character(pygame.sprite.Sprite):
    def __init__(self, x, y, group):
        super().__init__(group)
        self.FACING_LEFT = False
        self.is_jumping, self.on_ground = False, False
        self.is_attacking, self.attack_able = False, True
        self.gravity, self.frictionRate, self.y_impulse, self.scale_num = 0.35, -.15, 13, 4
        self.position, self.velocity, self.acceleration = pygame.math.Vector2(x, y), pygame.math.Vector2(0, 0), pygame.math.Vector2(0, self.gravity)
        self.rect = None
        self.collision_rect = None

    def update(self, dt, tiles):
        self.set_facing_direction()
        self.set_animation(dt)

        self.horizontal_movement(dt)
        self.checkCollisionsx(tiles)
        self.vertical_movement(dt)
        self.checkCollisionsy(tiles)

        self.attack_handler(dt)
        self.set_rect_location()
    
    def horizontal_movement(self, dt):
        self.acceleration.x += self.velocity.x * self.frictionRate
        self.velocity.x += self.acceleration.x * dt
        self.limit_velocity(20)
        self.position.x += self.velocity.x * dt + (self.acceleration.x * .5) * (dt * dt)
        self.collision_rect.x = self.position.x

    def vertical_movement(self, dt):
        self.velocity.y += self.acceleration.y * dt
        if self.velocity.y > 17: self.velocity.y = 17
        self.position.y += self.velocity.y * dt + (self.acceleration.y * .5) * (dt * dt)
        self.collision_rect.bottom = self.position.y

    def get_colliders(self, tiles):
        colliders = []
        for tile in tiles:
            if self.collision_rect.colliderect(tile):
                colliders.append(tile)
        return colliders
    
    def checkCollisionsx(self, tiles):
        collisions = self.get_colliders(tiles)
        for tile in collisions:
            if self.velocity.x > 0:
                self.position.x = tile.rect.left - self.collision_rect.w
            elif self.velocity.x < 0:
                self.position.x = tile.rect.right
            self.collision_rect.x = self.position.x

    def checkCollisionsy(self, tiles):
        self.on_ground = False
        collisions = self.get_colliders(tiles)
        for tile in collisions:
            if self.velocity.y > 0:
                self.on_ground = True
                self.is_jumping = False
                self.position.y = tile.rect.top
            elif self.velocity.y < 0:
                self.position.y = tile.rect.bottom + self.collision_rect.h
            self.velocity.y = 0
            self.collision_rect.bottom = self.position.y
        
    def jump(self):
        if self.on_ground and not self.is_attacking:
            self.is_jumping = True
            self.velocity.y -= self.y_impulse
            self.on_ground = False

    def limit_velocity(self, max_vel):
        self.velocity.x = max(-max_vel, min(self.velocity.x, max_vel))
        if abs(self.velocity.x) < .01: self.velocity.x = 0

    def set_facing_direction(self):
        if self.velocity.x > 0:
            self.FACING_LEFT = False
        elif self.velocity.x < 0:
            self.FACING_LEFT = True

    def set_rect_location(self):
        pass
    
    def attack_handler(self, dt):
        pass

    def attack(self):
        pass

    def set_animation(self, dt):
        pass



class PunchingBag(Character):
    def __init__(self, x, y, group):
        super().__init__(x, y, group)
        self.rect = pygame.Rect(x, y, 64, 128)
        margin = (5 / 128) / self.scale_num
        self.collision_rect = PartialRect(self.rect, (margin, margin), (1 - margin, 1 - margin))

    def set_facing_direction(self):
        super().set_facing_direction()
    
    def set_rect_location(self):
        self.rect.x, self.rect.y = self.collision_rect.get_main_rect_location()

    def attack_handler(self, dt):
        return

    def attack(self):
        return

    def set_animation(self, dt):
        return



class Player(Character):
    def __init__(self, x, y, group):
        super().__init__(x, y, group)
        self.inputHandler = InputHandler()

        self.idle_sheet = Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/idle.png"), (50, 37), 12, self.scale_num, (0, 0, 0))
        self.run_sheet = Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/run.png"), (50, 37), 8, self.scale_num, (0, 0, 0))
        self.jump_sheet = UnrepeatableSpritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/jump1.png"), (50, 37), 4, self.scale_num, (0, 0, 0))
        self.fall_sheet = Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/fall.png"), (50, 37), 12, self.scale_num, (0, 0, 0))
        attack_sheet = (Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/attack1.png"), (50, 37), 10, self.scale_num, (0, 0, 0)),
                            Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/attack2.png"), (50, 37), 10, self.scale_num, (0, 0, 0)),
                            Spritesheet(pygame.image.load("assets/Adventurer/Individual Sprites/attack3.png"), (50, 37), 8, self.scale_num, (0, 0, 0)))
        self.current_sheet = self.idle_sheet
        
        self.image = self.idle_sheet.get_image(self.FACING_LEFT)
        self.rect = self.image.get_rect()
        margin = (5 / 128) / self.scale_num
        self.collision_rect = PartialRect(self.rect, (20/50 + margin, 8/37 + margin), (30/50 - margin, 35/37 - margin))

        self.first_weapon = Weapon(attack_sheet, self.rect, (22/50, 0), (49/50, 32/37))


    def update(self, dt, tiles):
        self.keyInput()
        super().update(dt, tiles)

    
    def keyInput(self):
        self.inputHandler.checkKeyInput()
        self.acceleration.x = 0
        if not self.is_attacking:
            self.acceleration.x = self.inputHandler.xInput * 0.75

        if self.inputHandler.yInput == 1:
            self.jump()
        
        if self.inputHandler.attackInput:
            self.attack()

    
    def set_rect_location(self):
        self.rect.x, self.rect.y = self.collision_rect.get_main_rect_location()
        self.first_weapon.set_location(self.FACING_LEFT)

    
    def attack_handler(self, dt):
        if self.is_attacking:
            self.first_weapon.using(dt, self)

    def attack(self):
        if self.attack_able:
            self.is_attacking = True
        if self.is_attacking and self.first_weapon.combo_able:
            self.first_weapon.shouldCombo = True


    def set_animation(self, dt):
        previous_sheet = self.current_sheet

        if self.on_ground:
            if abs(self.velocity.x) < 2:
                self.current_sheet = self.idle_sheet
            elif abs(self.velocity.x) >= 2:
                self.current_sheet = self.run_sheet
        else:
            if self.velocity.y <= 0:
                self.current_sheet = self.jump_sheet
            else:
                self.current_sheet = self.fall_sheet
        
        if self.is_attacking:
                self.current_sheet = self.first_weapon.spritesheets[self.first_weapon.attack_index]

        if previous_sheet != self.current_sheet:
            previous_sheet.reset_sprite_index()
            
        self.image = self.current_sheet.get_next_image(dt, self.FACING_LEFT)