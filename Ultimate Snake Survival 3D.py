import random
import time
import math
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

GRID_SIZE = 20
CELL_SIZE = 1.0
MOVE_INTERVAL = 0.25
SPEED_CHANGE_DURATION = 5
COLOR_CHANGE_DURATION = 5
MAX_FOODS = 5
NORMAL_FOOD = 0
GOLDEN_FOOD = 1
SPEED_FOOD = 2
SLOW_FOOD = 3
POISON_FOOD = 4
LENGTH_FOOD = 5
EASY = 0
MEDIUM = 1
HARD = 2

class SnakeSegment:
    def __init__(self, position, direction):
        self.position = position
        self.base_position = position
        self.direction = direction
        self.target_position = position
        self.target_direction = direction
        self.animation_progress = 1.0
        self.wiggle_phase = random.uniform(0, 2 * math.pi)
        self.wiggle_speed = random.uniform(3.5, 6.0)
        self.wiggle_amplitude = random.uniform(0.18, 0.28)
        self.wiggle_offset = (0.0, 0.0, 0.0)
        self.shape_type = random.choice(["box", "cylinder"])
        self.shape_scale = random.uniform(0.85, 1.05)

class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        initial_pos = (0, 0, 0)
        initial_dir = (1, 0, 0)  
        self.segments = [
            SnakeSegment(initial_pos, initial_dir),
            SnakeSegment((-1, 0, 0), initial_dir),
            SnakeSegment((-2, 0, 0), initial_dir),
            SnakeSegment((-3, 0, 0), initial_dir),
            SnakeSegment((-4, 0, 0), initial_dir),
            SnakeSegment((-5, 0, 0), initial_dir)
        ]
        self.grow_pending = 0
        self.direction = initial_dir
        self.base_color = self.snake_color()
        self.current_color = self.base_color
        self.speed_multiplier = 1.0
        self.color_change_time = 0
        self.speed_change_time = 0
        self.last_color_change = 0
        self.length = 6

    def snake_color(self):
        return (
            random.uniform(0.2, 0.9),
            random.uniform(0.2, 0.9),
            random.uniform(0.2, 0.9)
        )

    def move(self):
        current_time = time.time()

        if current_time > self.speed_change_time:
            self.speed_multiplier = 1.0

        if current_time > self.color_change_time and self.current_color != self.base_color:
            if not (self.speed_multiplier != 1.0 and current_time < self.speed_change_time):
                self.current_color = self.base_color

        move_speed = 0.5 * self.speed_multiplier
        for index, segment in enumerate(self.segments):
            if segment.animation_progress < 1.0:
                segment.animation_progress = min(1.0, segment.animation_progress + move_speed)
                t = segment.animation_progress
                segment.base_position = (
                    segment.base_position[0] * (1-t) + segment.target_position[0] * t,
                    segment.base_position[1] * (1-t) + segment.target_position[1] * t,
                    segment.base_position[2] * (1-t) + segment.target_position[2] * t
                )
                segment.direction = (
                    segment.direction[0] * (1-t) + segment.target_direction[0] * t,
                    segment.direction[1] * (1-t) + segment.target_direction[1] * t,
                    segment.direction[2] * (1-t) + segment.target_direction[2] * t
                )

            forward = segment.direction
            forward_length = math.sqrt(forward[0]**2 + forward[1]**2 + forward[2]**2)
            if forward_length > 0.0:
                forward = (forward[0] / forward_length,
                           forward[1] / forward_length,
                           forward[2] / forward_length)
            else:
                forward = (1.0, 0.0, 0.0)

            right = (forward[2], 0.0, -forward[0])
            body_factor = 1.0 + 1.2 * (index / max(1, len(self.segments) - 1))
            wiggle_value = math.sin(current_time * segment.wiggle_speed + segment.wiggle_phase) * segment.wiggle_amplitude * body_factor
            vertical_value = math.cos(current_time * segment.wiggle_speed * 1.8 + segment.wiggle_phase) * (segment.wiggle_amplitude * 0.55) * body_factor
            segment.wiggle_offset = (
                right[0] * wiggle_value,
                vertical_value,
                right[2] * wiggle_value
            )
            segment.position = (
                segment.base_position[0] + segment.wiggle_offset[0],
                segment.base_position[1] + segment.wiggle_offset[1],
                segment.base_position[2] + segment.wiggle_offset[2]
            )

        if self.segments[0].animation_progress >= 1.0:
            head = self.segments[0]
            new_head_pos = (
                head.target_position[0] + self.direction[0],
                head.target_position[1] + self.direction[1],
                head.target_position[2] + self.direction[2]
            )

            prev_pos = head.target_position
            prev_dir = head.target_direction
            head.target_position = new_head_pos
            head.target_direction = self.direction
            head.animation_progress = 0.0

            for i in range(1, len(self.segments)):
                current_segment = self.segments[i]
                temp_pos = current_segment.target_position
                temp_dir = current_segment.target_direction
                current_segment.target_position = prev_pos
                current_segment.target_direction = prev_dir
                current_segment.animation_progress = 0.0
                prev_pos = temp_pos
                prev_dir = temp_dir

            if self.grow_pending > 0:
                new_segment = SnakeSegment(prev_pos, prev_dir)
                new_segment.shape_type = random.choice(["box", "cylinder"])
                new_segment.shape_scale = random.uniform(0.85, 1.05)
                self.segments.append(new_segment)
                self.grow_pending -= 1
                self.length += 1

    def change_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1, new_dir[2] * -1) != self.direction:
            self.direction = new_dir

    def draw_segment(self, segment, index):
        glPushMatrix()
        glTranslatef(*segment.position)
        dx, dy, dz = segment.direction
        if dx != 0 or dz != 0:
            angle = math.degrees(math.atan2(dx, dz))
            glRotatef(angle, 0, 1, 0)

        if index == 0:
            glColor3f(0.0, 0.0, 1.0)  
            glutSolidSphere(0.5, 16, 16)
            glColor3f(1.0, 1.0, 1.0)
            glPushMatrix()
            glTranslatef(0.2, 0.2, 0.3)
            glutSolidSphere(0.1, 8, 8)
            glTranslatef(-0.4, 0, 0)
            glutSolidSphere(0.1, 8, 8)
            glPopMatrix()
        else:
            size = 0.65 * (0.9 + 0.1 * (index / len(self.segments))) * segment.shape_scale
            color_factor = 0.7 + 0.3 * (index / len(self.segments))
            glColor3f(
                self.current_color[0] * color_factor,
                self.current_color[1] * color_factor,
                self.current_color[2] * color_factor
            )
            if segment.shape_type == "box":
                glutSolidCube(size)
            else:
                glutSolidSphere(size * 0.75, 16, 16)

        glPopMatrix()

    def grow(self, amount):
        self.grow_pending += amount

    def check_collision(self, obstacles, ignore_obstacles=False):
        for segment in self.segments:
            seg_pos = segment.target_position

            if (abs(seg_pos[0]) >= GRID_SIZE // 2 or
                abs(seg_pos[1]) >= GRID_SIZE // 2 or
                abs(seg_pos[2]) >= GRID_SIZE // 2):
                return True

            if not ignore_obstacles:
                for obstacle in obstacles:
                    if obstacle.check_collision(seg_pos):
                        return True
        if not ignore_obstacles:
            head_pos = self.segments[0].target_position
            for segment in self.segments[1:]:
                if segment.target_position == head_pos:
                    return True
        return False
    def apply_food_effect(self, food_type):
        current_time = time.time()
        if food_type == NORMAL_FOOD:
            self.grow(1)
        elif food_type == GOLDEN_FOOD:
            self.grow(1)
            self.current_color = (0.9, 0.8, 0.1)
            self.color_change_time = current_time + COLOR_CHANGE_DURATION
        elif food_type == SPEED_FOOD:
            self.speed_multiplier = 2.0
            self.speed_change_time = current_time + SPEED_CHANGE_DURATION
            self.current_color = (0.0, 0.0, 1.0)
        elif food_type == SLOW_FOOD:
            self.speed_multiplier = 0.5
            self.speed_change_time = current_time + SPEED_CHANGE_DURATION
            self.current_color = (0.6, 0.2, 0.8)
        elif food_type == POISON_FOOD:
            self.current_color = (0.0, 1.0, 0.0)
            self.color_change_time = current_time + COLOR_CHANGE_DURATION
        elif food_type == LENGTH_FOOD:
            if self.length > 6:
                segments_to_remove = self.length - 6
                self.segments = self.segments[:len(self.segments) - segments_to_remove]
                self.length = 6
            elif self.length < 6:
                segments_to_add = 6 - self.length
                self.grow(segments_to_add)
            self.current_color = (0.8, 0.2, 0.9)
            self.color_change_time = current_time + COLOR_CHANGE_DURATION

class Food:
    def __init__(self):
        self.position = (0, 0, 0)
        self.type = NORMAL_FOOD
        self.spawn_time = 0
        self.duration = 8
        self.active = False
        self.rotation = 0

    def spawn(self, snake_segments, obstacles):
        while True:
            self.position = (
                random.randint(-GRID_SIZE//2 + 1, GRID_SIZE//2 - 1),
                0,
                random.randint(-GRID_SIZE//2 + 1, GRID_SIZE//2 - 1)
            )

            occupied = any(seg.target_position == self.position for seg in snake_segments)
            if occupied:
                continue

            if any(obs.position == self.position and obs.is_active for obs in obstacles):
                continue
            break

        rand = random.random()
        if rand < 0.5:
            self.type = NORMAL_FOOD
            self.duration = 8
        elif rand < 0.65:
            self.type = GOLDEN_FOOD
            self.duration = 8
        elif rand < 0.75:
            self.type = SPEED_FOOD
            self.duration = 8
        elif rand < 0.83:
            self.type = SLOW_FOOD
            self.duration = 10
        elif rand < 0.90:
            self.type = POISON_FOOD
            self.duration = 8
        else:
            self.type = LENGTH_FOOD
            self.duration = 8

        self.spawn_time = time.time()
        self.active = True
        self.rotation = random.uniform(0, 360)

    def update(self):
        if self.active:
            self.rotation = (self.rotation + 0.5) % 360
    def check_expired(self):
        if not self.active:
            return False
        return time.time() > self.spawn_time + self.duration

    def draw(self):
        if not self.active:
            return

        glPushMatrix()
        glTranslatef(*self.position)
        glRotatef(self.rotation, 0, 1, 0)

        if self.type == NORMAL_FOOD:
            
            glColor3f(0.0, 1.0, 1.0)
            glutSolidSphere(0.4, 16, 16)
        elif self.type == GOLDEN_FOOD:
            
            glColor3f(0.9, 0.8, 0.1)
            glutSolidCube(0.6)
        elif self.type == SPEED_FOOD:
            
            glColor3f(0.0, 0.5, 1.0)
            glutSolidSphere(0.4, 16, 16)
        elif self.type == SLOW_FOOD:
            
            glColor3f(0.6, 0.2, 0.8)
            glutSolidCube(0.6)
        elif self.type == POISON_FOOD:
            
            glColor3f(0.0, 1.0, 0.0)
            glutSolidSphere(0.4, 16, 16)
        elif self.type == LENGTH_FOOD:
           
            glColor3f(0.8, 0.2, 0.9)
            glutSolidCube(0.6)

        glPopMatrix()

class Obstacle:
    def __init__(self, position, difficulty, is_boundary=False):
        self.position = list(position)
        self.difficulty = difficulty
        self.is_boundary = is_boundary
        self.rotation = random.uniform(0, 360)
        self.scale = random.uniform(0.8, 1.2)
        self.color = (
            random.uniform(0.2, 1.0),
            random.uniform(0.2, 1.0),
            random.uniform(0.2, 1.0)
        )
        self.is_active = True
        self.move_direction = [0, 0, 0]
        self.move_speed = 0.0
        self.move_range = 0.0
        self.origin = list(position)
        self.pulse_speed = random.uniform(0.05, 0.1)

        if difficulty == HARD and not is_boundary:
            axis = random.choice([0, 2])  # X or Z axis
            self.move_direction[axis] = random.choice([-1, 1])
            self.move_speed = random.uniform(0.04, 0.06)
            self.move_range = random.uniform(3.0, 4.0)

    def update(self):
        if self.difficulty == HARD and self.is_active and not self.is_boundary:

            new_pos = [
                self.position[0] + self.move_direction[0] * self.move_speed,
                self.position[1],
                self.position[2] + self.move_direction[2] * self.move_speed
            ]

            boundary_min = -GRID_SIZE//2 + 1
            boundary_max = GRID_SIZE//2 - 1

            if new_pos[0] < boundary_min or new_pos[0] > boundary_max:
                self.move_direction[0] *= -1
                new_pos[0] = max(boundary_min, min(boundary_max, new_pos[0]))

            if new_pos[2] < boundary_min or new_pos[2] > boundary_max:
                self.move_direction[2] *= -1
                new_pos[2] = max(boundary_min, min(boundary_max, new_pos[2]))

            self.position = new_pos

    def check_collision(self, position):
        if not self.is_active:
            return False
        dx = position[0] - self.position[0]
        dz = position[2] - self.position[2]
        distance = math.sqrt(dx*dx + dz*dz)
        return distance < 0.8

    def draw(self):
        if not self.is_active:
            return
        glPushMatrix()
        glTranslatef(*self.position)
        glRotatef(self.rotation, 0, 1, 0)
        glScalef(self.scale, self.scale, self.scale)
        trunk_color_factor = 1.0 if self.is_boundary else 0.8
        glColor3f(0.45 * trunk_color_factor, 0.22 * trunk_color_factor, 0.05 * trunk_color_factor)
        glPushMatrix()
        glTranslatef(0, 0.5, 0)
        glRotatef(90, 1, 0, 0)
        quad = gluNewQuadric()
        gluCylinder(quad, 0.15, 0.15, 0.8, 12, 8)
        glPopMatrix()
    
        if self.is_boundary:
            glColor3f(0.1, 0.7, 0.15)  
        else:
            glColor3f(self.color[0] * 0.5, self.color[1] * 0.5, self.color[2] * 0.5)
        
        glPushMatrix()
        glTranslatef(0, 1.05, 0)
        glutSolidSphere(0.55, 20, 20)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 1.35, 0)
        glutSolidSphere(0.60, 20, 20)
        glPopMatrix()
        
        
        glPushMatrix()
        glTranslatef(0, 1.65, 0)
        glutSolidSphere(0.50, 20, 20)
        glPopMatrix()
        
        
        glPushMatrix()
        glTranslatef(0, 1.95, 0)
        glutSolidSphere(0.35, 16, 16)
        glPopMatrix()
        
        
        glPushMatrix()
        glTranslatef(-0.25, 1.35, 0)
        glutSolidSphere(0.40, 16, 16)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0.25, 1.35, 0)
        glutSolidSphere(0.40, 16, 16)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, 1.35, 0.25)
        glutSolidSphere(0.40, 16, 16)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, 1.35, -0.25)
        glutSolidSphere(0.40, 16, 16)
        glPopMatrix()

        glPopMatrix()

class Game:
    def __init__(self):
        self.snake = Snake()
        self.foods = []
        self.obstacles = []
        self.score = 0
        self.game_over = False
        self.paused = False
        self.last_move_time = 0
        self.next_food_spawn = time.time() + random.uniform(1, 3)
        self.camera_mode = 2  
        self.camera_angle_x = 30
        self.camera_angle_y = 45
        self.camera_distance = 15
        self.difficulty = EASY
        self.selecting_difficulty = True
        self.last_obstacle_move = 0
        self.obstacle_move_interval = 0.02
        self.cheat_mode = False
        self.high_score = 0

    def find_nearest_food(self):
        if not self.foods:
            return None
        head_pos = self.snake.segments[0].target_position
        nearest_food = min(self.foods, key=lambda f: math.sqrt(
            (f.position[0] - head_pos[0])**2 +
            (f.position[2] - head_pos[2])**2
        ))
        return nearest_food
    
    def calculate_best_direction(self, target_pos, ignore_obstacles=False):
        head_pos = self.snake.segments[0].target_position
        current_dir = self.snake.direction
        all_directions = [
            (1, 0, 0),    
            (-1, 0, 0),   
            (0, 0, 1),    
            (0, 0, -1)    
        ]
        
       
        opposite_dir = (-current_dir[0], -current_dir[1], -current_dir[2])
        valid_directions = [d for d in all_directions if d != opposite_dir]
        
        safe_directions = []
        for direction in valid_directions:
            new_x = head_pos[0] + direction[0]
            new_z = head_pos[2] + direction[2]
            new_pos = (new_x, 0, new_z)
            if self.is_position_safe(new_pos, ignore_obstacles):
                safe_directions.append(direction)
        
        if not safe_directions:
            return current_dir
        
        best_dir = current_dir
        best_score = float('inf')
        
        for direction in safe_directions:
            new_x = head_pos[0] + direction[0]
            new_z = head_pos[2] + direction[2]
            dist = abs(target_pos[0] - new_x) + abs(target_pos[2] - new_z)
            
            if dist < best_score:
                best_score = dist
                best_dir = direction
        
        return best_dir

    def is_position_safe(self, pos, ignore_obstacles=False):
        x, y, z = pos
        if abs(x) >= GRID_SIZE // 2 or abs(z) >= GRID_SIZE // 2:
            return False
        if not ignore_obstacles:
            for obstacle in self.obstacles:
                if obstacle.check_collision(pos):
                    return False
        for segment in self.snake.segments[1:]:
            if segment.target_position == pos:
                return False
        return True
    def generate_obstacles(self):
        self.obstacles = [] 

        for x in range(-GRID_SIZE//2, GRID_SIZE//2 + 1):
            for z in [-GRID_SIZE//2, GRID_SIZE//2]:
                obstacle = Obstacle((x, 0, z), self.difficulty, is_boundary=True)
                self.obstacles.append(obstacle)
        for z in range(-GRID_SIZE//2 + 1, GRID_SIZE//2):
            for x in [-GRID_SIZE//2, GRID_SIZE//2]:
                obstacle = Obstacle((x, 0, z), self.difficulty, is_boundary=True)

                self.obstacles.append(obstacle)

        obstacle_count = {
            EASY: 0,
            MEDIUM: 10,
            HARD: 5  
        }[self.difficulty]

        for _ in range(obstacle_count):
            while True:
                pos = (
                    random.randint(-GRID_SIZE//2 + 1, GRID_SIZE//2 - 1),
                    0,
                    random.randint(-GRID_SIZE//2 + 1, GRID_SIZE//2 - 1)
                )
                if not any(seg.target_position == pos for seg in self.snake.segments) and pos != (0, 0, 0):
                    self.obstacles.append(Obstacle(pos, self.difficulty))
                    break

    def update_obstacles(self):
        current_time = time.time()
        if current_time - self.last_obstacle_move > self.obstacle_move_interval:
            for obstacle in self.obstacles:
                obstacle.update()
            self.last_obstacle_move = current_time

    def update(self):
        if self.game_over or self.paused or self.selecting_difficulty:
            return

        current_time = time.time()

        self.update_obstacles()

        if len(self.foods) < MAX_FOODS and current_time > self.next_food_spawn:
            new_food = Food()
            new_food.spawn(self.snake.segments, self.obstacles)
            self.foods.append(new_food)
            self.next_food_spawn = current_time + random.uniform(1, 3)
        for food in self.foods[:]:
            food.update()
            if food.check_expired():
                self.foods.remove(food)
        move_interval = MOVE_INTERVAL / self.snake.speed_multiplier
        if current_time - self.last_move_time > move_interval:
            if self.cheat_mode:
                nearest_food = self.find_nearest_food()
                if nearest_food:
                    new_dir = self.calculate_best_direction(nearest_food.position, self.cheat_mode)
                    self.snake.change_direction(new_dir)
            
            if self.camera_mode in [0, 1]:  
                self.snake.move()
            else:  
                self.snake.move()
            self.last_move_time = current_time

            head_pos = self.snake.segments[0].target_position
            for food in self.foods[:]:
                if food.position == head_pos:
                    self.snake.apply_food_effect(food.type)
                    self.score += 1 if food.type == NORMAL_FOOD else 3
                    if self.score > self.high_score:
                        self.high_score = self.score
                    self.foods.remove(food)

            if self.snake.check_collision(self.obstacles, self.cheat_mode):
                self.game_over = True

    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = 1000.0 / 750.0
        fov = 60 if self.camera_mode == 2 else 45
        gluPerspective(fov, aspect, 0.1, 100)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        if not self.selecting_difficulty:
            head_pos = self.snake.segments[0].target_position if len(self.snake.segments) > 0 else (0, 0, 0)
            head_dir = self.snake.direction if len(self.snake.segments) > 0 else (0, 0, -1)

            if self.camera_mode == 0:  # First-Person View
                
                look_at = (
                    head_pos[0] + head_dir[0],
                    head_pos[1] + head_dir[1],
                    head_pos[2] + head_dir[2]
                )
                gluLookAt(
                    head_pos[0], head_pos[1] + 0.8, head_pos[2]- 0.2,  
                    look_at[0], head_pos[1] + 0.5, look_at[2],    
                    0, 1, 0                                       
                )
            elif self.camera_mode == 1:  
                if len(self.snake.segments) > 1:
                    tail_dir = (
                        head_pos[0] - self.snake.segments[1].target_position[0],
                        head_pos[1] - self.snake.segments[1].target_position[1],
                        head_pos[2] - self.snake.segments[1].target_position[2]
                    )
                    length = math.sqrt(tail_dir[0]**2 + tail_dir[1]**2 + tail_dir[2]**2)
                    if length > 0:
                        tail_dir = (tail_dir[0]/length, tail_dir[1]/length, tail_dir[2]/length)
                else:
                    tail_dir = (0, 0, -1)

                cam_pos = (
                    head_pos[0] - tail_dir[0] * 4,
                    head_pos[1] + 2.0,
                    head_pos[2] - tail_dir[2] * 4
                )

                gluLookAt(
                    cam_pos[0], cam_pos[1], cam_pos[2],
                    head_pos[0], head_pos[1] + 0.5, head_pos[2],
                    0, 1, 0
                )
            elif self.camera_mode == 2: 
                gluLookAt(
                    0, 25, 0,
                    0, 0, 0,
                    0, 0, -1
               )
            elif self.camera_mode == 3:  
                gluLookAt(0, 10, -self.camera_distance,
                          0, 0, 0,
                          0, 1, 0)
                glRotatef(self.camera_angle_x, 1, 0, 0)
                glRotatef(self.camera_angle_y, 0, 1, 0)
        
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(-GRID_SIZE//2, -0.5, -GRID_SIZE//2)
        glVertex3f(GRID_SIZE//2, -0.5, -GRID_SIZE//2)
        glVertex3f(GRID_SIZE//2, -0.5, GRID_SIZE//2)
        glVertex3f(-GRID_SIZE//2, -0.5, GRID_SIZE//2)
        glEnd()

        for x in range(-GRID_SIZE//2, GRID_SIZE//2):
            for z in range(-GRID_SIZE//2, GRID_SIZE//2):
                offset = 0.5 if z % 2 == 0 else 0.0

                if (x + z) % 2 == 0:
                    glColor3f(0.6, 0.2, 0.2)  
                else:
                    glColor3f(0.5, 0.15, 0.15)

                glBegin(GL_QUADS)
                glVertex3f(x + offset, -0.49, z)
                glVertex3f(x + 1 + offset, -0.49, z)
                glVertex3f(x + 1 + offset, -0.49, z + 1)
                glVertex3f(x + offset, -0.49, z + 1)
                glEnd()

        for i, segment in enumerate(self.snake.segments):
            self.snake.draw_segment(segment, i)

        for food in self.foods:
            food.draw()

        for obstacle in self.obstacles:
            obstacle.draw()

        camera_modes = ["First-Person", "Third-Person", "Top-Down", "Free-Look"]
        difficulties = ["Easy", "Medium", "Hard"]

        if not self.selecting_difficulty:
            self.draw_text(f"Score: {self.score}", -0.9, 0.9,(1, 1, 0))
            self.draw_text(f"Length: {self.snake.length}", -0.9, 0.8,(0, 1, 1))
            self.draw_text(f"Difficulty: {difficulties[self.difficulty]}", -0.9, 0.7,(1, 0.5, 0))
            self.draw_text(f"Camera: {camera_modes[self.camera_mode]}", -0.9, 0.6,(0.7, 1, 0.7))
            self.draw_text(f"Cheat Mode: {'ON' if self.cheat_mode else 'OFF'}", -0.9, 0.5,(1, 0, 0))
            self.draw_text(f"High Score: {self.high_score}", -0.9, 0.4, (1, 0.8, 0))
            self.draw_text("WASD: Move | C: Cheat | V: Camera | P: Pause | R: Menu", -0.9, -0.9)

            if self.game_over:
                self.draw_text("GAME OVER", -0.2, 0)
                self.draw_text("Press R to return to menu", -0.3, -0.1)

            if self.paused:
                self.draw_text("PAUSED", -0.15, 0)
        else:
            glColor3f(1.0, 1.0, 1.0)
            self.draw_text("Select Difficulty", -0.3, 0.5)

            glColor3f(1.0, 1.0, 0.0)
            if self.difficulty == EASY:
                self.draw_text("> EASY <", -0.15, 0.2)
            else:
                self.draw_text("EASY", -0.1, 0.2)

            if self.difficulty == MEDIUM:
                self.draw_text("> MEDIUM <", -0.2, 0.0)
            else:
                self.draw_text("MEDIUM", -0.15, 0.0)

            if self.difficulty == HARD:
                self.draw_text("> HARD <", -0.15, -0.2)
            else:
                self.draw_text("HARD", -0.1, -0.2)

            glColor3f(1.0, 1.0, 1.0)
            self.draw_text("Press ENTER to start", -0.3, -0.5)
            self.draw_text("Use UP/DOWN arrows to select", -0.4, -0.6)

        glutSwapBuffers()

    def draw_text(self, text, x, y, color=(1, 1, 1)):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, 1, 0, 1)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glColor3f(*color)
        glRasterPos2f((x + 1)/2, (y + 1)/2)
        for char in text:
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    def reset(self):
        self.snake = Snake()
        self.foods = []
        self.score = 0
        self.game_over = False
        self.paused = False
        self.last_move_time = time.time()
        self.next_food_spawn = time.time() + random.uniform(1, 3)
        self.generate_obstacles()
        self.last_obstacle_move = time.time()

def init():
    glClearColor(0.05, 0.05, 0.08, 1.0)
    glEnable(GL_DEPTH_TEST)
    glViewport(0, 0, 1000, 750)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45, 1000.0/750.0, 0.1, 100)
    glMatrixMode(GL_MODELVIEW)
def display():
    game.draw()

def keyboard(key, x, y):
    global game
    key = key.decode('utf-8').lower()
    if game.selecting_difficulty:
        if key == '\r' or key == '\n':
            game.selecting_difficulty = False
            game.reset()
        return

    if key == 'r' and game.game_over:
        game.selecting_difficulty = True
        game.game_over = False
    elif key == 'p':
        game.paused = not game.paused
    elif key == 'v':
        game.camera_mode = (game.camera_mode + 1) % 4
        glutPostRedisplay()
    elif key == 'c':
        game.cheat_mode = not game.cheat_mode
        glutPostRedisplay()
    elif not game.game_over and not game.paused:
        if game.camera_mode in [0, 1]:  # First-person and third-person controls
            if key == 'a':  
                current_dir = game.snake.direction
                new_dir = (current_dir[2], 0, -current_dir[0])
                game.snake.change_direction(new_dir)
            elif key == 'd': 
                current_dir = game.snake.direction
                new_dir = (-current_dir[2], 0, current_dir[0])
                game.snake.change_direction(new_dir)
        else:  
             if key == 'w':
                 game.snake.change_direction((0, 0, -1))
             elif key == 's':
                 game.snake.change_direction((0, 0, 1))
             elif key == 'a':
                 game.snake.change_direction((-1, 0, 0))
             elif key == 'd':
                 game.snake.change_direction((1, 0, 0))

    glutPostRedisplay()

def special_keys(key, x, y):
    global game

    if game.selecting_difficulty:
        if key == GLUT_KEY_UP:
            game.difficulty = max(EASY, game.difficulty - 1)
        elif key == GLUT_KEY_DOWN:
            game.difficulty = min(HARD, game.difficulty + 1)
        glutPostRedisplay()
        return
    
    if game.camera_mode == 3:
        if key == GLUT_KEY_UP:
            game.camera_angle_x = min(game.camera_angle_x + 5, 90)
        elif key == GLUT_KEY_DOWN:
            game.camera_angle_x = max(game.camera_angle_x - 5, -90)
        elif key == GLUT_KEY_LEFT:
            game.camera_angle_y = (game.camera_angle_y - 5) % 360
        elif key == GLUT_KEY_RIGHT:
            game.camera_angle_y = (game.camera_angle_y + 5) % 360
    glutPostRedisplay()
def idle():
    if not game.selecting_difficulty:
        game.update()
    glutPostRedisplay()
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 750)
    glutCreateWindow(b"Ultimate Snake Survival 3D")
    init()
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    game = Game()
    main()