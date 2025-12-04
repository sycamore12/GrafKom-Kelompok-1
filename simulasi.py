import pygame
from pygame.locals import *
import math
from OpenGL.GL import *
from OpenGL.GLU import *

# --- Kelas Vec3 untuk operasi vektor ---
class Vec3:
    def __init__(self, x=0, y=0, z=0):
        self.x, self.y, self.z = x, y, z
    def __add__(self, other): return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)
    def __sub__(self, other): return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)
    def __mul__(self, scalar): return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)
    def magnitude(self): return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    def normalize(self):
        mag = self.magnitude()
        if mag == 0: return Vec3(0,0,0)
        return Vec3(self.x / mag, self.y / mag, self.z / mag)
    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z
    @staticmethod
    def cross(v1, v2):
        return Vec3(v1.y * v2.z - v1.z * v2.y, v1.z * v2.x - v1.x * v2.z, v1.x * v2.y - v1.y * v2.x)

# --- Kelas Kamera Interaktif ---
class Camera:
    def __init__(self, position=Vec3(0, 2, 15), yaw=-90.0, pitch=0.0):
        self.position = position
        self.yaw, self.pitch = yaw, pitch
        self.speed, self.sensitivity = 0.1, 0.1
        self.world_up = Vec3(0, 1, 0)
        self.update_vectors()

    def update_vectors(self):
        front_x = math.cos(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        front_y = math.sin(math.radians(self.pitch))
        front_z = math.sin(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        self.front = Vec3(front_x, front_y, front_z).normalize()
        self.right = Vec3.cross(self.front, self.world_up).normalize()
        self.up = Vec3.cross(self.right, self.front).normalize()

    def process_mouse_motion(self, dx, dy):
        self.yaw += dx * self.sensitivity
        self.pitch -= dy * self.sensitivity
        if self.pitch > 89.0: self.pitch = 89.0
        if self.pitch < -89.0: self.pitch = -89.0
        self.update_vectors()

    def process_keyboard(self, keys):
        move_front = Vec3(self.front.x, 0, self.front.z).normalize()
        move_vector = Vec3(0,0,0)
        if keys[K_w]: move_vector += move_front * self.speed
        if keys[K_s]: move_vector -= move_front * self.speed
        if keys[K_a]: move_vector -= self.right * self.speed
        if keys[K_d]: move_vector += self.right * self.speed
        return move_vector

    def apply_to_scene(self):
        look_at_point = self.position + self.front
        gluLookAt(self.position.x, self.position.y, self.position.z,
                  look_at_point.x, look_at_point.y, look_at_point.z,
                  self.up.x, self.up.y, self.up.z)

# --- Fungsi Menggambar ---
def draw_ground(size, color):
    glColor3fv(color)
    glBegin(GL_QUADS)
    glVertex3f(-size, -0.1, size); glVertex3f(size, -0.1, size)
    glVertex3f(size, -0.1, -size); glVertex3f(-size, -0.1, -size)
    glEnd()

def draw_boundary(size):
    glColor3f(1.0, 0.0, 0.0); glLineWidth(3)
    glBegin(GL_LINE_LOOP)
    glVertex3f(-size, 0, size); glVertex3f(size, 0, size)
    glVertex3f(size, 0, -size); glVertex3f(-size, 0, -size)
    glEnd()

def draw_sunflower(stage, sun_pos):
    glPushMatrix()
    if stage == 1:
        glTranslatef(0, 0, 0); glColor3f(0.36, 0.25, 0.20)
        quadric = gluNewQuadric(); glScalef(1.0, 0.5, 1.0); gluSphere(quadric, 0.2, 16, 16)
    if stage >= 2:
        glTranslatef(0, -0.1, 0)
        glPushMatrix()
        stem_scale = 0.1 if stage == 2 else (0.6 if stage == 3 else 1.0)
        glScalef(1.0, stem_scale, 1.0); glColor3f(0.0, 0.5, 0.0); glLineWidth(10)
        glBegin(GL_LINES); glVertex3f(0, 0, 0); glVertex3f(0, 1.5, 0); glEnd()
        glPopMatrix()
    if stage >= 3:
        glColor3f(0.13, 0.54, 0.13)
        leaf_scale = 0.5 if stage == 3 else 1.0
        glPushMatrix()
        glTranslatef(-0.2, 0.7, 0); glRotatef(45, 0, 0, 1)
        glScalef(leaf_scale, leaf_scale, leaf_scale); glScalef(0.7, 0.2, 0.1)
        quadric_leaf1 = gluNewQuadric(); gluSphere(quadric_leaf1, 1.0, 16, 16)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(0.2, 0.5, 0); glRotatef(-45, 0, 0, 1)
        glScalef(leaf_scale, leaf_scale, leaf_scale); glScalef(0.7, 0.2, 0.1)
        quadric_leaf2 = gluNewQuadric(); gluSphere(quadric_leaf2, 1.0, 16, 16)
        glPopMatrix()
    if stage == 4:
        flower_head_pos = Vec3(0, 1.7, 0)
        glTranslatef(flower_head_pos.x, flower_head_pos.y, flower_head_pos.z)
        
        v_initial = Vec3(0, 1, 0)
        v_target = (sun_pos - flower_head_pos).normalize()
        rotation_axis = Vec3.cross(v_initial, v_target)
        dot_product = v_initial.dot(v_target)
        dot_product = max(-1.0, min(1.0, dot_product))
        angle_rad = math.acos(dot_product)
        angle_deg = math.degrees(angle_rad)

        if rotation_axis.magnitude() > 0.001:
            glRotatef(angle_deg, rotation_axis.x, rotation_axis.y, rotation_axis.z)
        
        glColor3f(0.5, 0.35, 0.05)
        quadric_center = gluNewQuadric(); gluSphere(quadric_center, 0.5, 32, 32)
        glColor3f(1.0, 0.84, 0.0)
        for i in range(12):
            glPushMatrix()
            glRotatef(i * 30, 0, 1, 0)
            glTranslatef(0.7, 0, 0)
            quadric_petal = gluNewQuadric(); gluSphere(quadric_petal, 0.25, 16, 16)
            glPopMatrix()
    glPopMatrix()

def main():
    pygame.init()
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Final Project - Final Version")

    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    gluPerspective(45, (display[0] / display[1]), 0.1, 150.0)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()
    glEnable(GL_DEPTH_TEST)

    # Memundurkan kamera agar seluruh ground terlihat jelas
    camera = Camera(position=Vec3(0, 8, 35))

    sun_angle = 0.0 # Mulai dari 0 derajat (kanan)
    ground_size = 15.0
    growth_stage = 1
    mouse_look_active = False
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: growth_stage = 1 if growth_stage >= 4 else growth_stage + 1
                if event.button == 2: mouse_look_active = True; pygame.mouse.set_visible(False); pygame.event.set_grab(True)
            if event.type == pygame.MOUSEBUTTONUP and event.button == 2:
                mouse_look_active = False; pygame.mouse.set_visible(True); pygame.event.set_grab(False)
            if event.type == pygame.MOUSEMOTION and mouse_look_active:
                dx, dy = event.rel; camera.process_mouse_motion(dx, dy)
        
        keys = pygame.key.get_pressed()
        move_vector = camera.process_keyboard(keys)
        potential_pos = camera.position + move_vector
        if -ground_size < potential_pos.x < ground_size: camera.position.x = potential_pos.x
        if -ground_size < potential_pos.z < ground_size: camera.position.z = potential_pos.z

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        camera.apply_to_scene()
        
        # --- PERUBAHAN: Perhitungan Posisi Matahari di atas Ground ---
        angle_rad = math.radians(sun_angle)
        # Radius busur sedikit lebih besar dari ground agar tidak mepet
        arc_radius = ground_size + 2 
        
        # X bergerak dari +radius ke -radius (kanan ke kiri)
        sun_x = arc_radius * math.cos(angle_rad)
        # Y bergerak dari 0 ke +radius (atas) lalu kembali ke 0
        sun_y = arc_radius * math.sin(angle_rad)
        # Z tetap di tengah, sejajar dengan bunga
        sun_z = 0
        current_sun_pos = Vec3(sun_x, sun_y, sun_z)

        # Gambar matahari
        glPushMatrix()
        glTranslatef(current_sun_pos.x, current_sun_pos.y, current_sun_pos.z)
        glColor3f(1.0, 1.0, 0.0)
        quadric_sun = gluNewQuadric(); gluSphere(quadric_sun, 1.5, 32, 32)
        glPopMatrix()

        # Gambar objek lain
        draw_ground(ground_size, (0.2, 0.7, 0.15))
        draw_boundary(ground_size)
        draw_sunflower(growth_stage, current_sun_pos)
        
        # Update sudut dari 0 ke 180 derajat
        sun_angle += 0.2 # Kecepatan rotasi bisa disesuaikan di sini
        if sun_angle > 180.0:
            sun_angle = 0.0

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()