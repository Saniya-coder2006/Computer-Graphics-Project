"""
GNA University - 3D Student Life Simulation   (single-file edition)
Python + PyOpenGL + GLUT (freeglut)

Install:  pip install PyOpenGL PyOpenGL_accelerate
Run:      python campus_sim.py

Controls: W A S D move | Mouse look | Shift run | Space jump | E interact | Q stand up
          R read carried book | G put book back | I issued books | H help | ESC pause | F11 full screen

The program is organised as 11 sections (config, gfx, food, human, board, world, buildings,
systems, player, ui, game).  Each section is kept as its own module inside this one file; they are
loaded by the small import hook at the bottom, so you can read / edit each section separately.
"""
import importlib.abc
import importlib.util
import sys
import types

_SOURCES = {}

# ======================================================================
# SECTION: config
# ======================================================================
_SOURCES['config'] = r'''"""Configuration constants and content data (topics, books, menu, exam)."""

WIN_W, WIN_H = 1280, 720
FOV = 68.0
NEAR, FAR = 0.2, 520.0

EYE_HEIGHT = 1.65
SEATED_EYE = 1.20
PLAYER_RADIUS = 0.30
PLAYER_HEIGHT = 1.75
WALK_SPEED = 3.3
RUN_SPEED = 6.0
JUMP_SPEED = 4.3
GRAVITY = 12.5
STEP_HEIGHT = 0.6
MOUSE_SENS = 0.11

SUN_DIR = (0.45, 0.85, 0.30)
SHADOW_Y = 0.015

UNIVERSITY = "GNA UNIVERSITY"
STUDENT_NAME = "Saniya"
TEACHER_NAME = "Er. Neharika Sharma"
GROUP_FRIENDS = ["Samayra", "Varsha", "Saniya", "Rani"]   # sit at the last desk with the player
STUDENT_ID = "GNA-2026-CS-0147"
COURSE = "B.Tech Computer Science"
NAMES = ["Aarav", "Diya", "Rohan", "Meera", "Kabir", "Ananya", "Ishaan", "Sara", "Vihaan", "Kiara", "Arjun", "Naina",
         "Dev", "Riya", "Yash", "Tanvi", "Karan", "Pooja", "Aditya", "Simran"]
SPAWN = (0.0, 88.0, 0.0)            # x, z, yaw (facing north, -z)
BOUNDS = (-92.0, 92.0, -88.0, 93.0)  # xmin, xmax, zmin, zmax

# ---------------------------------------------------------------- lecture
TOPIC_PERIOD = 32.0
TOPICS = [
    dict(key="intro", title="Introduction to Computer Graphics",
         lines=["Graphics pipeline overview", "Modelling > Viewing > Projection",
                "Clipping > Rasterization", "Uses: games, CAD, VR, films"]),
    dict(key="dda", title="DDA Line Drawing Algorithm",
         lines=["dx = x2 - x1 ,  dy = y2 - y1", "steps = max(|dx|, |dy|)",
                "xinc = dx/steps , yinc = dy/steps", "plot(round(x), round(y))"]),
    dict(key="bres", title="Bresenham Line Drawing",
         lines=["Integer-only arithmetic", "d = 2*dy - dx",
                "d < 0 : x++ , d += 2*dy", "d >= 0 : x++, y++ , d += 2*(dy-dx)"]),
    dict(key="circle", title="Midpoint Circle Algorithm",
         lines=["Start (0, r) , p = 1 - r", "p < 0 : p += 2x + 3",
                "else y-- , p += 2(x-y) + 5", "Plot 8 symmetric points"]),
    dict(key="t2d", title="2D Transformations",
         lines=["Translation: x' = x + tx", "Rotation: x' = x cos t - y sin t",
                "Scaling: x' = x * sx", "3x3 homogeneous matrices"]),
    dict(key="t3d", title="3D Transformations",
         lines=["4x4 homogeneous matrices", "Translate / Scale / Rotate",
                "Concatenate: M = T * R * S", "Perspective projection"]),
    dict(key="clip", title="Cohen-Sutherland Line Clipping",
         lines=["4-bit region code: TBRL", "Both codes 0000 : accept",
                "code1 AND code2 != 0 : reject", "Else clip at window edge"]),
    dict(key="fill", title="Polygon Filling Algorithms",
         lines=["Scan-line fill", "Edge intersections per scanline",
                "Fill between pairs of x", "Flood fill / Boundary fill"]),
]

# ------------------------------------------------------------------ books
BOOKS = [
    dict(id="CS-101", title="Computer Graphics", author="D. Hearn, M. P. Baker",
         lines=["COMPUTER", "GRAPHICS"], color=(0.15, 0.35, 0.75),
         excerpt=["Chapter 3: Output Primitives", "A line is drawn by choosing pixels",
                  "closest to the ideal path. DDA uses", "floating point increments while",
                  "Bresenham uses integers only."]),
    dict(id="CS-102", title="Python Programming", author="John Zelle",
         lines=["PYTHON", "PROGRAMMING"], color=(0.85, 0.65, 0.10),
         excerpt=["Chapter 2: Writing Programs", "Python programs are made of",
                  "statements executed in order.", "Functions let you reuse code and",
                  "keep programs organised."]),
    dict(id="CS-103", title="Data Structures and Algorithms", author="A. Aho, J. Hopcroft, J. Ullman",
         lines=["DATA STRUCT", "& ALGORITHMS"], color=(0.55, 0.20, 0.55),
         excerpt=["Chapter 5: Trees", "A binary search tree keeps keys", "ordered so lookup takes O(log n)",
                  "on average. Balanced trees keep", "that guarantee."]),
    dict(id="CS-104", title="Software Engineering", author="Ian Sommerville",
         lines=["SOFTWARE", "ENGINEERING"], color=(0.15, 0.55, 0.40),
         excerpt=["Chapter 2: Process Models", "The waterfall model is plan-driven.",
                  "Agile methods deliver working", "software in short increments with",
                  "constant customer feedback."]),
    dict(id="CS-105", title="Operating Systems", author="Silberschatz, Galvin, Gagne",
         lines=["OPERATING", "SYSTEMS"], color=(0.75, 0.20, 0.20),
         excerpt=["Chapter 5: CPU Scheduling", "Round robin gives each process",
                  "a small time quantum. Shorter", "quanta improve response time but",
                  "increase context switching."]),
    dict(id="CS-106", title="Database Management Systems", author="Korth, Silberschatz, Sudarshan",
         lines=["DATABASE", "MGMT SYSTEMS"], color=(0.10, 0.45, 0.60),
         excerpt=["Chapter 7: Normalisation", "Normal forms remove redundancy",
                  "and update anomalies. BCNF is", "stricter than 3NF and is based",
                  "on functional dependencies."]),
    dict(id="CS-107", title="Artificial Intelligence", author="Stuart Russell, Peter Norvig",
         lines=["ARTIFICIAL", "INTELLIGENCE"], color=(0.30, 0.25, 0.65),
         excerpt=["Chapter 3: Search", "A* search expands nodes with the", "lowest f(n) = g(n) + h(n). It is",
                  "optimal when h never overestimates", "the true cost."]),
    dict(id="CS-108", title="Computer Networks", author="Andrew S. Tanenbaum",
         lines=["COMPUTER", "NETWORKS"], color=(0.80, 0.45, 0.10),
         excerpt=["Chapter 1: Introduction", "Networks are organised as layers.",
                  "Each layer offers services to the", "one above and hides the details",
                  "of how they are implemented."]),
]

# ------------------------------------------------------------------- menu
MENU = [
    ("Veg Sandwich", 50), ("Masala Dosa", 70), ("Veg Thali", 100), ("Samosa", 20),
    ("Cold Coffee", 40), ("Burger", 80), ("Noodles", 60), ("Tea", 15),
    ("Pizza", 120), ("French Fries", 60),
]
GST = 0.05
PREP_TIME = 24.0   # seconds (simulated)

# ------------------------------------------------------------------- exam
EXAM_MINUTES = 20
EXAM_QUESTIONS = [
    dict(q="In the DDA line algorithm, the number of steps is chosen as:",
         opts=["max(|dx|, |dy|)", "min(|dx|, |dy|)", "dx + dy", "always 100"], ans=0, marks=5),
    dict(q="Bresenham's line algorithm mainly avoids:",
         opts=["Integer addition", "Floating point arithmetic and rounding", "Loops", "Decision variables"],
         ans=1, marks=5),
    dict(q="The midpoint circle algorithm uses symmetry to plot how many points per step?",
         opts=["2", "4", "8", "16"], ans=2, marks=5),
    dict(q="Which 2D transformation needs homogeneous coordinates to be a matrix product?",
         opts=["Rotation", "Scaling", "Translation", "Reflection"], ans=2, marks=5),
    dict(q="How many bits does a Cohen-Sutherland region code have?",
         opts=["2", "4", "6", "8"], ans=1, marks=5),
    dict(q="Name one polygon filling algorithm (type your answer):", opts=[], ans="text", marks=5),
]
FILL_WORDS = ("scan", "flood", "boundary", "seed", "edge")

# -------------------------------------------------------------- tuck shop
SHOP_TABS = ["Snacks", "Stationery", "Printing"]
SHOP_PREP = 6.0
# name, price, tab, icon, step (printing is sold in packs of 5 pages)
SHOP_ITEMS = [
    ("Potato Chips", 20, 0, "chips", 1), ("Masala Chips", 20, 0, "chips2", 1), ("Cheese Puffs", 25, 0, "chips3", 1),
    ("Cream Biscuits", 10, 0, "biscuit", 1), ("Digestive Biscuits", 30, 0, "biscuit2", 1),
    ("Chocolate Bar", 40, 0, "choc", 1), ("Dark Chocolate", 60, 0, "choc2", 1), ("Candy Pack", 5, 0, "candy", 1),
    ("Choco Cookies", 25, 0, "cookie", 1), ("Wafers", 15, 0, "wafer", 1),
    ("Notebook", 50, 1, "notebook", 1), ("Blue Pen", 10, 1, "pen", 1), ("Pencil", 5, 1, "pencil", 1),
    ("Eraser", 5, 1, "eraser", 1), ("Sharpener", 10, 1, "sharp", 1), ("Scale 30 cm", 15, 1, "ruler", 1),
    ("Geometry Box", 90, 1, "geom", 1), ("Highlighter", 30, 1, "hl", 1), ("Glue Stick", 25, 1, "glue", 1),
    ("Calculator", 350, 1, "calc", 1),
    ("B/W Print (page)", 2, 2, "print", 5), ("Colour Print (page)", 10, 2, "printc", 5),
    ("Photocopy (page)", 1, 2, "copy", 5), ("Spiral Binding", 40, 2, "bind", 1), ("Lamination", 25, 2, "lam", 1),
]
# favourite picks of the friends (used for the "what shall we take?" discussion)
CANTEEN_PICKS = {"Samayra": 1, "Varsha": 4, "Saniya": 0, "Rani": 8}                     # menu index
SHOP_PICKS = {"Samayra": "Chocolate Bar", "Varsha": "Notebook", "Saniya": "Potato Chips", "Rani": "Cream Biscuits"}
'''

# ======================================================================
# SECTION: gfx
# ======================================================================
_SOURCES['gfx'] = r'''"""Low level OpenGL helpers: primitives, procedural textures, text, 2D overlay, sky, shadows."""
import math
import random

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

from . import config as C

TEX = {}
BOX_C = BOX_T = BOX_B = 0
SKY_LIST = 0
_quad = None
_clouds = []
RUPEE = "\u20b9"
# rupee glyph polylines on a 100 unit cap-height grid
_RUPEE_LINES = [
    [(8, 100), (32, 100), (46, 92), (50, 80), (46, 68), (32, 60), (8, 60)],
    [(8, 60), (50, 0)],
    [(0, 100), (58, 100)],
    [(0, 80), (58, 80)],
]


# ----------------------------------------------------------------- setup
def init_gl():
    global _quad, BOX_C, BOX_T, BOX_B
    glClearColor(0.62, 0.80, 0.97, 1.0)
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LEQUAL)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_LINE_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    # bright daytime: strong ambient + warm sun (no night cycle anywhere in the program)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.48, 0.48, 0.52, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.20, 0.20, 0.20, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.95, 0.92, 0.85, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (0.30, 0.30, 0.26, 1.0))
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.06, 0.06, 0.06, 1.0))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 18.0)
    glEnable(GL_FOG)
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glFogf(GL_FOG_START, 150.0)
    glFogf(GL_FOG_END, 380.0)
    glFogfv(GL_FOG_COLOR, (0.74, 0.86, 0.97, 1.0))
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
    _quad = gluNewQuadric()
    gluQuadricNormals(_quad, GLU_SMOOTH)
    BOX_C = _list_box(-0.5, -0.5, -0.5, 0.5, 0.5, 0.5)
    BOX_T = _list_box(-0.5, -1.0, -0.5, 0.5, 0.0, 0.5)   # top pivot (limbs)
    BOX_B = _list_box(-0.5, 0.0, -0.5, 0.5, 1.0, 0.5)    # bottom pivot (torso)


def set_sun():
    s = math.sqrt(sum(c * c for c in C.SUN_DIR))
    glLightfv(GL_LIGHT0, GL_POSITION, (C.SUN_DIR[0] / s, C.SUN_DIR[1] / s, C.SUN_DIR[2] / s, 0.0))


def _list_box(x0, y0, z0, x1, y1, z1):
    lid = glGenLists(1)
    glNewList(lid, GL_COMPILE)
    _raw_box(x0, y0, z0, x1, y1, z1, 1.0)
    glEndList()
    return lid


# -------------------------------------------------------------- textures
def _mk_tex(name, size, fn):
    data = bytearray()
    for y in range(size):
        for x in range(size):
            r, g, b = fn(x, y)
            data.append(max(0, min(255, int(r))))
            data.append(max(0, min(255, int(g))))
            data.append(max(0, min(255, int(b))))
    tid = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tid)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGB, size, size, GL_RGB, GL_UNSIGNED_BYTE, bytes(data))
    TEX[name] = tid


def load_textures():
    r = random.Random(11)

    def n(a):
        return r.uniform(-a, a)

    def grass(x, y):
        v = n(14) + 6 * math.sin(x * 0.4) * math.sin(y * 0.3)
        return 74 + v, 128 + v * 1.3, 50 + v * 0.5

    def asphalt(x, y):
        v = n(8)
        return 66 + v, 66 + v, 70 + v

    def brick(x, y):
        row = y // 8
        off = (x + (row % 2) * 8) % 16
        if y % 8 == 0 or off == 0:
            return 205, 198, 188
        v = n(10)
        return 168 + v, 82 + v * 0.5, 60 + v * 0.4

    def paving(x, y):
        if x % 16 == 0 or y % 16 == 0:
            return 150, 148, 140
        v = n(5)
        return 196 + v, 190 + v, 178 + v

    def tile(x, y):
        if x % 32 == 0 or y % 32 == 0:
            return 170, 168, 160
        v = n(3)
        return 224 + v, 220 + v, 210 + v

    def wood(x, y):
        s = math.sin(y * 0.55 + (x // 16) * 2.3) * 9
        v = n(4)
        return 150 + s + v, 104 + s * 0.8 + v, 62 + s * 0.5 + v

    def carpet(x, y):
        v = n(6)
        return 92 + v, 104 + v, 150 + v

    def plaster(x, y):
        v = n(3)
        return 238 + v, 233 + v, 220 + v

    def concrete(x, y):
        v = n(8)
        return 176 + v, 173 + v, 166 + v

    def track(x, y):
        v = n(8)
        return 178 + v, 86 + v * 0.6, 66 + v * 0.5

    for name, fn in (("grass", grass), ("asphalt", asphalt), ("brick", brick), ("paving", paving),
                     ("tile", tile), ("wood", wood), ("carpet", carpet), ("plaster", plaster),
                     ("concrete", concrete), ("track", track)):
        _mk_tex(name, 64, fn)


# ------------------------------------------------------------ primitives
def _raw_box(x0, y0, z0, x1, y1, z1, tile):
    dx, dy, dz = (x1 - x0) / tile, (y1 - y0) / tile, (z1 - z0) / tile
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(x0, y0, z1)
    glTexCoord2f(dx, 0); glVertex3f(x1, y0, z1)
    glTexCoord2f(dx, dy); glVertex3f(x1, y1, z1)
    glTexCoord2f(0, dy); glVertex3f(x0, y1, z1)
    glNormal3f(0, 0, -1)
    glTexCoord2f(0, 0); glVertex3f(x1, y0, z0)
    glTexCoord2f(dx, 0); glVertex3f(x0, y0, z0)
    glTexCoord2f(dx, dy); glVertex3f(x0, y1, z0)
    glTexCoord2f(0, dy); glVertex3f(x1, y1, z0)
    glNormal3f(1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(x1, y0, z1)
    glTexCoord2f(dz, 0); glVertex3f(x1, y0, z0)
    glTexCoord2f(dz, dy); glVertex3f(x1, y1, z0)
    glTexCoord2f(0, dy); glVertex3f(x1, y1, z1)
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(x0, y0, z0)
    glTexCoord2f(dz, 0); glVertex3f(x0, y0, z1)
    glTexCoord2f(dz, dy); glVertex3f(x0, y1, z1)
    glTexCoord2f(0, dy); glVertex3f(x0, y1, z0)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(x0, y1, z1)
    glTexCoord2f(dx, 0); glVertex3f(x1, y1, z1)
    glTexCoord2f(dx, dz); glVertex3f(x1, y1, z0)
    glTexCoord2f(0, dz); glVertex3f(x0, y1, z0)
    glNormal3f(0, -1, 0)
    glTexCoord2f(0, 0); glVertex3f(x0, y0, z0)
    glTexCoord2f(dx, 0); glVertex3f(x1, y0, z0)
    glTexCoord2f(dx, dz); glVertex3f(x1, y0, z1)
    glTexCoord2f(0, dz); glVertex3f(x0, y0, z1)
    glEnd()


def box(x0, y0, z0, x1, y1, z1, color=(0.8, 0.8, 0.8), tex=None, tile=2.0, alpha=1.0):
    glColor4f(color[0], color[1], color[2], alpha)
    if tex:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, TEX[tex])
        _raw_box(x0, y0, z0, x1, y1, z1, tile)
        glDisable(GL_TEXTURE_2D)
    else:
        _raw_box(x0, y0, z0, x1, y1, z1, 1.0)


def cube(x, y, z, sx, sy, sz, color):
    """Cheap scaled unit cube (display list) for many small dynamic parts."""
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    glCallList(BOX_C)
    glPopMatrix()


def shadow_box(x0, y0, z0, x1, y1, z1):
    _raw_box(x0, y0, z0, x1, y1, z1, 1.0)


def shadow_sph(x, y, z, r):
    glPushMatrix()
    glTranslatef(x, y, z)
    gluSphere(_quad, r, 8, 6)
    glPopMatrix()


def cyl(x, y, z, r, h, color, slices=14, cap=True):
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(_quad, r, r, h, slices, 1)
    if cap:
        glTranslatef(0, 0, h)
        gluDisk(_quad, 0, r, slices, 1)
    glPopMatrix()


def cone(x, y, z, r, h, color, slices=14):
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(_quad, r, 0.01, h, slices, 1)
    gluDisk(_quad, 0, r, slices, 1)
    glPopMatrix()


def sph(x, y, z, r, color, seg=12):
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    gluSphere(_quad, r, seg, max(6, seg // 2))
    glPopMatrix()


def wheel(x, y, z, r, w):
    """Cylinder whose axis lies along the local x axis (vehicle wheel)."""
    glColor3f(0.08, 0.08, 0.09)
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(90, 0, 1, 0)
    glTranslatef(0, 0, -w / 2)
    gluCylinder(_quad, r, r, w, 12, 1)
    gluDisk(_quad, 0, r, 12, 1)
    glTranslatef(0, 0, w)
    gluDisk(_quad, 0, r, 12, 1)
    glPopMatrix()


def quad_xz(x0, z0, x1, z1, y, color, tex=None, tile=4.0):
    glColor3f(color[0], color[1], color[2])
    if tex:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, TEX[tex])
    u, v = (x1 - x0) / tile, (z1 - z0) / tile
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(x0, y, z0)
    glTexCoord2f(u, 0); glVertex3f(x1, y, z0)
    glTexCoord2f(u, v); glVertex3f(x1, y, z1)
    glTexCoord2f(0, v); glVertex3f(x0, y, z1)
    glEnd()
    if tex:
        glDisable(GL_TEXTURE_2D)


def disc_xz(x, y, z, r, color, seg=24):
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    gluDisk(_quad, 0, r, seg, 1)
    glPopMatrix()


def blob(x, z, r, y=0.045):
    """Soft blob shadow under characters / moving objects."""
    glDisable(GL_LIGHTING)
    glColor4f(0, 0, 0, 0.28)
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    gluDisk(_quad, 0, r, 12, 1)
    glPopMatrix()
    glEnable(GL_LIGHTING)


def shadow_matrix(light, h):
    """Planar projection matrix onto y = h for a directional light."""
    lx, ly, lz = light
    L = (lx, ly, lz, 0.0)
    P = (0.0, 1.0, 0.0, -h)
    dot = ly
    m = [0.0] * 16
    for i in range(4):
        for j in range(4):
            m[j * 4 + i] = (dot if i == j else 0.0) - L[i] * P[j]
    return m


# ------------------------------------------------------------- 3D text
def _rupee_stroke():
    glLineWidth(2.0)
    for poly in _RUPEE_LINES:
        glBegin(GL_LINE_STRIP)
        for px, py in poly:
            glVertex2f(px, py)
        glEnd()
    glTranslatef(72, 0, 0)


def text_w3d(s, h):
    return 0.72 * h * len(s)


def stroke(s, x, y, z, h, color=(1, 1, 1), lw=2.0):
    """Stroke text in the local XY plane, readable from +z. h = capital height."""
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glColor3f(color[0], color[1], color[2])
    glLineWidth(lw)
    glPushMatrix()
    glTranslatef(x, y, z)
    sc = h / 100.0
    glScalef(sc, sc, sc)
    for ch in s:
        if ch == RUPEE:
            _rupee_stroke()
        else:
            o = ord(ch)
            glutStrokeCharacter(GLUT_STROKE_ROMAN, o if 32 <= o < 127 else 63)
    glPopMatrix()
    glEnable(GL_LIGHTING)


# ----------------------------------------------------------- 2D overlay
_FONTS = None


def _font(sz):
    global _FONTS
    if _FONTS is None:
        _FONTS = {10: (GLUT_BITMAP_HELVETICA_10, 6.0), 12: (GLUT_BITMAP_HELVETICA_12, 7.0),
                  18: (GLUT_BITMAP_HELVETICA_18, 9.6), 24: (GLUT_BITMAP_TIMES_ROMAN_24, 12.0)}
    return _FONTS[sz]


def begin2d(w, h):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, w, h, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_FOG)
    glDisable(GL_TEXTURE_2D)


def end2d():
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_FOG)
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()


def rect2d(x, y, w, h, color, alpha=1.0):
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def _rr_points(x, y, w, h, r):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(5):
            a = math.radians(a0 + i * 22.5)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rrect2d(x, y, w, h, color, alpha=1.0, r=8):
    r = min(r, w / 2, h / 2)
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_POLYGON)
    for px, py in _rr_points(x, y, w, h, r):
        glVertex2f(px, py)
    glEnd()


def rroutline2d(x, y, w, h, color, alpha=1.0, r=8, lw=2.0):
    r = min(r, w / 2, h / 2)
    glLineWidth(lw)
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_LINE_LOOP)
    for px, py in _rr_points(x, y, w, h, r):
        glVertex2f(px, py)
    glEnd()


def line2d(x0, y0, x1, y1, color, alpha=1.0, lw=2.0):
    glLineWidth(lw)
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_LINES)
    glVertex2f(x0, y0)
    glVertex2f(x1, y1)
    glEnd()


def ellipse2d(cx, cy, rx, ry, color, alpha=1.0, seg=22):
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        glVertex2f(cx + rx * math.cos(a), cy + ry * math.sin(a))
    glEnd()


def tri2d(p0, p1, p2, color, alpha=1.0):
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_TRIANGLES)
    glVertex2f(*p0)
    glVertex2f(*p1)
    glVertex2f(*p2)
    glEnd()


def _run_w(font, adv, run):
    try:
        w = glutBitmapLength(font, run.encode("latin-1", "replace"))
        if isinstance(w, (int, float)) and w > 0:
            return w
    except Exception:
        pass
    return len(run) * adv


def _split_runs(s):
    runs, cur = [], ""
    for ch in s:
        if ch == RUPEE:
            if cur:
                runs.append(cur)
                cur = ""
            runs.append(RUPEE)
        else:
            cur += ch
    if cur:
        runs.append(cur)
    return runs


def text_width(s, sz=18):
    font, adv = _font(sz)
    total = 0.0
    for run in _split_runs(s):
        total += (adv + 2) if run == RUPEE else _run_w(font, adv, run)
    return total


def text2d(x, y, s, sz=18, color=(1, 1, 1), alpha=1.0, center=False, right=False):
    """Bitmap text with baseline at y. Supports the rupee sign through a drawn glyph."""
    font, adv = _font(sz)
    if center:
        x -= text_width(s, sz) / 2
    elif right:
        x -= text_width(s, sz)
    glColor4f(color[0], color[1], color[2], alpha)
    cx = x
    for run in _split_runs(s):
        if run == RUPEE:
            cap = sz * 0.72
            glLineWidth(1.6 if sz < 20 else 2.2)
            for poly in _RUPEE_LINES:
                glBegin(GL_LINE_STRIP)
                for px, py in poly:
                    glVertex2f(cx + px * cap / 100.0 + 1, y - py * cap / 100.0)
                glEnd()
            cx += adv + 2
        else:
            glRasterPos2f(cx, y)
            for ch in run:
                o = ord(ch)
                glutBitmapCharacter(font, o if o < 256 else 63)
            cx += _run_w(font, adv, run)


def stroke2d(s, x, y, h, color=(1, 1, 1), alpha=1.0, lw=2.5, center=False):
    """Large heading text drawn with the stroke font in the 2D overlay (y is baseline)."""
    w = 0.72 * h * len(s)
    if center:
        x -= w / 2
    glLineWidth(lw)
    glColor4f(color[0], color[1], color[2], alpha)
    glPushMatrix()
    glTranslatef(x, y, 0)
    sc = h / 100.0
    glScalef(sc, -sc, 1)
    for ch in s:
        o = ord(ch)
        glutStrokeCharacter(GLUT_STROKE_ROMAN, o if 32 <= o < 127 else 63)
    glPopMatrix()


# ------------------------------------------------------------------- sky
def build_sky():
    global SKY_LIST, _clouds
    SKY_LIST = glGenLists(1)
    glNewList(SKY_LIST, GL_COMPILE)
    R = 400.0
    els = [-12, 0, 5, 12, 24, 40, 60, 90]

    def col(e):
        t = max(0.0, min(1.0, e / 90.0)) ** 0.6
        return (0.78 + (0.22 - 0.78) * t, 0.89 + (0.50 - 0.89) * t, 0.98 + (0.88 - 0.98) * t)

    for i in range(len(els) - 1):
        glBegin(GL_QUAD_STRIP)
        for j in range(25):
            az = math.radians(j * 15)
            for e in (els[i], els[i + 1]):
                glColor3f(*col(e))
                er = math.radians(e)
                glVertex3f(R * math.cos(er) * math.sin(az), R * math.sin(er), R * math.cos(er) * math.cos(az))
        glEnd()
    glEndList()
    r = random.Random(3)
    _clouds = [(r.uniform(0, 360), r.uniform(80, 150), r.uniform(240, 330), r.uniform(18, 40)) for _ in range(16)]


def draw_sky(cam, t):
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_FOG)
    glDisable(GL_TEXTURE_2D)
    glPushMatrix()
    glTranslatef(cam[0], cam[1], cam[2])
    glCallList(SKY_LIST)
    s = math.sqrt(sum(c * c for c in C.SUN_DIR))
    sx, sy, sz = (c / s * 370.0 for c in C.SUN_DIR)
    glColor4f(1.0, 0.95, 0.7, 0.18)
    glPushMatrix(); glTranslatef(sx, sy, sz); gluSphere(_quad, 34, 12, 8); glPopMatrix()
    glColor4f(1.0, 0.97, 0.80, 0.35)
    glPushMatrix(); glTranslatef(sx, sy, sz); gluSphere(_quad, 22, 12, 8); glPopMatrix()
    glColor3f(1.0, 0.99, 0.92)
    glPushMatrix(); glTranslatef(sx, sy, sz); gluSphere(_quad, 14, 12, 8); glPopMatrix()
    glRotatef(t * 0.5, 0, 1, 0)
    for az, h, d, size in _clouds:
        a = math.radians(az)
        glPushMatrix()
        glTranslatef(d * math.sin(a), h, d * math.cos(a))
        glScalef(1.0, 0.28, 0.62)
        for ox, oy, oz, k in ((0, 0, 0, 1.0), (size * 0.7, 0, 0, 0.75), (-size * 0.7, 0, 0, 0.7), (size * 0.2, size * 0.25, 0, 0.7)):
            glColor4f(1, 1, 1, 0.92)
            glPushMatrix()
            glTranslatef(ox, oy, oz)
            gluSphere(_quad, size * k, 10, 6)
            glPopMatrix()
        glPopMatrix()
    glPopMatrix()
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_FOG)
'''

# ======================================================================
# SECTION: food
# ======================================================================
_SOURCES['food'] = r'''"""Data driven food models. The same part lists are drawn in 3D (counter display, trays)
and as 2D side-view icons for the ordering application."""
from OpenGL.GL import *

from . import gfx

BREAD = (0.90, 0.74, 0.45)
GREEN = (0.25, 0.62, 0.22)
RED = (0.80, 0.18, 0.12)
WHITE = (0.96, 0.96, 0.94)
YEL = (0.95, 0.80, 0.25)
BROWN = (0.45, 0.26, 0.12)
GOLD = (0.88, 0.62, 0.22)
TAN = (0.82, 0.62, 0.38)
CREAM = (0.92, 0.84, 0.72)
CHEESE = (0.98, 0.80, 0.20)
STEEL = (0.72, 0.74, 0.78)
COFFEE = (0.60, 0.42, 0.28)
PEPP = (0.70, 0.12, 0.10)

# ('cyl', x, y, r, h, color) | ('box', x, y, w, h, color) | ('sph', x, y, r, color) | ('cone', x, y, r, h, color)
PARTS = [
    # 0 Veg Sandwich
    [("cyl", 0, 0, 1.1, 0.07, WHITE), ("box", 0, 0.07, 1.5, 0.22, BREAD), ("box", 0, 0.29, 1.4, 0.08, GREEN),
     ("box", 0, 0.37, 1.4, 0.10, RED), ("box", 0, 0.47, 1.4, 0.08, CHEESE), ("box", 0, 0.55, 1.5, 0.22, BREAD)],
    # 1 Masala Dosa
    [("cyl", 0, 0, 1.25, 0.07, WHITE), ("box", 0, 0.07, 2.0, 0.10, GOLD), ("sph", 0, 0.17, 0.32, YEL),
     ("cyl", 0.95, 0.07, 0.22, 0.22, WHITE), ("cyl", 0.95, 0.27, 0.17, 0.03, GREEN)],
    # 2 Veg Thali
    [("cyl", 0, 0, 1.35, 0.06, STEEL), ("cyl", -0.7, 0.06, 0.30, 0.24, STEEL), ("cyl", -0.7, 0.30, 0.25, 0.02, YEL),
     ("cyl", 0.0, 0.06, 0.30, 0.24, STEEL), ("cyl", 0.0, 0.30, 0.25, 0.02, RED),
     ("cyl", 0.7, 0.06, 0.30, 0.24, STEEL), ("cyl", 0.7, 0.30, 0.25, 0.02, GREEN), ("sph", 0.0, 0.06, 0.30, WHITE)],
    # 3 Samosa
    [("cyl", 0, 0, 1.3, 0.06, WHITE), ("cone", -0.45, 0.06, 0.6, 0.9, GOLD), ("cone", 0.45, 0.06, 0.6, 0.9, GOLD)],
    # 4 Cold Coffee
    [("cyl", 0, 0, 0.55, 1.1, COFFEE), ("cyl", 0, 1.1, 0.55, 0.14, CREAM), ("cyl", 0.18, 0.7, 0.05, 0.9, RED)],
    # 5 Burger
    [("cyl", 0, 0, 1.2, 0.07, WHITE), ("cyl", 0, 0.07, 0.85, 0.25, BREAD), ("cyl", 0, 0.32, 0.90, 0.12, BROWN),
     ("cyl", 0, 0.44, 0.92, 0.04, CHEESE), ("cyl", 0, 0.48, 0.90, 0.06, GREEN), ("cyl", 0, 0.54, 0.85, 0.30, BREAD)],
    # 6 Noodles
    [("cyl", 0, 0, 0.90, 0.50, WHITE), ("cyl", 0, 0.50, 0.80, 0.12, YEL), ("sph", -0.2, 0.50, 0.28, YEL),
     ("sph", 0.25, 0.52, 0.25, YEL), ("sph", 0.0, 0.66, 0.10, RED)],
    # 7 Tea
    [("cyl", 0, 0, 0.95, 0.05, WHITE), ("cyl", 0, 0.05, 0.45, 0.55, WHITE), ("cyl", 0, 0.55, 0.40, 0.06, BROWN),
     ("box", 0.62, 0.22, 0.16, 0.28, WHITE)],
    # 8 Pizza
    [("cyl", 0, 0, 1.4, 0.10, TAN), ("cyl", 0, 0.10, 1.25, 0.03, RED), ("cyl", 0, 0.13, 1.15, 0.03, CHEESE),
     ("cyl", -0.4, 0.16, 0.18, 0.03, PEPP), ("cyl", 0.35, 0.16, 0.18, 0.03, PEPP), ("cyl", 0.0, 0.16, 0.18, 0.03, PEPP),
     ("cyl", 0.1, 0.16, 0.12, 0.03, GREEN)],
    # 9 French Fries
    [("box", 0, 0, 1.0, 0.8, RED), ("box", -0.3, 0.8, 0.14, 0.55, YEL), ("box", -0.1, 0.8, 0.14, 0.75, YEL),
     ("box", 0.1, 0.8, 0.14, 0.62, YEL), ("box", 0.3, 0.8, 0.14, 0.70, YEL), ("box", 0.0, 0.8, 0.14, 0.92, YEL)],
]


def draw_food_3d(idx, k=0.2):
    """Draw food model idx at the origin; plate radius ~ k."""
    for p in PARTS[idx]:
        kind = p[0]
        if kind == "cyl":
            _, x, y, r, h, c = p
            gfx.cyl(x * k, y * k, 0, r * k, h * k, c, 16)
        elif kind == "box":
            _, x, y, w, h, c = p
            d = min(w, 1.0) * 0.8
            gfx.box((x - w / 2) * k, y * k, -d / 2 * k, (x + w / 2) * k, (y + h) * k, d / 2 * k, c)
        elif kind == "sph":
            _, x, y, r, c = p
            gfx.sph(x * k, (y + r) * k, 0, r * k, c, 10)
        elif kind == "cone":
            _, x, y, r, h, c = p
            gfx.cone(x * k, y * k, 0, r * k, h * k, c, 12)


def _light(c, a=0.14):
    return (min(1.0, c[0] + a), min(1.0, c[1] + a), min(1.0, c[2] + a))


def draw_icon(idx, cx, cy, size):
    """2D icon (three-quarter view) for the ordering UI. (cx, cy) = bottom centre, size = pixel width."""
    s = size / 2.6
    for p in PARTS[idx]:
        kind = p[0]
        if kind == "cyl":
            _, x, y, r, h, c = p
            px, py = cx + x * s, cy - y * s
            gfx.rect2d(px - r * s, py - h * s, 2 * r * s, h * s, c)
            gfx.ellipse2d(px, py, r * s, r * s * 0.32, c)
            gfx.ellipse2d(px, py - h * s, r * s, r * s * 0.32, _light(c))
        elif kind == "box":
            _, x, y, w, h, c = p
            px, py = cx + x * s, cy - y * s
            gfx.rect2d(px - w * s / 2, py - h * s, w * s, h * s, c)
            gfx.rect2d(px - w * s / 2, py - h * s, w * s, max(2.0, h * s * 0.18), _light(c))
        elif kind == "sph":
            _, x, y, r, c = p
            gfx.ellipse2d(cx + x * s, cy - (y + r) * s, r * s, r * s, c)
            gfx.ellipse2d(cx + x * s - r * s * 0.25, cy - (y + r) * s - r * s * 0.3, r * s * 0.35, r * s * 0.3, _light(c, 0.2))
        elif kind == "cone":
            _, x, y, r, h, c = p
            px, py = cx + x * s, cy - y * s
            gfx.tri2d((px - r * s, py), (px + r * s, py), (px, py - h * s), c)
            gfx.tri2d((px, py), (px + r * s, py), (px, py - h * s), _light(c, -0.12))
'''

# ======================================================================
# SECTION: human
# ======================================================================
_SOURCES['human'] = r'''"""Hierarchical human model + activity state machine (sit, stand, walk, teach, write, read, eat ...)."""
import math
import random

from OpenGL.GL import *

from . import gfx

SKINS = [(0.95, 0.76, 0.62), (0.80, 0.60, 0.44), (0.62, 0.43, 0.30), (0.47, 0.31, 0.22)]
HAIRS = [(0.08, 0.06, 0.05), (0.25, 0.16, 0.08), (0.12, 0.09, 0.07), (0.55, 0.52, 0.50)]
SHIRTS = [(0.85, 0.25, 0.25), (0.20, 0.45, 0.80), (0.95, 0.75, 0.20), (0.25, 0.65, 0.40), (0.60, 0.35, 0.70),
          (0.95, 0.55, 0.20), (0.90, 0.90, 0.92), (0.15, 0.55, 0.60), (0.80, 0.40, 0.55)]
PANTS = [(0.15, 0.17, 0.30), (0.22, 0.22, 0.24), (0.35, 0.28, 0.20), (0.12, 0.25, 0.40), (0.28, 0.30, 0.34)]
SHOE = (0.10, 0.10, 0.11)
SEATED_STATES = ("sit", "look", "write", "read", "eat", "raise")
PELVIS_Y = 0.96


def angle_diff(a, b):
    return (b - a + 180.0) % 360.0 - 180.0


class Human:
    def __init__(self, x, z, yaw=0.0, role="student", seed=None, zone="outside"):
        r = random.Random(seed if seed is not None else random.random())
        self.x, self.y, self.z, self.yaw = x, 0.0, z, yaw
        self.role, self.zone = role, zone
        self.name = ""
        self.skin = r.choice(SKINS)
        self.hair = HAIRS[3] if role == "teacher" and r.random() < 0.5 else r.choice(HAIRS[:3])
        self.shirt = (0.15, 0.30, 0.55) if role == "teacher" else (0.12, 0.35, 0.18) if role == "guard" else r.choice(SHIRTS)
        self.pants = (0.10, 0.10, 0.13) if role in ("teacher", "guard") else r.choice(PANTS)
        self.state = "stand"
        self.held = None
        self.t0 = r.random() * 20.0
        self.speed = 1.3
        self.stride = 5.8
        self.path, self.pi, self.loop = [], 0, True
        self.wait = 0.0
        self.steps = []
        self.step_t = 0.0
        self.cycle, self.ci, self.ct = [], 0, 0.0
        self.world = None          # set for followers / seat-walkers so they respect walls and furniture
        self.avoid = False
        self.stuck = 0.0
        self.following = False
        self.seated = None

    # -------------------------------------------------------- behaviours
    def set_cycle(self, cycle, rnd=None):
        self.cycle = cycle
        self.ci = (rnd or random).randrange(len(cycle))
        self.ct = (rnd or random).random() * cycle[self.ci][1]
        self.state = cycle[self.ci][0]

    def set_path(self, path, speed=1.3, loop=True):
        self.path, self.pi, self.loop, self.speed = path, 0, loop, speed
        self.stride = min(10.0, speed * 4.5)

    def turn_toward(self, target, dt, rate=240.0):
        d = angle_diff(self.yaw, target)
        step = rate * dt
        self.yaw = target if abs(d) <= step else self.yaw + (step if d > 0 else -step)

    def move_to(self, tx, tz, dt, speed=None):
        """Walk toward a point. Returns True when it has been reached."""
        dx, dz = tx - self.x, tz - self.z
        d = math.hypot(dx, dz)
        if d < 0.08:
            return True
        sp = speed or self.speed
        st = min(d, sp * dt)
        if self.avoid and self.world is not None:
            ox, oz = self.x, self.z
            self.x, self.z = self.world.move(ox, oz, dx / d * st, dz / d * st, self.y, 0.22, False)
            if math.hypot(self.x - ox, self.z - oz) < st * 0.3:
                self.stuck += dt
                if self.stuck > 1.5:          # wedged against furniture: step to the goal rather than freeze
                    self.x, self.z, self.stuck = tx, tz, 0.0
                    return True
            else:
                self.stuck = 0.0
        else:
            self.x += dx / d * st
            self.z += dz / d * st
        self.turn_toward(math.degrees(math.atan2(dx, -dz)), dt, 300.0)
        self.state = "deliver" if self.held else "walk"
        return False

    def update(self, dt):
        if self.steps:
            s = self.steps[0]
            kind = s[0]
            if kind == "walk":
                if self.move_to(s[1], s[2], dt):
                    self.steps.pop(0)
            elif kind == "face":
                self.turn_toward(s[1], dt)
                if abs(angle_diff(self.yaw, s[1])) < 1.0:
                    self.steps.pop(0)
            elif kind == "do":
                self.state = s[1]
                self.step_t += dt
                if self.step_t >= s[2]:
                    self.step_t = 0.0
                    if s[3]:
                        s[3]()
                    self.steps.pop(0)
            elif kind == "call":
                s[1]()
                self.steps.pop(0)
            return
        if self.path:
            if self.wait > 0:
                self.wait -= dt
                self.state = "stand"
                return
            tx, tz = self.path[self.pi]
            if self.move_to(tx, tz, dt):
                self.pi += 1
                if self.pi >= len(self.path):
                    if self.loop:
                        self.pi = 0
                    else:
                        self.path = []
                        self.state = "stand"
                elif random.random() < 0.04:
                    self.wait = random.uniform(1.0, 3.0)
            return
        if self.cycle:
            self.ct += dt
            if self.ct >= self.cycle[self.ci][1]:
                self.ct = 0.0
                self.ci = (self.ci + 1) % len(self.cycle)
            self.state = self.cycle[self.ci][0]

    # --------------------------------------------------------------- pose
    def pose(self, t):
        t = t + self.t0
        s = self.state
        P = dict(drop=0.0, torso=0.0, hp=0.0, hy=0.0, lsx=0.0, lsz=0.0, lel=0.0, rsx=0.0, rsz=0.0, rel=0.0,
                 lh=0.0, lk=0.0, rh=0.0, rk=0.0)
        b = math.sin(t * 1.7)
        if s in ("stand", "guard"):
            P.update(lsx=3 + b * 2, rsx=3 - b * 2, lel=8, rel=8, torso=b * 0.8,
                     hy=(18 if s == "stand" else 6) * math.sin(t * 0.35))
        elif s in ("walk", "deliver"):
            ph = t * self.stride
            sw, cw = math.sin(ph), math.cos(ph)
            P.update(lh=32 * sw, rh=-32 * sw, lk=-38 * max(0.0, cw), rk=-38 * max(0.0, -cw),
                     lsx=-26 * sw, rsx=26 * sw, lel=10, rel=10, drop=0.035 * abs(sw))
            if s == "deliver":
                P.update(rsx=55, rel=70, lsx=-8 * sw)
        elif s in SEATED_STATES:
            P.update(drop=0.44, lh=90, rh=90, lk=-90, rk=-90, hy=8 * math.sin(t * 0.5))
            if s == "sit":
                P.update(lsx=38, rsx=38, lel=70, rel=70, hp=-4)
            elif s == "look":
                P.update(lsx=36, rsx=36, lel=70, rel=70, hp=6 + 3 * math.sin(t * 0.9), hy=12 * math.sin(t * 0.6))
            elif s == "write":
                P.update(torso=-14, hp=-26, rsx=52 + 3 * math.sin(t * 9), rel=62 + 4 * math.sin(t * 7),
                         rsz=8, lsx=40, lel=65, hy=4 * math.sin(t * 0.7))
            elif s == "read":
                P.update(lsx=58, rsx=58, lel=88, rel=88, hp=-22, torso=-6)
            elif s == "eat":
                u = (math.sin(t * 1.3) + 1) / 2
                P.update(rsx=35 + 60 * u, rel=50 + 70 * u, lsx=38, lel=70, hp=-8 + 8 * u)
            elif s == "raise":
                P.update(rsx=168, rel=12, rsz=6, lsx=36, lel=70, hp=8)
        elif s == "explain":
            a, c = math.sin(t * 2.1), math.sin(t * 1.6 + 1.2)
            P.update(rsx=48 + 22 * a, rel=70 + 25 * c, rsz=10 + 8 * a, lsx=38 + 18 * c, lel=60 + 20 * a,
                     lsz=-10 - 6 * c, hy=14 * math.sin(t * 0.8), torso=2 * a)
        elif s == "point":
            P.update(rsx=95, rel=6, rsz=6, lsx=15, lel=40, hp=6, torso=-2)
        elif s == "board":
            P.update(rsx=122 + 6 * math.sin(t * 5), rel=40 + 10 * math.sin(t * 7.3), lsx=10, lel=20, hp=8)
        elif s == "talk":
            a, c = math.sin(t * 2.3), math.sin(t * 1.7 + 0.8)
            P.update(rsx=40 + 20 * a, rel=70 + 18 * c, lsx=20 + 10 * c, lel=50, hy=20 * math.sin(t * 0.9),
                     torso=1.5 * a)
        elif s == "cook":
            P.update(torso=-10, hp=-18, rsx=60 + 10 * math.sin(t * 6), rel=50, lsx=34, lel=60, rsz=6)
        elif s == "place":
            P.update(torso=-32, hp=-20, rsx=75, rel=15, lsx=5, lel=10, lh=12, rh=12, lk=-18, rk=-18)
        elif s == "pick":
            P.update(torso=-8, rsx=60, rel=40, lsx=8, lel=10)
        return P

    # --------------------------------------------------------------- draw
    @staticmethod
    def _cube(c, sx, sy, sz, lst):
        glColor3f(c[0], c[1], c[2])
        glPushMatrix()
        glScalef(sx, sy, sz)
        glCallList(lst)
        glPopMatrix()

    def draw(self, t):
        P = self.pose(t)
        gfx.blob(self.x, self.z, 0.42 if P["drop"] < 0.3 else 0.5)
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glRotatef(-self.yaw, 0, 1, 0)
        glTranslatef(0, PELVIS_Y - P["drop"], 0)
        C_, T_, B_ = gfx.BOX_C, gfx.BOX_T, gfx.BOX_B
        self._cube(self.pants, 0.36, 0.20, 0.22, C_)
        for sgn, hip, knee in ((-1, P["lh"], P["lk"]), (1, P["rh"], P["rk"])):
            glPushMatrix()
            glTranslatef(sgn * 0.10, -0.05, 0)
            glRotatef(hip, 1, 0, 0)
            self._cube(self.pants, 0.15, 0.44, 0.17, T_)
            glTranslatef(0, -0.44, 0)
            glRotatef(knee, 1, 0, 0)
            self._cube(self.pants, 0.13, 0.43, 0.15, T_)
            glTranslatef(0, -0.43, 0)
            glPushMatrix()
            glTranslatef(0, -0.02, -0.06)
            self._cube(SHOE, 0.13, 0.07, 0.28, C_)
            glPopMatrix()
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 0.10, 0)
        glRotatef(P["torso"], 1, 0, 0)
        self._cube(self.shirt, 0.40, 0.50, 0.23, B_)
        glPushMatrix()                       # head
        glTranslatef(0, 0.63, 0)
        glRotatef(P["hy"], 0, 1, 0)
        glRotatef(P["hp"], 1, 0, 0)
        gfx.sph(0, 0, 0, 0.115, self.skin, 10)
        gfx.sph(0, 0.03, 0.025, 0.12, self.hair, 10)
        for ex in (-0.04, 0.04):
            glPushMatrix()
            glTranslatef(ex, 0.01, -0.108)
            self._cube((0.05, 0.05, 0.06), 0.025, 0.025, 0.02, C_)
            glPopMatrix()
        glPopMatrix()
        if self.state == "read":              # book held in front of the chest
            glPushMatrix()
            glTranslatef(0, 0.30, -0.24)
            glRotatef(-35, 1, 0, 0)
            self._cube((0.20, 0.30, 0.60), 0.24, 0.30, 0.04, C_)
            self._cube((0.95, 0.95, 0.90), 0.22, 0.28, 0.045, C_)
            glPopMatrix()
        for sgn, sx, sz, el in ((-1, P["lsx"], P["lsz"], P["lel"]), (1, P["rsx"], P["rsz"], P["rel"])):
            glPushMatrix()
            glTranslatef(sgn * 0.25, 0.46, 0)
            glRotatef(sz, 0, 0, 1)
            glRotatef(sx, 1, 0, 0)
            self._cube(self.shirt, 0.10, 0.30, 0.11, T_)
            glTranslatef(0, -0.30, 0)
            glRotatef(el, 1, 0, 0)
            self._cube(self.skin, 0.09, 0.27, 0.10, T_)
            glTranslatef(0, -0.27, 0)
            gfx.sph(0, 0, 0, 0.05, self.skin, 8)
            if sgn == 1 and self.held:
                glPushMatrix()
                if self.held == "paper":
                    glTranslatef(0, -0.08, -0.05)
                    self._cube((0.97, 0.97, 0.95), 0.21, 0.29, 0.008, C_)
                elif self.held == "stack":
                    glTranslatef(0, -0.08, -0.05)
                    self._cube((0.97, 0.97, 0.95), 0.21, 0.29, 0.05, C_)
                glPopMatrix()
            glPopMatrix()
        glPopMatrix()
        glPopMatrix()
'''

# ======================================================================
# SECTION: board
# ======================================================================
_SOURCES['board'] = r'''"""Classroom board: title, bullet points and animated diagrams of each Computer Graphics topic."""
import math

from OpenGL.GL import *

from . import gfx

CHALK = (0.95, 0.95, 0.90)
YELLOW = (1.0, 0.92, 0.45)
CYAN = (0.45, 0.88, 0.95)
GREEN = (0.5, 1.0, 0.55)
RED = (1.0, 0.45, 0.40)
ORANGE = (1.0, 0.65, 0.25)
_cache = {}


def _txt(s, x, y, h, color=CHALK, lw=1.8):
    gfx.stroke(s, x, y, 0, h, color, lw)
    glDisable(GL_LIGHTING)


def _line(x0, y0, x1, y1, color=CHALK, lw=2.0):
    glLineWidth(lw)
    glColor3f(*color)
    glBegin(GL_LINES)
    glVertex3f(x0, y0, 0)
    glVertex3f(x1, y1, 0)
    glEnd()


def _sq(x, y, s, color):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex3f(x, y, 0)
    glVertex3f(x + s, y, 0)
    glVertex3f(x + s, y + s, 0)
    glVertex3f(x, y + s, 0)
    glEnd()


def _grid(nx, ny, cell, color=(0.35, 0.5, 0.45)):
    glLineWidth(1.0)
    glColor3f(*color)
    glBegin(GL_LINES)
    for i in range(nx + 1):
        glVertex3f(i * cell, 0, 0)
        glVertex3f(i * cell, ny * cell, 0)
    for j in range(ny + 1):
        glVertex3f(0, j * cell, 0)
        glVertex3f(nx * cell, j * cell, 0)
    glEnd()


def _poly(pts, color, lw=2.0, fill=None):
    if fill:
        glColor3f(*fill)
        glBegin(GL_POLYGON)
        for x, y in pts:
            glVertex3f(x, y, 0)
        glEnd()
    glLineWidth(lw)
    glColor3f(*color)
    glBegin(GL_LINE_LOOP)
    for x, y in pts:
        glVertex3f(x, y, 0)
    glEnd()


# --------------------------------------------------------- algorithms
def dda_points(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    steps = int(max(abs(dx), abs(dy)))
    xi, yi = dx / steps, dy / steps
    x, y, pts = float(x1), float(y1), []
    for _ in range(steps + 1):
        pts.append((int(round(x)), int(round(y))))
        x += xi
        y += yi
    return pts


def bresenham_points(x1, y1, x2, y2):
    pts = []
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1
    x, y = x1, y1
    if dx >= dy:
        d = 2 * dy - dx
        for _ in range(dx + 1):
            pts.append((x, y))
            if d >= 0:
                y += sy
                d -= 2 * dx
            d += 2 * dy
            x += sx
    else:
        d = 2 * dx - dy
        for _ in range(dy + 1):
            pts.append((x, y))
            if d >= 0:
                x += sx
                d -= 2 * dy
            d += 2 * dx
            y += sy
    return pts


def midpoint_circle_steps(r):
    steps, x, y, p = [], 0, r, 1 - r
    while x <= y:
        steps.append((x, y))
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
    return steps


def outcode(x, y, xmin, ymin, xmax, ymax):
    c = 0
    if x < xmin:
        c |= 1
    if x > xmax:
        c |= 2
    if y < ymin:
        c |= 4
    if y > ymax:
        c |= 8
    return c


def cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    c0, c1 = outcode(x0, y0, xmin, ymin, xmax, ymax), outcode(x1, y1, xmin, ymin, xmax, ymax)
    while True:
        if not (c0 | c1):
            return x0, y0, x1, y1
        if c0 & c1:
            return None
        co = c0 or c1
        if co & 8:
            x, y = x0 + (x1 - x0) * (ymax - y0) / (y1 - y0), ymax
        elif co & 4:
            x, y = x0 + (x1 - x0) * (ymin - y0) / (y1 - y0), ymin
        elif co & 2:
            x, y = xmax, y0 + (y1 - y0) * (xmax - x0) / (x1 - x0)
        else:
            x, y = xmin, y0 + (y1 - y0) * (xmin - x0) / (x1 - x0)
        if co == c0:
            x0, y0 = x, y
            c0 = outcode(x0, y0, xmin, ymin, xmax, ymax)
        else:
            x1, y1 = x, y
            c1 = outcode(x1, y1, xmin, ymin, xmax, ymax)


# ------------------------------------------------------------ diagrams
def _d_intro(p, t):
    names = ["Model", "Transform", "Light", "Project", "Raster"]
    for i, n in enumerate(names):
        x = i * 0.92
        on = p * 5.2 > i
        _poly([(x, 0.8), (x + 0.8, 0.8), (x + 0.8, 1.3), (x, 1.3)], YELLOW if on else CHALK, 2.0,
              (0.25, 0.3, 0.1) if on else None)
        _txt(n, x + 0.06, 1.0, 0.12, YELLOW if on else CHALK)
        if i < 4:
            _line(x + 0.8, 1.05, x + 0.92, 1.05, CYAN, 2.5)
    _txt("Rendering Pipeline", 0.9, 0.35, 0.16, CYAN)


def _grid_scene(nx, ny):
    cell = 0.13
    _grid(nx, ny, cell)
    return cell


def _d_dda(p, t):
    key = "dda"
    if key not in _cache:
        _cache[key] = dda_points(2, 2, 26, 10)
    pts = _cache[key]
    cell = _grid_scene(30, 13)
    n = int(p * len(pts))
    for x, y in pts[:n]:
        _sq(x * cell + 0.01, y * cell + 0.01, cell - 0.02, CYAN)
    _line(2.5 * cell, 2.5 * cell, 26.5 * cell, 10.5 * cell, YELLOW, 1.5)
    _txt("DDA: (2,2) to (26,10)", 0.2, 1.62, 0.1, YELLOW)


def _d_bres(p, t):
    key = "bres"
    if key not in _cache:
        _cache[key] = bresenham_points(2, 10, 26, 3)
    pts = _cache[key]
    cell = _grid_scene(30, 13)
    n = int(p * len(pts))
    for x, y in pts[:n]:
        _sq(x * cell + 0.01, y * cell + 0.01, cell - 0.02, GREEN)
    _line(2.5 * cell, 10.5 * cell, 26.5 * cell, 3.5 * cell, YELLOW, 1.5)
    _txt("Bresenham: (2,10) to (26,3)", 0.2, 1.62, 0.1, YELLOW)


def _d_circle(p, t):
    key = "circle"
    if key not in _cache:
        _cache[key] = midpoint_circle_steps(5)
    steps = _cache[key]
    cell = _grid_scene(30, 13)
    cx, cy = 15, 6
    n = int(p * len(steps)) + 1
    for x, y in steps[:n]:
        for dx, dy in ((x, y), (y, x), (-x, y), (-y, x), (x, -y), (y, -x), (-x, -y), (-y, -x)):
            _sq((cx + dx) * cell + 0.01, (cy + dy) * cell + 0.01, cell - 0.02, ORANGE)
    _txt("Midpoint circle  r = 5", 0.2, 1.62, 0.1, YELLOW)


def _tri(p0, ang, sc, tx, ty):
    base = [(0, 0), (0.55, 0), (0.2, 0.6)]
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(tx + sc * (x * c - y * s), ty + sc * (x * s + y * c)) for x, y in base]


def _d_t2d(p, t):
    _poly(_tri(0, 0, 1, 0.5, 0.5), (0.6, 0.6, 0.6), 1.5)
    if p < 0.34:
        k = p / 0.34
        tri = _tri(0, 0, 1, 0.5 + 1.6 * k, 0.5)
        lab = "Translate  T(tx, ty)"
    elif p < 0.67:
        k = (p - 0.34) / 0.33
        tri = _tri(0, 70 * k, 1, 2.1, 0.5)
        lab = "Rotate  R(theta)"
    else:
        k = (p - 0.67) / 0.33
        tri = _tri(0, 70, 1 + 0.6 * k, 2.1, 0.5)
        lab = "Scale  S(sx, sy)"
    _poly(tri, YELLOW, 2.5, (0.35, 0.3, 0.1))
    _txt(lab, 0.3, 1.55, 0.12, CYAN)
    _txt("[x' y' 1] = [x y 1] * M", 2.3, 0.2, 0.1, CHALK)


def _d_t3d(p, t):
    glPushMatrix()
    glTranslatef(2.3, 0.85, 0.0)
    glRotatef(t * 40, 1, 1, 0)
    k = 0.5 + 0.12 * math.sin(t * 1.2)
    glScalef(k, k, k)
    v = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    glLineWidth(2.5)
    glColor3f(*CYAN)
    glBegin(GL_LINES)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
        glVertex3f(*v[a])
        glVertex3f(*v[b])
    glEnd()
    glPopMatrix()
    _txt("M = T * R * S", 0.3, 1.5, 0.13, YELLOW)


def _d_clip(p, t):
    xmin, ymin, xmax, ymax = 1.6, 0.4, 3.0, 1.4
    _poly([(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)], CHALK, 2.5)
    lines = [(0.4, 0.2, 3.9, 1.65), (0.5, 1.6, 1.2, 1.35), (2.0, 0.7, 2.6, 1.1), (3.2, 0.3, 4.0, 1.0)]
    nvis = min(len(lines), int(p * 5) + 1)
    for i, (x0, y0, x1, y1) in enumerate(lines[:nvis]):
        _line(x0, y0, x1, y1, RED, 2.0)
        r = cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax)
        if r and p > 0.4 + i * 0.1:
            _line(r[0], r[1], r[2], r[3], GREEN, 3.5)
        if i == 0:
            _txt("%04d" % int(bin(outcode(x0, y0, xmin, ymin, xmax, ymax))[2:]), x0, y0 - 0.15, 0.09, YELLOW)
            _txt("%04d" % int(bin(outcode(x1, y1, xmin, ymin, xmax, ymax))[2:]), x1 - 0.35, y1 + 0.05, 0.09, YELLOW)
    _txt("Clip window", 1.7, 0.15, 0.1, CHALK)


def _d_fill(p, t):
    poly = [(1.0, 0.3), (2.6, 0.2), (3.6, 0.9), (2.4, 1.6), (1.2, 1.3)]
    ytop = 0.2 + p * 1.45
    y = 0.22
    glLineWidth(1.5)
    glColor3f(*ORANGE)
    glBegin(GL_LINES)
    while y < ytop:
        xs = []
        for i in range(len(poly)):
            (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (y - ay) / (by - ay) * (bx - ax))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            glVertex3f(xs[k], y, 0)
            glVertex3f(xs[k + 1], y, 0)
        y += 0.045
    glEnd()
    _poly(poly, CHALK, 2.5)
    _line(0.7, ytop, 3.9, ytop, CYAN, 1.5)
    _txt("Scan-line y", 3.0, ytop + 0.04, 0.09, CYAN)


DIAGRAMS = {"intro": _d_intro, "dda": _d_dda, "bres": _d_bres, "circle": _d_circle, "t2d": _d_t2d,
            "t3d": _d_t3d, "clip": _d_clip, "fill": _d_fill}


def draw_board(anchor, topic, prog, t):
    """anchor = (x0, y0, z, w, h) lower-left corner of the board's front face."""
    x0, y0, z, bw, bh = anchor
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glPushMatrix()
    glTranslatef(x0, y0, z + 0.004)
    _txt(topic["title"], 0.2, bh - 0.36, 0.2, YELLOW, 2.2)
    _line(0.2, bh - 0.46, 0.2 + 0.72 * 0.2 * len(topic["title"]), bh - 0.46, CYAN, 2.0)
    for i, ln in enumerate(topic["lines"]):
        start = 0.05 + i * 0.1
        k = max(0.0, min(1.0, (prog - start) / 0.08))
        n = int(len(ln) * k)
        if n:
            _txt(ln[:n], 0.25, bh - 0.9 - i * 0.34, 0.15, CHALK, 1.6)
    glPushMatrix()
    glTranslatef(5.2, 0.14, 0)
    p = max(0.0, min(1.0, (prog - 0.12) / 0.6))
    DIAGRAMS[topic["key"]](p, t)
    glPopMatrix()
    glPopMatrix()
    glEnable(GL_LIGHTING)
'''

# ======================================================================
# SECTION: world
# ======================================================================
_SOURCES['world'] = r'''"""World: campus geometry, collision, doors, seats and dynamic scenery."""
import math
import random

from OpenGL.GL import *

from . import config as C
from . import gfx

WOOD = (0.62, 0.42, 0.24)
DARK = (0.18, 0.18, 0.20)
WHITE = (0.96, 0.96, 0.95)
CREAM = (0.93, 0.91, 0.84)
GREEN_BOARD = (0.09, 0.27, 0.20)
G = 6.0  # collision grid cell


# --------------------------------------------------------------- vehicles
def draw_car(color):
    gfx.box(-0.9, 0.35, -2.1, 0.9, 0.95, 2.1, color)
    gfx.box(-0.8, 0.95, -1.0, 0.8, 1.42, 1.2, (0.25, 0.36, 0.46))
    gfx.box(-0.82, 1.40, -1.05, 0.82, 1.47, 1.25, color)
    gfx.box(-0.7, 0.5, -2.12, -0.4, 0.7, -2.1, (1, 0.95, 0.6))
    gfx.box(0.4, 0.5, -2.12, 0.7, 0.7, -2.1, (1, 0.95, 0.6))
    for wx, wz in ((-0.9, -1.3), (0.9, -1.3), (-0.9, 1.3), (0.9, 1.3)):
        gfx.wheel(wx, 0.33, wz, 0.33, 0.22)


def draw_bus(color):
    gfx.box(-1.3, 0.5, -5.2, 1.3, 3.0, 5.2, color)
    gfx.box(-1.32, 1.6, -5.0, 1.32, 2.5, 4.9, (0.22, 0.33, 0.44))
    gfx.box(-1.32, 0.9, -5.22, 1.32, 1.1, 5.22, (0.95, 0.95, 0.95))
    gfx.box(-1.1, 1.7, -5.22, 1.1, 2.6, -5.19, (0.22, 0.33, 0.44))
    for wx, wz in ((-1.3, -3.4), (1.3, -3.4), (-1.3, 3.2), (1.3, 3.2)):
        gfx.wheel(wx, 0.5, wz, 0.5, 0.3)


def draw_bike(color):
    gfx.box(-0.07, 0.45, -0.5, 0.07, 0.85, 0.5, color)
    gfx.box(-0.1, 0.85, -0.1, 0.1, 0.95, 0.5, (0.1, 0.1, 0.1))
    gfx.box(-0.35, 0.95, -0.52, 0.35, 1.0, -0.48, (0.15, 0.15, 0.15))
    gfx.wheel(0, 0.32, -0.75, 0.32, 0.1)
    gfx.wheel(0, 0.32, 0.75, 0.32, 0.1)


VEH = {"car": draw_car, "bus": draw_bus, "bike": draw_bike}


class Vehicle:
    def __init__(self, kind, color, x, z, speed):
        self.kind, self.color, self.x, self.z, self.speed = kind, color, x, z, speed

    def update(self, dt):
        self.x += self.speed * dt
        if self.speed > 0 and self.x > 88:
            self.x = -88
        if self.speed < 0 and self.x < -88:
            self.x = 88

    def draw(self):
        yaw = 270 if self.speed > 0 else 90   # forward is -z locally; +x travel needs yaw 270
        gfx.blob(self.x, self.z, 2.4 if self.kind == "bus" else 1.4)
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glRotatef(-yaw, 0, 1, 0)
        VEH[self.kind](self.color)
        glPopMatrix()


# ------------------------------------------------------------------ doors
class Door:
    def __init__(self, axis, hx, hz, width, open_toward, label, y=0.0, h=2.5, color=(0.50, 0.30, 0.16), tex="wood"):
        self.axis, self.hx, self.hz, self.width = axis, hx, hz, width
        self.tex = tex
        self.locked = False
        self.kind = ""
        s = 1.0 if width > 0 else -1.0
        self.swing = (-s * open_toward) if axis == "x" else (s * open_toward)
        self.label, self.y, self.h, self.color = label, y, h, color
        self.angle = 0.0
        self.target = 0.0
        self.partner = None

    @property
    def is_open(self):
        return self.target > 45

    def toggle(self):
        if self.locked and not self.is_open:
            return
        self.target = 0.0 if self.is_open else 95.0
        if self.partner:
            self.partner.target = self.target

    def update(self, dt):
        d = self.target - self.angle
        step = 200.0 * dt
        self.angle = self.target if abs(d) <= step else self.angle + (step if d > 0 else -step)

    def center(self):
        if self.axis == "x":
            return self.hx + self.width / 2, self.hz
        return self.hx, self.hz + self.width / 2

    def collider(self):
        if self.angle > 40:
            return None
        t = 0.18
        a, b = sorted((0.0, self.width))
        if self.axis == "x":
            return (self.hx + a, self.hz - t, self.hx + b, self.hz + t, self.y, self.y + self.h)
        return (self.hx - t, self.hz + a, self.hx + t, self.hz + b, self.y, self.y + self.h)

    def draw(self):
        w, h = self.width, self.h
        a, b = min(0.0, w), max(0.0, w)
        glPushMatrix()
        glTranslatef(self.hx, self.y, self.hz)
        glRotatef(self.angle * self.swing, 0, 1, 0)
        if self.axis == "x":
            gfx.box(a, 0, -0.04, b, h, 0.04, self.color, self.tex, 1.0)
            gfx.box(w * 0.85 - 0.04, 1.0, -0.09, w * 0.85 + 0.04, 1.08, 0.09, (0.85, 0.8, 0.45))
        else:
            gfx.box(-0.04, 0, a, 0.04, h, b, self.color, self.tex, 1.0)
            gfx.box(-0.09, 1.0, w * 0.85 - 0.04, 0.09, 1.08, w * 0.85 + 0.04, (0.85, 0.8, 0.45))
        glPopMatrix()


# ------------------------------------------------------------------ world
class World:
    def __init__(self):
        self.ops, self.glass_ops, self.emit_ops, self.shadow_ops = [], [], [], []
        self.colliders, self.grid = [], {}
        self.surfaces = []
        self.doors, self.seats, self.rooms, self.areas = [], [], [], []
        self.tubes, self.fans, self.switches, self.vehicles = [], [], [], []
        self.light_on = {}
        self.anchors = {}
        self.by = 0.0            # base height used while furnishing upper floors
        self.no_tree = []
        self.lists = {}
        self.fan_angle = 0.0
        self.rnd = random.Random(21)

    # ------------------------------------------------------ collision data
    def add_collider(self, x0, z0, x1, z1, y0=0.0, y1=3.0):
        if x1 < x0:
            x0, x1 = x1, x0
        if z1 < z0:
            z0, z1 = z1, z0
        c = (x0, z0, x1, z1, y0, y1)
        self.colliders.append(c)
        for i in range(int(math.floor(x0 / G)), int(math.floor(x1 / G)) + 1):
            for j in range(int(math.floor(z0 / G)), int(math.floor(z1 / G)) + 1):
                self.grid.setdefault((i, j), []).append(c)

    @staticmethod
    def _hit(c, x, z, feet, height, r):
        x0, z0, x1, z1, y0, y1 = c
        if feet + height <= y0 or feet + 0.35 >= y1:
            return False
        cx = min(max(x, x0), x1)
        cz = min(max(z, z0), z1)
        return (x - cx) ** 2 + (z - cz) ** 2 < r * r

    def collides(self, x, z, feet, height=C.PLAYER_HEIGHT, r=C.PLAYER_RADIUS, doors=True):
        keys = {(int(math.floor((x + dx) / G)), int(math.floor((z + dz) / G))) for dx in (-r, r) for dz in (-r, r)}
        for k in keys:
            for c in self.grid.get(k, ()):
                if self._hit(c, x, z, feet, height, r):
                    return True
        for d in (self.doors if doors else ()):
            c = d.collider()
            if c and self._hit(c, x, z, feet, height, r):
                return True
        for s in self.surfaces:
            if s["kind"] == "ramp" and s["x0"] - r < x < s["x1"] + r and s["z0"] - r < z < s["z1"] + r:
                if feet + C.STEP_HEIGHT < self._ramp_h(s, x, z):
                    return True
        return False

    @staticmethod
    def _ramp_h(s, x, z):
        z = min(max(z, s["z0"]), s["z1"])
        t = (z - s["zs"]) / (s["ze"] - s["zs"])
        return s["ys"] + (s["ye"] - s["ys"]) * min(max(t, 0.0), 1.0)

    def floor_height(self, x, z, feet):
        best = 0.0
        for s in self.surfaces:
            if s["x0"] <= x <= s["x1"] and s["z0"] <= z <= s["z1"]:
                h = s["y"] if s["kind"] == "slab" else self._ramp_h(s, x, z)
                if h <= feet + C.STEP_HEIGHT and h > best:
                    best = h
        return best

    def move(self, x, z, dx, dz, feet, r=C.PLAYER_RADIUS, doors=True):
        nx = x + dx
        if self.collides(nx, z, feet, C.PLAYER_HEIGHT, r, doors):
            nx = x
        nz = z + dz
        if self.collides(nx, nz, feet, C.PLAYER_HEIGHT, r, doors):
            nz = z
        return nx, nz

    def locate(self, x, y, z):
        for r in self.rooms:
            if r["x0"] <= x <= r["x1"] and r["z0"] <= z <= r["z1"] and r["y0"] - 0.2 <= y < r["y1"]:
                return r
        for a in self.areas:
            if a["x0"] <= x <= a["x1"] and a["z0"] <= z <= a["z1"]:
                return a
        name = "Main Campus Road" if abs(x) < 5 else "University Campus"
        return dict(name=name, key="outside", zone="outside")

    # ---------------------------------------------------- build helpers
    def room(self, name, key, zone, x0, z0, x1, z1, y0=0.0, y1=4.0):
        self.rooms.append(dict(name=name, key=key, zone=zone, x0=x0, z0=z0, x1=x1, z1=z1, y0=y0, y1=y1))
        self.light_on.setdefault(key, True)

    def area(self, name, x0, z0, x1, z1):
        self.areas.append(dict(name=name, key="outside", zone="outside", x0=x0, z0=z0, x1=x1, z1=z1))

    def box(self, x0, y0, z0, x1, y1, z1, color, tex=None, tile=2.0, solid=False, shadow=False,
            emit=False, glass=False, alpha=1.0):
        if x1 < x0:
            x0, x1 = x1, x0
        if z1 < z0:
            z0, z1 = z1, z0
        y0 += self.by
        y1 += self.by
        fn = lambda: gfx.box(x0, y0, z0, x1, y1, z1, color, tex, tile, alpha)
        (self.glass_ops if glass else self.emit_ops if emit else self.ops).append(fn)
        if solid:
            self.add_collider(x0, z0, x1, z1, y0, y1)
        if shadow:
            self.shadow_ops.append(lambda: gfx.shadow_box(x0, y0, z0, x1, y1, z1))

    def cyl(self, x, y, z, r, h, color, solid=False, shadow=False, slices=14):
        y += self.by
        self.ops.append(lambda: gfx.cyl(x, y, z, r, h, color, slices))
        if solid:
            self.add_collider(x - r, z - r, x + r, z + r, y, y + h)
        if shadow:
            self.shadow_ops.append(lambda: gfx.shadow_box(x - r, y, z - r, x + r, y + h, z + r))

    def sph(self, x, y, z, r, color, shadow=False, seg=10):
        y += self.by
        self.ops.append(lambda: gfx.sph(x, y, z, r, color, seg))
        if shadow:
            self.shadow_ops.append(lambda: gfx.shadow_sph(x, y, z, r))

    def cone(self, x, y, z, r, h, color):
        y += self.by
        self.ops.append(lambda: gfx.cone(x, y, z, r, h, color))

    def quad(self, x0, z0, x1, z1, y, color, tex=None, tile=4.0):
        self.ops.append(lambda: gfx.quad_xz(x0, z0, x1, z1, y, color, tex, tile))

    def text(self, s, x, y, z, h, color=(1, 1, 1), face=0.0, lw=2.0):
        y += self.by

        def fn():
            glPushMatrix()
            glTranslatef(x, y, z)
            glRotatef(face, 0, 1, 0)
            gfx.stroke(s, 0, 0, 0, h, color, lw)
            glDisable(GL_LIGHTING)       # emit list is drawn unlit; stroke() re-enables lighting
            glPopMatrix()
        self.emit_ops.append(fn)

    def sign(self, s, cx, cy, cz, w, h, face, bg=(0.08, 0.16, 0.35), fg=(1, 0.9, 0.5), th=0.07, size=None):
        """Sign board centred at (cx,cy,cz); face = yaw angle so that (sin a, cos a) is the viewing direction."""
        cy += self.by
        size = size or min(h * 0.55, (w * 0.92) / (0.72 * max(1, len(s))))

        def fn():
            glPushMatrix()
            glTranslatef(cx, cy, cz)
            glRotatef(face, 0, 1, 0)
            gfx.box(-w / 2, -h / 2, -th / 2, w / 2, h / 2, th / 2, bg)
            gfx.box(-w / 2 - 0.03, -h / 2 - 0.03, -th / 2 - 0.01, w / 2 + 0.03, -h / 2 + 0.03, th / 2 + 0.01, (0.9, 0.9, 0.9))
            gfx.box(-w / 2 - 0.03, h / 2 - 0.03, -th / 2 - 0.01, w / 2 + 0.03, h / 2 + 0.03, th / 2 + 0.01, (0.9, 0.9, 0.9))
            glPopMatrix()
        self.ops.append(fn)
        tw = 0.72 * size * len(s)
        # text sits in front of the board: offset along local axes
        a = math.radians(face)
        rx, rz = math.cos(a), -math.sin(a)       # local +x in world
        nx, nz = math.sin(a), math.cos(a)         # local +z in world
        px = cx - rx * tw / 2 + nx * (th / 2 + 0.012)
        pz = cz - rz * tw / 2 + nz * (th / 2 + 0.012)
        self.text(s, px, cy - self.by - size / 2, pz, size, fg, face, 2.0)

    def wall(self, axis, a0, a1, fixed, y0, y1, th=0.25, gaps=(), color=CREAM, tex="plaster", tile=3.0, solid=True):
        h = th / 2
        segs, cur = [], a0
        for g in sorted(gaps, key=lambda g: g[0]):
            c, wd = g[0], g[1]
            top = g[2] if len(g) > 2 else 2.5
            g0, g1 = c - wd / 2, c + wd / 2
            if g0 > cur:
                segs.append((cur, g0, y0, y1))
            if y0 + top < y1:
                segs.append((g0, g1, y0 + top, y1))
            cur = g1
        if cur < a1:
            segs.append((cur, a1, y0, y1))
        for s0, s1, sy0, sy1 in segs:
            if axis == "x":
                self.box(s0, sy0, fixed - h, s1, sy1, fixed + h, color, tex, tile, solid=solid)
            else:
                self.box(fixed - h, sy0, s0, fixed + h, sy1, s1, color, tex, tile, solid=solid)

    def window(self, axis, c, fixed, y0, w=1.6, h=1.3, th=0.4):
        e = th / 2 + 0.012
        f = 0.06
        if axis == "x":
            self.box(c - w / 2, y0, fixed - e, c + w / 2, y0 + h, fixed + e, (0.50, 0.72, 0.88), glass=True, alpha=0.8)
            for bx0, by0, bx1, by1 in ((c - w / 2, y0, c + w / 2, y0 + f), (c - w / 2, y0 + h - f, c + w / 2, y0 + h),
                                       (c - w / 2, y0, c - w / 2 + f, y0 + h), (c + w / 2 - f, y0, c + w / 2, y0 + h),
                                       (c - 0.03, y0, c + 0.03, y0 + h)):
                self.box(bx0, by0, fixed - e - 0.004, bx1, by1, fixed + e + 0.004, WHITE)
        else:
            self.box(fixed - e, y0, c - w / 2, fixed + e, y0 + h, c + w / 2, (0.50, 0.72, 0.88), glass=True, alpha=0.8)
            for bz0, by0, bz1, by1 in ((c - w / 2, y0, c + w / 2, y0 + f), (c - w / 2, y0 + h - f, c + w / 2, y0 + h),
                                       (c - w / 2, y0, c - w / 2 + f, y0 + h), (c + w / 2 - f, y0, c + w / 2, y0 + h),
                                       (c - 0.03, y0, c + 0.03, y0 + h)):
                self.box(fixed - e - 0.004, by0, bz0, fixed + e + 0.004, by1, bz1, WHITE)

    def floor(self, x0, z0, x1, z1, tex="tile", color=(1, 1, 1), y=0.03, tile=2.0):
        self.quad(x0, z0, x1, z1, y, color, tex, tile)

    def slab(self, x0, z0, x1, z1, y, thick=0.3):
        self.box(x0, y - thick, z0, x1, y, z1, (0.82, 0.82, 0.80), "concrete", 3.0)
        self.surfaces.append(dict(kind="slab", x0=x0, z0=z0, x1=x1, z1=z1, y=y))

    def add_door(self, axis, hx, hz, width, open_toward, label, y=0.0, h=2.5, color=(0.50, 0.30, 0.16), tex="wood"):
        d = Door(axis, hx, hz, width, open_toward, label, y, h, color, tex)
        self.doors.append(d)
        return d

    def double_door(self, axis, c, fixed, width, open_toward, label, y=0.0, h=2.8, color=(0.42, 0.26, 0.14), tex="wood"):
        hw = width / 2
        if axis == "x":
            a = self.add_door("x", c - hw, fixed, hw, open_toward, label, y, h, color, tex)
            b = self.add_door("x", c + hw, fixed, -hw, open_toward, label, y, h, color, tex)
        else:
            a = self.add_door("z", fixed, c - hw, hw, open_toward, label, y, h, color, tex)
            b = self.add_door("z", fixed, c + hw, -hw, open_toward, label, y, h, color, tex)
        a.partner, b.partner = b, a
        return a

    # ------------------------------------------------------- furniture
    def chair(self, x, z, yaw=0.0, color=(0.55, 0.35, 0.2)):
        by = self.by

        def fn():
            glPushMatrix()
            glTranslatef(x, by, z)
            glRotatef(-yaw, 0, 1, 0)
            gfx.box(-0.22, 0.38, -0.22, 0.22, 0.42, 0.22, color)
            gfx.box(-0.22, 0.42, 0.18, 0.22, 0.85, 0.22, color)
            for lx, lz in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
                gfx.box(lx - 0.02, 0, lz - 0.02, lx + 0.02, 0.38, lz + 0.02, DARK)
            glPopMatrix()
        self.ops.append(fn)

    def desk(self, x, z, w=1.3, d=0.6, h=0.75):
        self.box(x - w / 2, h - 0.04, z - d / 2, x + w / 2, h, z + d / 2, (0.85, 0.85, 0.85), "wood", 1.0)
        for lx in (x - w / 2 + 0.04, x + w / 2 - 0.04):
            for lz in (z - d / 2 + 0.04, z + d / 2 - 0.04):
                self.box(lx - 0.02, 0, lz - 0.02, lx + 0.02, h - 0.04, lz + 0.02, DARK)
        self.box(x - w / 2 + 0.05, 0.35, z - d / 2 + 0.03, x + w / 2 - 0.05, h - 0.04, z - d / 2 + 0.05, (0.55, 0.40, 0.25))
        self.add_collider(x - w / 2, z - d / 2, x + w / 2, z + d / 2, self.by, self.by + h)

    def table(self, x, z, w, d, h=0.75, tex="wood", color=(0.85, 0.85, 0.85)):
        self.box(x - w / 2, h - 0.05, z - d / 2, x + w / 2, h, z + d / 2, color, tex, 1.0)
        for lx in (x - w / 2 + 0.08, x + w / 2 - 0.08):
            for lz in (z - d / 2 + 0.08, z + d / 2 - 0.08):
                self.box(lx - 0.04, 0, lz - 0.04, lx + 0.04, h - 0.05, lz + 0.04, DARK)
        self.add_collider(x - w / 2, z - d / 2, x + w / 2, z + d / 2, self.by, self.by + h)

    def notebook(self, x, z, color=(0.2, 0.3, 0.7), h=0.75):
        self.box(x - 0.14, h, z - 0.1, x + 0.14, h + 0.015, z + 0.1, color)
        self.box(x - 0.12, h + 0.015, z - 0.08, x + 0.12, h + 0.02, z + 0.08, (0.97, 0.97, 0.95))

    def computer(self, x, z, h=0.75, face=0.0):
        """Monitor + keyboard + CPU on a desk, screen toward +z (face=0) ."""
        s = -1 if face == 180 else 1
        self.box(x - 0.22, h, z - 0.05, x + 0.22, h + 0.02, z + 0.05, (0.2, 0.2, 0.22))
        self.box(x - 0.03, h + 0.02, z - 0.02, x + 0.03, h + 0.15, z + 0.02, (0.15, 0.15, 0.17))
        self.box(x - 0.25, h + 0.15, z - 0.03, x + 0.25, h + 0.45, z + 0.03, (0.1, 0.1, 0.12))
        self.box(x - 0.22, h + 0.17, z + s * 0.031, x + 0.22, h + 0.43, z + s * 0.034, (0.25, 0.5, 0.75), emit=True)
        self.box(x - 0.2, h, z + s * 0.2, x + 0.2, h + 0.02, z + s * 0.32, (0.8, 0.8, 0.8))
        self.box(x + 0.3, h, z - 0.1, x + 0.48, h + 0.38, z + 0.12, (0.25, 0.25, 0.28))

    def backpack(self, x, z, color, rot=0.0):
        self.box(x - 0.15, 0, z - 0.09, x + 0.15, 0.42, z + 0.09, color)
        self.box(x - 0.1, 0.05, z - 0.13, x + 0.1, 0.25, z - 0.09, (0.2, 0.2, 0.2))

    def seat(self, kind, zone, key, x, z, yaw, desk=None, label=""):
        s = dict(kind=kind, zone=zone, key=key, x=x, z=z, yaw=yaw, desk=desk, npc=None, taken=False,
                 paper=None, label=label, y=self.by)
        self.seats.append(s)
        return s

    def tube_row(self, zone, key, xs, zs, y=3.62, length=1.3):
        for x in xs:
            for z in zs:
                self.tubes.append(dict(zone=zone, key=key, x=x, y=y + self.by, z=z, len=length))

    def fan(self, zone, x, y, z):
        self.fans.append(dict(zone=zone, x=x, y=y + self.by, z=z))
        self.box(x - 0.02, y, z - 0.02, x + 0.02, y + 0.3, z + 0.02, DARK)

    def switch(self, key, x, z, face, label="lights"):
        self.switches.append(dict(key=key, x=x, z=z, label=label, y=self.by))
        if face in (0, 180):
            self.box(x - 0.06, 1.25, z - 0.02, x + 0.06, 1.45, z + 0.02, (0.92, 0.92, 0.9))
        else:
            self.box(x - 0.02, 1.25, z - 0.06, x + 0.02, 1.45, z + 0.06, (0.92, 0.92, 0.9))

    def plant(self, x, z, s=1.0):
        self.cyl(x, 0, z, 0.2 * s, 0.4 * s, (0.6, 0.35, 0.2), solid=True)
        self.sph(x, 0.75 * s, z, 0.35 * s, (0.2, 0.55, 0.22))
        self.sph(x + 0.1 * s, 1.0 * s, z, 0.25 * s, (0.25, 0.62, 0.25))

    def cabinet(self, x0, z0, x1, z1, h=1.9, color=(0.55, 0.58, 0.62)):
        self.box(x0, 0, z0, x1, h, z1, color, solid=True)
        mid = (x0 + x1) / 2
        self.box(mid - 0.01, 0.05, z0 - 0.002, mid + 0.01, h - 0.05, z1 + 0.002, DARK)

    def clock(self, x, y, z, face):
        a = math.radians(face)
        nx, nz = math.sin(a), math.cos(a)
        by = self.by

        def fn():
            glPushMatrix()
            glTranslatef(x, y + by, z)
            glRotatef(face, 0, 1, 0)
            gfx.box(-0.3, -0.3, -0.03, 0.3, 0.3, 0.03, (0.15, 0.15, 0.17))
            gfx.box(-0.26, -0.26, 0.03, 0.26, 0.26, 0.035, (0.97, 0.97, 0.95))
            gfx.box(-0.012, 0.0, 0.036, 0.012, 0.2, 0.04, (0.1, 0.1, 0.1))
            gfx.box(0.0, -0.012, 0.036, 0.15, 0.012, 0.04, (0.1, 0.1, 0.1))
            glPopMatrix()
        self.ops.append(fn)

    def tree(self, x, z, kind=0, s=1.0):
        self.cyl(x, 0, z, 0.17 * s, 2.3 * s, (0.40, 0.26, 0.14), solid=True, slices=8)
        if kind == 0:
            self.sph(x, 3.2 * s, z, 1.7 * s, (0.17, 0.48, 0.18), shadow=True)
            self.sph(x + 0.6 * s, 4.0 * s, z - 0.3 * s, 1.2 * s, (0.22, 0.56, 0.20))
        else:
            self.cone(x, 1.6 * s, z, 1.5 * s, 2.2 * s, (0.12, 0.40, 0.18))
            self.cone(x, 2.8 * s, z, 1.2 * s, 2.0 * s, (0.15, 0.46, 0.20))
            self.cone(x, 3.9 * s, z, 0.8 * s, 1.7 * s, (0.18, 0.52, 0.22))
            self.shadow_ops.append(lambda: gfx.shadow_sph(x, 3.0 * s, z, 1.3 * s))

    def bench(self, x, z, along="x"):
        if along == "x":
            self.box(x - 0.9, 0.42, z - 0.25, x + 0.9, 0.48, z + 0.25, WOOD, "wood", 1.0)
            self.box(x - 0.9, 0.5, z + 0.22, x + 0.9, 0.9, z + 0.27, WOOD, "wood", 1.0)
            for lx in (x - 0.8, x + 0.8):
                self.box(lx - 0.04, 0, z - 0.2, lx + 0.04, 0.42, z + 0.25, DARK)
            self.add_collider(x - 0.9, z - 0.27, x + 0.9, z + 0.27, 0, 0.9)
        else:
            self.box(x - 0.25, 0.42, z - 0.9, x + 0.25, 0.48, z + 0.9, WOOD, "wood", 1.0)
            self.box(x + 0.22, 0.5, z - 0.9, x + 0.27, 0.9, z + 0.9, WOOD, "wood", 1.0)
            for lz in (z - 0.8, z + 0.8):
                self.box(x - 0.2, 0, lz - 0.04, x + 0.25, 0.42, lz + 0.04, DARK)
            self.add_collider(x - 0.27, z - 0.9, x + 0.27, z + 0.9, 0, 0.9)

    def lamp(self, x, z):
        self.cyl(x, 0, z, 0.07, 5.2, (0.25, 0.27, 0.3), solid=True, slices=8)
        self.box(x - 0.5, 5.15, z - 0.07, x + 0.1, 5.25, z + 0.07, (0.25, 0.27, 0.3))
        self.box(x - 0.6, 5.05, z - 0.14, x - 0.3, 5.12, z + 0.14, (1, 0.97, 0.8), emit=True)

    def bin(self, x, z):
        self.cyl(x, 0, z, 0.25, 0.8, (0.15, 0.5, 0.25), solid=True, shadow=False)
        self.cyl(x, 0.8, z, 0.27, 0.06, (0.1, 0.35, 0.2))

    # ---------------------------------------------------- tree helper
    def _free(self, x, z, r=2.0):
        for x0, z0, x1, z1 in self.no_tree:
            if x0 - r < x < x1 + r and z0 - r < z < z1 + r:
                return False
        return True

    def keep_clear(self, x0, z0, x1, z1):
        self.no_tree.append((x0, z0, x1, z1))

    # =========================================================== BUILD
    def build(self):
        from . import buildings
        self.build_ground()
        self.build_gate()
        self.build_academic()
        buildings.build_library(self)
        buildings.build_exam(self)
        buildings.build_canteen(self)
        buildings.build_shop(self)
        self.build_outdoor()
        self.build_vehicles()
        self.compile()

    # ---------------------------------------------------------- ground
    def build_ground(self):
        self.quad(-320, -320, 320, 320, 0.0, (1, 1, 1), "grass", 6.0)
        # roads
        self.quad(-4, -23, 4, 100, 0.01, (1, 1, 1), "asphalt", 6.0)
        self.quad(-86, -23, 86, -17, 0.01, (1, 1, 1), "asphalt", 6.0)
        self.quad(4, 38, 12, 46, 0.01, (1, 1, 1), "asphalt", 6.0)
        self.quad(12, 30, 60, 58, 0.01, (1, 1, 1), "asphalt", 6.0)
        # markings
        for z in range(-20, 96, 6):
            self.quad(-0.1, z, 0.1, z + 3, 0.02, (0.95, 0.95, 0.9))
        for x in range(-84, 84, 6):
            self.quad(x, -20.1, x + 3, -19.9, 0.02, (0.95, 0.95, 0.9))
        for i in range(8):
            x = 16 + i * 5.5
            self.quad(x, 32, x + 0.12, 38, 0.02, WHITE)
            self.quad(x, 50, x + 0.12, 56, 0.02, WHITE)
        # pavements and forecourt paths
        for x0, z0, x1, z1 in ((-5, -26, 5, -23), (-50.5, -28, -47.5, -23), (44.5, -32, 47.5, -23),
                               (4, 7.7, 20, 10.3), (-30, 19, -4, 21), (4, -17, 6, 72), (-6, -17, -4, 72),
                               (-30, -26, 30, -23), (-65, -25, -30, -23), (30, -25, 62, -23), (-38.0, -17, -36.0, -13)):
            self.quad(x0, z0, x1, z1, 0.012, (1, 1, 1), "paving", 3.0)
            self.keep_clear(x0, z0, x1, z1)
        # playground with running track
        self.quad(-80, 2, -36, 46, 0.012, (0.85, 1.0, 0.8), "grass", 5.0)
        for x0, z0, x1, z1 in ((-80, 2, -36, 6), (-80, 42, -36, 46), (-80, 6, -76, 42), (-40, 6, -36, 42)):
            self.quad(x0, z0, x1, z1, 0.02, (1, 1, 1), "track", 3.0)
        for x0, z0, x1, z1 in ((-76, 6, -40, 6.12), (-76, 41.9, -40, 42), (-76, 6, -75.9, 42), (-40.1, 6, -40, 42),
                               (-58.1, 6, -58, 42)):
            self.quad(x0, z0, x1, z1, 0.03, WHITE)
        for gz in (8, 40):
            for gx in (-61, -55):
                self.cyl(gx, 0, gz, 0.06, 2.4, WHITE, solid=True, slices=6)
            self.box(-61, 2.4, gz - 0.05, -55, 2.5, gz + 0.05, WHITE)
        self.area("Playground", -80, 2, -36, 46)
        self.keep_clear(-82, 0, -34, 48)
        # garden
        self.area("Garden", -30, 4, -6, 34)
        self.keep_clear(-30, 4, -6, 34)
        self.cyl(-18, 0, 19, 2.6, 0.5, (0.78, 0.78, 0.76), solid=True, slices=24)
        self.cyl(-18, 0.5, 19, 2.3, 0.02, (0.35, 0.65, 0.9), slices=24)
        self.cyl(-18, 0, 19, 0.3, 1.8, (0.8, 0.8, 0.78), slices=10)
        self.cyl(-18, 1.8, 19, 0.9, 0.12, (0.8, 0.8, 0.78), slices=16)
        for i in range(24):
            a = i / 24 * 2 * math.pi
            r = 3.4 + (i % 3) * 0.7
            col = [(0.9, 0.2, 0.3), (0.95, 0.8, 0.2), (0.85, 0.4, 0.8)][i % 3]
            self.box(-18 + r * math.cos(a) - 0.3, 0, 19 + r * math.sin(a) - 0.3, -18 + r * math.cos(a) + 0.3, 0.35,
                     19 + r * math.sin(a) + 0.3, col)
        for z0, z1 in ((4, 4.6), (33.4, 34)):
            self.box(-30, 0, z0, -6, 1.0, z1, (0.2, 0.5, 0.2), solid=True)
        self.box(-30, 0, 4, -29.4, 1.0, 34, (0.2, 0.5, 0.2), solid=True)
        for bx, bz, al in ((-18, 12.5, "x"), (-18, 25.5, "x"), (-24, 19, "z"), (-11.5, 19, "z")):
            self.bench(bx, bz, al)
        self.area("Parking Area", 12, 30, 60, 58)
        self.keep_clear(4, 30, 62, 60)
        self.area("Main University Gate", -92, 60, 92, 93)
        self.area("Library Forecourt", -66, -29, -33, -17)
        self.area("Examination Hall Forecourt", 30, -33, 62, -17)
        self.area("Academic Block Forecourt", -30, -27, 30, -17)
        self.area("Canteen Courtyard", 2, -2, 20, 20)
        self.area("Tuck Shop Courtyard", -46, -17, -28, -13)
        self.keep_clear(-70, -58, 70, -14)
        self.keep_clear(18, -2, 44, 20)
        self.keep_clear(-4, -23, 4, 100)
        self.keep_clear(-86, -23, 86, -17)
        # perimeter wall
        t = 0.5
        self.wall("x", -90, 90, 76, 0, 2.6, t, [(0, 14)], (0.88, 0.80, 0.68), "brick", 2.5)
        self.wall("x", -90, 90, -80, 0, 2.6, t, (), (0.88, 0.80, 0.68), "brick", 2.5)
        self.wall("z", -80, 76, -90, 0, 2.6, t, (), (0.88, 0.80, 0.68), "brick", 2.5)
        self.wall("z", -80, 76, 90, 0, 2.6, t, (), (0.88, 0.80, 0.68), "brick", 2.5)

    def build_gate(self):
        for sx in (-1, 1):
            x0, x1 = (-8.2, -6.4) if sx < 0 else (6.4, 8.2)
            self.box(x0, 0, 75.2, x1, 4.6, 76.8, (0.88, 0.74, 0.62), "brick", 2.0, solid=True, shadow=True)
            self.box(x0 - 0.15, 4.6, 75.05, x1 + 0.15, 4.85, 76.95, (0.75, 0.7, 0.65))
            self.sph((x0 + x1) / 2, 5.1, 76.0, 0.32, (0.95, 0.85, 0.4))
        self.box(-8.2, 4.8, 75.5, 8.2, 6.7, 76.5, (0.07, 0.15, 0.38), solid=False, shadow=True)
        tw = 0.72 * 0.78 * len(C.UNIVERSITY)
        self.text(C.UNIVERSITY, -tw / 2, 5.25, 76.53, 0.78, (1.0, 0.88, 0.4), 0, 3.0)
        self.text(C.UNIVERSITY, tw / 2, 5.25, 75.47, 0.78, (1.0, 0.88, 0.4), 180, 3.0)
        # closed iron gate (opens after the student ID card has been scanned)
        g = self.double_door("x", 0.0, 76.0, 12.8, -1, "university gate", 0.0, 2.6, (0.13, 0.13, 0.17), tex=None)
        for d in (g, g.partner):
            d.locked = True
            d.kind = "gate"
        self.gate = g
        # ID card reader pedestal outside the gate (east side of the road)
        self.box(5.3, 0, 79.2, 5.9, 1.1, 79.8, (0.25, 0.27, 0.32), solid=True)
        self.box(5.25, 1.1, 79.15, 5.95, 1.25, 79.85, (0.15, 0.16, 0.2))
        self.box(5.35, 1.25, 79.3, 5.85, 1.33, 79.7, (0.1, 0.35, 0.55), emit=True)
        self.cyl(5.6, 1.3, 79.5, 0.03, 1.0, (0.3, 0.3, 0.35))
        self.sign("SCAN ID CARD", 5.6, 2.55, 79.5, 1.9, 0.4, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("SCAN ID CARD", 5.6, 2.55, 79.5, 1.9, 0.4, 180, (0.08, 0.16, 0.35), (1, 1, 1))
        self.anchors["reader"] = (5.6, 79.5)
        self.id_ok = False
        # security cabin
        self.box(6.5, 0, 69.5, 10.0, 2.8, 73.0, (0.85, 0.82, 0.74), "plaster", 2.0, solid=True, shadow=True)
        self.box(6.2, 2.8, 69.2, 10.3, 3.0, 73.3, (0.35, 0.37, 0.42))
        self.window("z", 71.2, 6.5, 1.2, 1.8, 1.0, 0.0)
        self.sign("SECURITY", 6.43, 2.35, 71.2, 1.8, 0.4, 270, (0.1, 0.35, 0.15), (1, 1, 1))
        self.box(4.4, 0, 70.4, 4.9, 0.9, 70.9, (0.9, 0.7, 0.1))
        self.area("Security Cabin", 4, 68, 11, 74)
        self.anchors["guard"] = (5.2, 72.2, 270)

    # ---------------------------------------------------- outdoor decor
    def build_outdoor(self):
        for z in range(66, -14, -16):
            for x in (-9.0, 9.0):
                self.lamp(x if x > 0 else x + 0.0, z)
        for x in range(-70, 71, 20):
            self.lamp(x + 0.0, -14.5)
        # benches / bins in forecourts
        for x, z, al in ((-12, -25.6, "x"), (12, -25.6, "x"), (-42, -24.0, "x"), (40, -24.0, "x"), (10, 11.4, "x"),
                         (8, 66, "x"), (-8, 66, "x")):
            self.bench(x, z, al)
        for x, z in ((-6.5, -25), (6.5, -25), (-52, -25), (52, -25), (19, 6.5), (-7, 40), (7, 40)):
            self.bin(x, z)
        # flag pole
        self.cyl(12, 0, -24.5, 0.07, 9.0, (0.85, 0.85, 0.85), solid=True, slices=8)
        self.box(12.07, 7.4, -24.55, 13.9, 8.8, -24.5, (1.0, 0.6, 0.15))
        self.box(12.07, 8.1, -24.55, 13.9, 8.5, -24.5, (1, 1, 1))
        self.box(12.07, 7.4, -24.55, 13.9, 7.8, -24.5, (0.1, 0.55, 0.2))
        # trees
        r = self.rnd
        placed = 0
        tries = 0
        while placed < 95 and tries < 1500:
            tries += 1
            x, z = r.uniform(-86, 86), r.uniform(-76, 72)
            if self._free(x, z, 2.5):
                self.tree(x, z, r.choice((0, 0, 1)), r.uniform(0.85, 1.25))
                self.keep_clear(x - 1.5, z - 1.5, x + 1.5, z + 1.5)
                placed += 1
        for z in range(62, -10, -12):
            for x in (-13, 13):
                if self._free(x, z, 1.0):
                    self.tree(x, z, 0, 1.0)

    def build_vehicles(self):
        r = self.rnd
        cols = [(0.8, 0.1, 0.1), (0.9, 0.9, 0.92), (0.15, 0.3, 0.7), (0.1, 0.1, 0.12), (0.8, 0.7, 0.1), (0.2, 0.55, 0.3)]
        for i in range(9):
            x = 16 + i * 5.2
            if i in (3, 6):
                continue
            c = r.choice(cols)
            self._static_vehicle("car", c, x, 36.0, 0)
            self.add_collider(x - 0.95, 36 - 2.1, x + 0.95, 36 + 2.1, 0, 1.5)
        for i in range(6):
            x = 17 + i * 6.5
            c = r.choice(cols)
            self._static_vehicle("car", c, x, 51.5, 180)
            self.add_collider(x - 0.95, 51.5 - 2.1, x + 0.95, 51.5 + 2.1, 0, 1.5)
        for i, c in enumerate(((0.95, 0.75, 0.1), (0.15, 0.35, 0.75))):
            x = 20 + i * 8
            self._static_vehicle("bus", c, x, 44.0, 0)
            self.add_collider(x - 1.4, 44 - 5.3, x + 1.4, 44 + 5.3, 0, 3.1)
        for i in range(7):
            x = 50 + (i % 2) * 0.0
            z = 40 + i * 1.6
            self._static_vehicle("bike", r.choice(cols), 57, z, 90)
        self.vehicles.append(Vehicle("bus", (0.95, 0.75, 0.1), -60, -18.5, 6.5))
        self.vehicles.append(Vehicle("car", (0.8, 0.1, 0.1), 20, -18.5, 8.0))
        self.vehicles.append(Vehicle("car", (0.9, 0.9, 0.92), 60, -21.5, -7.5))
        self.vehicles.append(Vehicle("bus", (0.15, 0.35, 0.75), 30, -21.5, -5.5))
        self.vehicles.append(Vehicle("car", (0.15, 0.3, 0.7), -30, -21.5, -9.0))

    def _static_vehicle(self, kind, color, x, z, yaw):
        fn = VEH[kind]

        def op():
            glPushMatrix()
            glTranslatef(x, 0, z)
            glRotatef(-yaw, 0, 1, 0)
            fn(color)
            glPopMatrix()
        self.ops.append(op)

    # ================================================== ACADEMIC BLOCK
    def build_academic(self):
        X0, X1, Z0, Z1 = -24.0, 24.0, -54.0, -26.0
        ZC0, ZC1 = -40.0, -36.0
        brick = (1.0, 0.93, 0.88)
        self.shadow_ops.append(lambda: gfx.shadow_box(X0, 0, Z0, X1, 9.0, Z1))
        # floors, slabs and roof
        self.floor(X0, Z0, X1, Z1, "tile", (1, 1, 1), 0.03, 2.0)
        self.slab(X0, Z0, X1, ZC1, 4.0)
        self.slab(X0, ZC1, -8, Z1, 4.0)
        self.slab(8, ZC1, X1, Z1, 4.0)
        self.box(X0, 8.0, Z0, X1, 8.35, Z1, (0.72, 0.72, 0.7), "concrete", 3.0)
        for a, b, c_, d in ((X0, Z0, X1, Z0 + 0.3), (X0, Z1 - 0.3, X1, Z1), (X0, Z0, X0 + 0.3, Z1), (X1 - 0.3, Z0, X1, Z1)):
            self.box(a, 8.35, b, c_, 9.0, d, (0.85, 0.5, 0.38), "brick", 2.0)
        # exterior walls
        self.wall("x", X0, X1, Z0, 0, 8.0, 0.4, (), brick, "brick", 2.5)
        self.wall("z", Z0, Z1, X0, 0, 8.0, 0.4, (), brick, "brick", 2.5)
        self.wall("z", Z0, Z1, X1, 0, 8.0, 0.4, (), brick, "brick", 2.5)
        self.wall("x", X0, X1, Z1, 0, 8.0, 0.4, [(0, 3.6, 3.2)], brick, "brick", 2.5)
        # interior walls ground floor
        self.wall("x", X0, X1, ZC0, 0, 3.7, 0.25, [(-16, 1.4, 2.4), (0, 1.4, 2.4), (16, 1.4, 2.4)])
        self.wall("x", X0, -8, ZC1, 0, 3.7, 0.25, [(-16, 1.4, 2.4)])
        self.wall("x", 8, X1, ZC1, 0, 3.7, 0.25, [(16, 1.4, 2.4)])
        for xw in (-8, 8):
            self.wall("z", Z0, ZC0, xw, 0, 3.7, 0.25)
            self.wall("z", ZC1, Z1, xw, 0, 8.0, 0.25)
        # interior walls first floor
        self.wall("x", X0, X1, ZC0, 4.0, 8.0, 0.25, [(-16, 1.4, 2.4), (0, 1.4, 2.4), (16, 1.4, 2.4)])
        self.wall("x", X0, -8, ZC1, 4.0, 8.0, 0.25, [(-16, 1.4, 2.4)])
        self.wall("x", 8, X1, ZC1, 4.0, 8.0, 0.25, [(16, 1.4, 2.4)])
        for xw in (-8, 8):
            self.wall("z", Z0, ZC0, xw, 4.0, 8.0, 0.25)
        # windows on the exterior
        for xc in (-20, -16, -12, 12, 16, 20):
            for y in (1.2, 5.2):
                self.window("x", xc, Z1, y, 1.8, 1.4)
        for xc in (-3.0, 3.0):
            self.window("x", xc, Z1, 5.0, 2.2, 2.4)
        for xc in (-20, -12, -4, 4, 12, 20):
            for y in (1.2, 5.2):
                self.window("x", xc, Z0, y, 1.8, 1.5)
        for zc in (-48, -30):
            for y in (1.2, 5.2):
                self.window("z", zc, X0, y, 1.6, 1.4)
                self.window("z", zc, X1, y, 1.6, 1.4)
        # entrance portico and sign
        self.box(-4.5, 3.5, Z1 - 3.0, 4.5, 3.7, Z1, (0.85, 0.85, 0.82), "concrete", 3.0, shadow=True)
        for px in (-4.2, 4.2):
            self.box(px - 0.2, 0, Z1 - 2.9, px + 0.2, 3.5, Z1 - 2.5, (0.9, 0.88, 0.8), solid=True)
        self.sign("ACADEMIC BLOCK", 0, 3.95, Z1 - 0.05, 6.4, 0.55, 0, (0.08, 0.16, 0.35), (1, 0.9, 0.5))
        self.text("ACADEMIC BLOCK", -6.0, 8.55, Z1 + 0.17, 0.4, (0.95, 0.9, 0.7), 0, 2.5)
        # doors
        self.double_door("x", 0, Z1, 3.6, -1, "main entrance door", 0.0, 3.0)
        for xc, lab in ((-16, "Computer Graphics classroom door"), (0, "classroom 102 door"), (16, "Admin office door")):
            d = self.add_door("x", xc - 0.7, ZC0, 1.4, -1, lab, 0.0, 2.4)
            if xc == -16:
                d.kind = "cg"
                self.cg_door = d
        self.add_door("x", -16 - 0.7, ZC1, 1.4, 1, "faculty room door", 0.0, 2.4)
        self.add_door("x", 16 - 0.7, ZC1, 1.4, 1, "computer lab door", 0.0, 2.4)
        for xc, lab in ((-16, "room 201 door"), (0, "room 202 door"), (16, "room 203 door")):
            self.add_door("x", xc - 0.7, ZC0, 1.4, -1, lab, 4.0, 2.4)
        self.add_door("x", -16 - 0.7, ZC1, 1.4, 1, "room 204 door", 4.0, 2.4)
        self.add_door("x", 16 - 0.7, ZC1, 1.4, 1, "room 205 door", 4.0, 2.4)
        # rooms for location indicator
        self.room("Computer Graphics Classroom", "cg", "academic", -24, -54, -8, -40)
        self.room("Classroom 102", "c102", "academic", -8, -54, 8, -40)
        self.room("Administrative Office", "admin", "academic", 8, -54, 24, -40)
        self.room("Ground Floor Corridor", "corr1", "academic", -24, -40, 24, -36)
        self.room("Faculty Room", "faculty", "academic", -24, -36, -8, -26)
        self.room("Main Lobby", "lobby", "academic", -8, -36, 8, -26, 0, 8)
        self.room("Computer Laboratory", "lab", "academic", 8, -36, 24, -26)
        self.room("Classroom 201", "c201", "academic", -24, -54, -8, -40, 4, 8)
        self.room("Classroom 202", "c202", "academic", -8, -54, 8, -40, 4, 8)
        self.room("Classroom 203", "c203", "academic", 8, -54, 24, -40, 4, 8)
        self.room("First Floor Corridor", "corr2", "academic", -24, -40, 24, -36, 4, 8)
        self.room("Classroom 204", "c204", "academic", -24, -36, -8, -26, 4, 8)
        self.room("Classroom 205", "c205", "academic", 8, -36, 24, -26, 4, 8)
        # stairs (solid wedge of steps) in the lobby, climbing north
        sx0, sx1, zs, ze, n = 5.0, 8.0, -27.5, -36.0, 20
        run = (zs - ze) / n
        for i in range(n):
            za = zs - i * run
            self.box(sx0, 0, za - run, sx1, (i + 1) * 0.2, za, (0.8, 0.8, 0.78), "concrete", 2.0)
        self.surfaces.append(dict(kind="ramp", x0=sx0, z0=ze, x1=sx1, z1=zs, zs=zs, ze=ze, ys=0.0, ye=4.0))
        self.add_collider(4.9, ze, 5.0, zs, 0, 5.5)
        self.box(4.9, 1.0, ze, 5.0, 1.1, zs, (0.3, 0.3, 0.33))          # handrail (visual, ground level side)
        self.box(4.9, 0.0, ze, 5.0, 0.05, zs, (0.3, 0.3, 0.33))
        # atrium railing along the first floor corridor edge
        self.box(-8, 4.0, ZC1 - 0.03, 4.9, 4.08, ZC1 + 0.03, (0.3, 0.3, 0.33))
        self.box(-8, 5.05, ZC1 - 0.04, 4.9, 5.12, ZC1 + 0.04, (0.3, 0.3, 0.33))
        for xr in [-8 + i * 0.8 for i in range(17)]:
            self.box(xr - 0.02, 4.0, ZC1 - 0.02, xr + 0.02, 5.1, ZC1 + 0.02, (0.3, 0.3, 0.33))
        self.add_collider(-8, ZC1 - 0.1, 4.9, ZC1 + 0.1, 4.0, 5.3)
        # ground floor fittings
        self._corridor()
        self._lobby()
        self.by = 0.0
        self.classroom(-24, -8, -54, "cg", "Computer Graphics", interactive=True)
        self.classroom(-8, 8, -54, "c102", "Classroom 102")
        self._office(8, 24, -54, -40, "admin", "ADMINISTRATIVE OFFICE")
        self._office(-24, -8, -36, -26, "faculty", "FACULTY ROOM", south=True)
        self._lab(8, 24, -36, -26)
        self.by = 4.0
        self.classroom(-24, -8, -54, "c201", "Classroom 201", seats=False)
        self.classroom(-8, 8, -54, "c202", "Classroom 202", seats=False)
        self.classroom(8, 24, -54, "c203", "Classroom 203", seats=False)
        self.by = 0.0
        # sign plates on the corridor side of ground-floor doors
        self.sign("COMPUTER GRAPHICS CLASS", -16, 2.95, ZC0 + 0.17, 3.0, 0.42, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("CLASSROOM 102", 0, 2.95, ZC0 + 0.17, 2.2, 0.36, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("ADMIN OFFICE", 16, 2.95, ZC0 + 0.17, 2.2, 0.36, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("FACULTY ROOM", -16, 2.95, ZC1 - 0.17, 2.2, 0.36, 180, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("COMPUTER LAB", 16, 2.95, ZC1 - 0.17, 2.2, 0.36, 180, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("ROOM 201", -16, 6.95, ZC0 + 0.17, 1.6, 0.34, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("ROOM 202", 0, 6.95, ZC0 + 0.17, 1.6, 0.34, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.sign("ROOM 203", 16, 6.95, ZC0 + 0.17, 1.6, 0.34, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.anchors["spawn_door"] = (0, Z1)

    def _corridor(self):
        self.tube_row("academic", "corr1", [-18, -6, 6, 18], [-38], 3.62, 1.3)
        self.tube_row("academic", "corr2", [-18, -6, 6, 18], [-38], 7.62, 1.3)
        self.plant(-22.5, -36.8)
        self.plant(22.5, -36.8)
        self.floor(-24, -40, 24, -36, "tile", (0.9, 0.9, 1.0), 0.04, 2.0)

    def _lobby(self):
        self.tube_row("academic", "lobby", [-4, 4], [-32, -29], 3.62, 1.3)
        self.tube_row("academic", "lobby", [-4, 4], [-32], 7.62, 1.3)
        self.floor(-8, -36, 8, -26, "paving", (1, 0.97, 0.95), 0.04, 3.0)
        self.box(-1.5, 0, -33.4, 1.5, 1.05, -32.6, (0.55, 0.38, 0.22), "wood", 1.0, solid=True)
        self.sign("RECEPTION", 0, 1.9, -33.45, 2.4, 0.4, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        self.plant(-7, -27.0, 1.3)
        self.plant(-7, -35, 1.3)
        self.sign("WELCOME TO " + C.UNIVERSITY, -7.82, 2.5, -31, 3.6, 0.5, 90, (0.07, 0.16, 0.38), (1, 0.88, 0.4))
        self.bench(-3.5, -27.2, "x")
        self.box(-7.9, 0.9, -28.4, -7.75, 2.0, -26.6, (0.35, 0.22, 0.12))

    # ----------------------------------------------------- classrooms
    def classroom(self, x0, x1, zw, key, title, seats=True, interactive=False):
        """North-band classroom; zw = centre line of the exterior north wall (front wall)."""
        cx = (x0 + x1) / 2
        zf = zw + 0.2
        # board and frame
        self.box(cx - 5.1, 0.92, zf, cx + 5.1, 3.28, zf + 0.04, (0.55, 0.38, 0.22))
        self.box(cx - 5, 1.0, zf + 0.04, cx + 5, 3.2, zf + 0.07, GREEN_BOARD)
        self.box(cx - 5, 0.95, zf, cx + 5, 1.0, zf + 0.28, WOOD)
        if interactive:
            self.sign("COMPUTER GRAPHICS CLASS", cx, 3.72, zf + 0.04, 5.0, 0.42, 0, (0.08, 0.16, 0.35), (1, 1, 1))
            self.anchors["board"] = (cx - 5, 1.0, zf + 0.075, 10.0, 2.2)
            self.anchors["teacher_home"] = (cx - 2.5, zf + 1.7)
            self.anchors["class_cx"] = cx
            self.anchors["class_zf"] = zf
        else:
            self.sign(title.upper(), cx, 3.72, zf + 0.04, 3.4, 0.4, 0, (0.08, 0.16, 0.35), (1, 1, 1))
        # teacher desk + chair (north east corner)
        tx, tz = cx + 5.7, zf + 1.4
        self.desk(tx, tz, 1.6, 0.7)
        self.chair(tx, tz - 0.9, 180, (0.3, 0.3, 0.35))
        self.computer(tx - 0.4, tz, 0.75, 180)
        self.notebook(tx + 0.4, tz)
        # lights, fans, switch
        self.tube_row("academic", key, [cx - 5, cx, cx + 5], [zf + 3.5, zf + 8.5], 3.62, 1.3)
        for fx in (cx - 4, cx + 4):
            for fz in (zf + 5.2, zf + 9.8):
                self.fan("academic", fx, 3.4, fz)
        self.switch(key, cx + 1.4, -40.14, 180)
        # clock and notice board on side walls
        self.clock(x0 + 0.13, 2.8, zf + 6.0, 90)
        self.box(x1 - 0.15, 1.2, zf + 2.0, x1 - 0.1, 2.4, zf + 5.0, (0.7, 0.55, 0.35))
        for i in range(4):
            self.box(x1 - 0.1, 1.4 + (i % 2) * 0.5, zf + 2.3 + i * 0.65, x1 - 0.08, 1.8 + (i % 2) * 0.5, zf + 2.7 + i * 0.65,
                     [(1, 1, 0.6), (0.7, 0.9, 1), (1, 0.8, 0.8), (0.8, 1, 0.8)][i])
        self.plant(x0 + 0.7, zf + 1.0)
        if not seats:
            for i in range(3):
                self.desk(cx - 3 + i * 3, zf + 6.0, 1.3, 0.6)
                self.chair(cx - 3 + i * 3, zf + 6.72, 0)
            return
        cols = [cx + o for o in (-5.6, -4.0, -2.4, 2.4, 4.0, 5.6)]
        rows = [zf + 4.6 + 2.0 * i for i in range(4)]
        comp = {(0, 3), (2, 3), (3, 3), (5, 3), (1, 1), (4, 1), (2, 2)} if interactive else {(1, 3), (4, 3)}
        r = self.rnd
        for ri, zd in enumerate(rows):
            for ci, xc in enumerate(cols):
                if interactive and ri == 3 and ci >= 3:
                    continue            # replaced by the long five-seat friends' desk below
                self.desk(xc, zd)
                self.chair(xc, zd + 0.72, 0, (0.30, 0.45, 0.70) if (ci + ri) % 2 else (0.7, 0.4, 0.2))
                self.seat("class" if interactive else "generic", "academic", key, xc, zd + 0.72, 0, (xc, zd), title)
                if (ci, ri) in comp:
                    self.computer(xc, zd - 0.05, 0.75, 0)
                else:
                    self.notebook(xc - 0.25, zd, r.choice([(0.2, 0.3, 0.7), (0.7, 0.2, 0.2), (0.2, 0.55, 0.3)]))
                    self.box(xc + 0.15, 0.75, zd - 0.12, xc + 0.45, 0.8, zd + 0.1, r.choice([(0.8, 0.7, 0.2), (0.3, 0.3, 0.6)]))
                if r.random() < 0.5:
                    self.backpack(xc + 0.55, zd + 0.85, r.choice([(0.8, 0.2, 0.2), (0.2, 0.3, 0.7), (0.15, 0.15, 0.17)]))

        if interactive:
            # one long desk for five students: four friends and the player's own seat (middle)
            zd = rows[3]
            xs = [cx + 2.3 + 1.2 * i for i in range(5)]
            self.desk(cx + 4.6, zd, 6.2, 0.6)
            order = [C.GROUP_FRIENDS[0], C.GROUP_FRIENDS[1], None, C.GROUP_FRIENDS[2], C.GROUP_FRIENDS[3]]
            for xc, nm in zip(xs, order):
                self.chair(xc, zd + 0.72, 0, (0.85, 0.35, 0.45) if nm is None else (0.30, 0.45, 0.70))
                st = self.seat("class", "academic", key, xc, zd + 0.72, 0, (xc, zd), title)
                if nm:
                    st["fixed"] = nm
                else:
                    st["mine"] = True
                self.notebook(xc - 0.25, zd, (0.2, 0.3, 0.7) if nm else (0.9, 0.5, 0.2))
                self.box(xc + 0.15, 0.75, zd - 0.12, xc + 0.45, 0.8, zd + 0.1, (0.3, 0.3, 0.6))

    # ----------------------------------------------- offices and lab
    def _office(self, x0, x1, za, zb, key, title, south=False):
        zc = (za + zb) / 2
        cx = (x0 + x1) / 2
        self.tube_row("academic", key, [cx - 4, cx, cx + 4], [zc], 3.62, 1.3)
        self.fan("academic", cx - 3, 3.4, zc)
        self.fan("academic", cx + 3, 3.4, zc)
        dz = zc + (1.5 if not south else -1.5)
        for i in range(3):
            dx = x0 + 3.2 + i * 4.2
            self.desk(dx, dz, 1.6, 0.8)
            self.computer(dx, dz, 0.75, 180 if not south else 0)
            self.chair(dx, dz + (0.95 if not south else -0.95), 0 if not south else 180, (0.25, 0.25, 0.3))
        self.cabinet(x0 + 0.5, za + 0.4 if not south else zb - 1.2, x0 + 2.2, za + 1.0 if not south else zb - 0.5)
        self.cabinet(x1 - 2.2, za + 0.4 if not south else zb - 1.2, x1 - 0.5, za + 1.0 if not south else zb - 0.5)
        self.plant(x1 - 0.7, zc)
        self.sign(title, cx, 3.1, (za + 0.35) if not south else (zb - 0.35), 4.0, 0.4, 0 if not south else 180)

    def _lab(self, x0, x1, za, zb):
        cx = (x0 + x1) / 2
        self.tube_row("academic", "lab", [cx - 5, cx, cx + 5], [-33, -29], 3.62, 1.3)
        self.fan("academic", cx - 4, 3.4, -31)
        self.fan("academic", cx + 4, 3.4, -31)
        for row, z in enumerate((-34.0, -30.0)):
            for i in range(6):
                x = x0 + 1.6 + i * 2.5
                self.table(x, z, 2.0, 0.8, 0.75, "wood")
                self.computer(x - 0.3, z, 0.75, 0)
                self.chair(x, z + 0.85, 0, (0.25, 0.25, 0.3))
        self.sign("COMPUTER LABORATORY", cx, 3.1, zb - 0.35, 5.0, 0.4, 180)

    # ---------------------------------------------------------- compile
    def compile(self):
        def build(ops):
            lid = glGenLists(1)
            glNewList(lid, GL_COMPILE)
            for op in ops:
                op()
            glEndList()
            return lid
        self.lists = dict(opaque=build(self.ops), glass=build(self.glass_ops), emit=build(self.emit_ops),
                          shadow=build(self.shadow_ops))

    # ------------------------------------------------------------ update
    def update(self, dt):
        for d in self.doors:
            d.update(dt)
        for v in self.vehicles:
            v.update(dt)
        self.fan_angle = (self.fan_angle + 420 * dt) % 360

    # -------------------------------------------------------------- draw
    def draw_static(self):
        glCallList(self.lists["opaque"])
        glDisable(GL_LIGHTING)
        glCallList(self.lists["emit"])
        glEnable(GL_LIGHTING)

    def draw_shadows(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_STENCIL_TEST)
        glStencilFunc(GL_EQUAL, 0, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_INCR)
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(-2.0, -2.0)
        glDepthMask(GL_FALSE)
        glColor4f(0.0, 0.0, 0.0, 0.30)
        glPushMatrix()
        glMultMatrixf(gfx.shadow_matrix(C.SUN_DIR, C.SHADOW_Y))
        glCallList(self.lists["shadow"])
        glPopMatrix()
        glDepthMask(GL_TRUE)
        glDisable(GL_POLYGON_OFFSET_FILL)
        glDisable(GL_STENCIL_TEST)
        glEnable(GL_LIGHTING)

    def draw_glass(self):
        glDepthMask(GL_FALSE)
        glCallList(self.lists["glass"])
        glDepthMask(GL_TRUE)

    def draw_dynamic(self, zone, cam):
        cx0, cz0 = cam
        for d in self.doors:
            dx, dz = d.center()
            if (dx - cx0) ** 2 + (dz - cz0) ** 2 < 32 ** 2:
                d.draw()
        for v in self.vehicles:
            if abs(v.x - cx0) < 120:
                v.draw()
        glDisable(GL_LIGHTING)
        gfx.cube(5.6, 1.4, 79.5, 0.14, 0.14, 0.14, (0.2, 1.0, 0.3) if self.id_ok else (1.0, 0.2, 0.15))
        glEnable(GL_LIGHTING)
        # tube lights (switchable) and ceiling fans near the player
        glDisable(GL_LIGHTING)
        for t in self.tubes:
            if t["zone"] != zone or (t["x"] - cx0) ** 2 + (t["z"] - cz0) ** 2 > 20 ** 2:
                continue
            on = self.light_on.get(t["key"], True)
            c = (1.0, 1.0, 0.92) if on else (0.45, 0.45, 0.45)
            gfx.cube(t["x"], t["y"] + 0.035, t["z"], t["len"], 0.07, 0.12, c)
        glEnable(GL_LIGHTING)
        for f in self.fans:
            if f["zone"] != zone or (f["x"] - cx0) ** 2 + (f["z"] - cz0) ** 2 > 14 ** 2:
                continue
            glPushMatrix()
            glTranslatef(f["x"], f["y"], f["z"])
            glRotatef(self.fan_angle, 0, 1, 0)
            gfx.cube(0, 0, 0, 0.14, 0.06, 0.14, DARK)
            for a in (0, 120, 240):
                glPushMatrix()
                glRotatef(a, 0, 1, 0)
                gfx.cube(0.36, 0, 0, 0.6, 0.02, 0.14, (0.9, 0.9, 0.88))
                glPopMatrix()
            glPopMatrix()
'''

# ======================================================================
# SECTION: buildings
# ======================================================================
_SOURCES['buildings'] = r'''"""Library, examination hall and canteen geometry (called from World.build)."""
import random

from OpenGL.GL import *

from . import config as C
from . import food, gfx

WALL_IN = (0.95, 0.93, 0.86)
LEVELS = [0.30, 0.80, 1.30, 1.80]          # shelf board heights
BOOK_COLORS = [(0.7, 0.15, 0.15), (0.15, 0.3, 0.65), (0.2, 0.5, 0.25), (0.8, 0.65, 0.15), (0.5, 0.2, 0.55),
               (0.12, 0.45, 0.5), (0.8, 0.4, 0.1), (0.35, 0.25, 0.18), (0.85, 0.85, 0.8), (0.2, 0.2, 0.3)]


# ------------------------------------------------------------------ library
def _bookrow(w, xa, xb, y, zf, side, rnd, skip):
    """Thousands of visible book spines: one quad for the spine and one for the top of each book."""
    items = []
    x = xa
    while x < xb - 0.06:
        bw = rnd.uniform(0.025, 0.065)
        if not any(s0 <= x <= s1 for s0, s1 in skip) and rnd.random() > 0.04:
            items.append((x, x + bw, rnd.uniform(0.27, 0.43), rnd.choice(BOOK_COLORS)))
        x += bw + 0.004
    D = 0.22

    def draw():
        glBegin(GL_QUADS)
        for x0, x1, h, col in items:
            glColor3f(col[0] * 0.9, col[1] * 0.9, col[2] * 0.9)
            glNormal3f(0, 0, side)
            glVertex3f(x0, y, zf + side * D)
            glVertex3f(x1, y, zf + side * D)
            glVertex3f(x1, y + h, zf + side * D)
            glVertex3f(x0, y + h, zf + side * D)
            glColor3f(0.9, 0.88, 0.8)
            glNormal3f(0, 1, 0)
            glVertex3f(x0, y + h, zf + side * D)
            glVertex3f(x1, y + h, zf + side * D)
            glVertex3f(x1, y + h, zf)
            glVertex3f(x0, y + h, zf)
        glEnd()
    w.ops.append(draw)


def _shelf_unit(w, x0, x1, z0, z1, faces, rnd, skip=None):
    """faces: list of (z_face, side). Body box with boards and rows of books on each face."""
    w.box(x0, 0, z0, x1, 2.4, z1, (0.50, 0.33, 0.18), "wood", 1.5)
    w.add_collider(x0, z0 - 0.3, x1, z1 + 0.3, 0, 2.4)
    for zf, side in faces:
        for ly in LEVELS:
            w.box(x0, ly - 0.03, min(zf, zf + side * 0.26), x1, ly, max(zf, zf + side * 0.26), (0.55, 0.36, 0.2))
            sk = skip if (skip and abs(ly - LEVELS[2]) < 0.01) else []
            _bookrow(w, x0 + 0.05, x1 - 0.05, ly, zf, side, rnd, sk)


def build_library(w):
    X0, X1, Z0, Z1 = -62.0, -36.0, -50.0, -28.0
    H = 4.5
    rnd = random.Random(8)
    w.keep_clear(X0 - 2, Z0 - 2, X1 + 2, Z1 + 2)
    w.shadow_ops.append(lambda: gfx.shadow_box(X0, 0, Z0, X1, 5.0, Z1))
    w.floor(X0, Z0, X1, Z1, "carpet", (1, 1, 1), 0.03, 2.0)
    w.box(X0, H, Z0, X1, H + 0.3, Z1, (0.7, 0.7, 0.68), "concrete", 3.0)
    col = (0.96, 0.88, 0.76)
    w.wall("x", X0, X1, Z0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X1, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("x", X0, X1, Z1, 0, H, 0.4, [(-49, 3.0, 3.0)], col, "brick", 2.5)
    for xc in (-56, -48, -40):
        w.window("x", xc, Z0, 1.9, 1.8, 1.5)
    for zc in (-45, -33):
        w.window("z", zc, X0, 1.9, 1.8, 1.5)
        w.window("z", zc, X1, 1.9, 1.8, 1.5)
    for xc in (-58, -54, -43, -39):
        w.window("x", xc, Z1, 1.6, 1.4, 1.5)
    w.double_door("x", -49, Z1, 3.0, -1, "library door", 0.0, 2.8)
    w.sign("UNIVERSITY LIBRARY", -49, 3.85, Z1 + 0.25, 5.2, 0.6, 0, (0.28, 0.12, 0.08), (1.0, 0.9, 0.55))
    w.room("University Library", "library", "library", X0, Z0, X1, Z1, 0, H)
    # lights / fans / switch
    w.tube_row("library", "library", [-58, -52, -46, -40], [-47.5, -44.25, -40.75, -34.0, -30.0], 4.38, 1.4)
    for fx in (-56, -48, -40):
        w.fan("library", fx, 4.15, -33.0)
    w.switch("library", -47.0, Z1 - 0.2, 0)
    # shelves
    skip = [(-53.3, -50.6)]
    _shelf_unit(w, -60, -44, -49.8, -49.2, [(-49.2, 1)], rnd)
    _shelf_unit(w, -60, -44, -46.4, -45.6, [(-46.4, -1), (-45.6, 1)], rnd, skip)
    _shelf_unit(w, -60, -44, -42.9, -42.1, [(-42.9, -1), (-42.1, 1)], rnd, skip)
    _shelf_unit(w, -60, -44, -39.4, -38.6, [(-39.4, -1), (-38.6, 1)], rnd)
    # slots for the eight interactive "face-out" books (cover visible)
    slots = []
    for i, bx in enumerate((-52.8, -52.25, -51.7, -51.15)):
        slots.append((bx, LEVELS[2], -45.6 + 0.04, 1))
        slots.append((bx, LEVELS[2], -42.9 - 0.04, -1))
    w.anchors["book_slots"] = slots
    w.sign("NEW ARRIVALS", -52.0, 2.12, -45.6 + 0.3, 3.0, 0.3, 0, (0.15, 0.4, 0.2), (1, 1, 1))
    w.sign("NEW ARRIVALS", -52.0, 2.12, -42.9 - 0.3, 3.0, 0.3, 180, (0.15, 0.4, 0.2), (1, 1, 1))
    for yy, tt in ((2.05, "COMPUTER SCIENCE"),):
        w.text(tt, -58, yy + 0.12, -49.2 + 0.28, 0.2, (1, 1, 0.8), 0, 2.0)
    # reading tables and chairs
    for tx in (-44.5, -39.0):
        w.table(tx, -34.5, 3.0, 1.2, 0.75, "wood")
        for k in (-1.0, 0.0, 1.0):
            w.chair(tx + k, -33.55, 0, (0.25, 0.4, 0.6))
            w.seat("library", "library", "library", tx + k, -33.55, 0, (tx, -34.5), "Reading table")
            w.chair(tx + k, -35.45, 180, (0.25, 0.4, 0.6))
            w.seat("library", "library", "library", tx + k, -35.45, 180, (tx, -34.5), "Reading table")
        w.box(tx - 0.2, 0.75, -34.6, tx + 0.2, 0.9, -34.4, (0.9, 0.8, 0.3))  # table lamp base
        w.box(tx - 0.03, 0.9, -34.53, tx + 0.03, 1.2, -34.47, (0.3, 0.3, 0.3))
        w.box(tx - 0.2, 1.2, -34.6, tx + 0.2, 1.3, -34.4, (0.2, 0.55, 0.3))
    # issue desk + return counter + librarian computer
    w.box(-58.5, 0, -33.3, -55.0, 1.05, -32.3, (0.55, 0.36, 0.2), "wood", 1.0, solid=True)
    w.box(-54.4, 0, -33.3, -51.4, 1.05, -32.3, (0.45, 0.30, 0.18), "wood", 1.0, solid=True)
    w.computer(-57.2, -32.9, 1.05, 180)
    w.box(-53.4, 1.05, -33.0, -52.4, 1.1, -32.6, (0.8, 0.2, 0.2))  # return tray
    for sx, lab in ((-56.75, "ISSUE DESK"), (-52.9, "BOOK RETURN")):
        w.box(sx - 1.3, 2.7, -32.84, sx - 1.25, 4.5, -32.8, (0.3, 0.3, 0.3))
        w.box(sx + 1.25, 2.7, -32.84, sx + 1.3, 4.5, -32.8, (0.3, 0.3, 0.3))
        w.sign(lab, sx, 2.9, -32.8, 2.5, 0.4, 0, (0.4, 0.12, 0.1), (1, 1, 1))
        w.sign(lab, sx, 2.9, -32.8, 2.5, 0.4, 180, (0.4, 0.12, 0.1), (1, 1, 1))
    w.table(-37.8, -30.0, 0.9, 2.2, 0.75, "wood")
    w.computer(-37.8, -30.6, 0.75, 0)
    w.computer(-37.8, -29.4, 0.75, 0)
    w.chair(-38.8, -30.6, 270, (0.2, 0.2, 0.25))
    w.sign("LIBRARY - SILENCE PLEASE", -36.3, 2.7, -42.0, 3.4, 0.45, 270, (0.08, 0.16, 0.35), (1, 1, 1))
    w.sign("Issue limit: 3 books   Timing: 9 AM - 5 PM", -36.3, 2.1, -42.0, 4.4, 0.34, 270, (0.15, 0.3, 0.5), (1, 1, 1))
    w.plant(-61.0, -28.9, 1.3)
    w.plant(-37.0, -28.9, 1.3)
    w.plant(-61.0, -37.5, 1.2)
    w.anchors["issue_pt"] = (-56.75, -31.4)
    w.anchors["return_pt"] = (-52.9, -31.4)
    w.anchors["librarian"] = (-56.75, -34.15, 180)


# ------------------------------------------------------------ exam hall
def build_exam(w):
    X0, X1, Z0, Z1 = 34.0, 58.0, -50.0, -32.0
    H = 4.4
    w.keep_clear(X0 - 2, Z0 - 2, X1 + 2, Z1 + 2)
    w.shadow_ops.append(lambda: gfx.shadow_box(X0, 0, Z0, X1, 4.8, Z1))
    w.floor(X0, Z0, X1, Z1, "tile", (0.95, 0.95, 1.0), 0.03, 2.0)
    w.box(X0, H, Z0, X1, H + 0.3, Z1, (0.7, 0.7, 0.68), "concrete", 3.0)
    col = (0.92, 0.90, 0.95)
    w.wall("x", X0, X1, Z0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X1, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("x", X0, X1, Z1, 0, H, 0.4, [(46, 3.2, 3.0)], col, "brick", 2.5)
    for xc in (38, 54):
        w.window("x", xc, Z1, 1.7, 1.8, 1.5)
        w.window("x", xc, Z0, 1.7, 1.8, 1.5)
    for zc in (-45, -37):
        w.window("z", zc, X0, 1.7, 1.8, 1.5)
        w.window("z", zc, X1, 1.7, 1.8, 1.5)
    w.double_door("x", 46, Z1, 3.2, -1, "examination hall door", 0.0, 2.8)
    w.sign("EXAMINATION HALL", 46, 3.75, Z1 + 0.25, 5.2, 0.6, 0, (0.28, 0.08, 0.12), (1.0, 0.9, 0.55))
    w.sign("EXAMINATION HALL", 46, 3.55, Z0 + 0.22, 4.6, 0.5, 0, (0.28, 0.08, 0.12), (1.0, 0.9, 0.55))
    w.room("Examination Hall", "exam", "exam", X0, Z0, X1, Z1, 0, H)
    w.tube_row("exam", "exam", [38, 44, 50, 55], [-46, -42, -38, -34.5], 4.28, 1.4)
    for fx in (39, 47, 55):
        for fz in (-43, -37):
            w.fan("exam", fx, 4.05, fz)
    w.switch("exam", 43.0, Z1 - 0.2, 0)
    # invigilator desk and chair
    w.table(46.5, -48.8, 2.0, 0.8, 0.78, "wood")
    w.chair(48.4, -48.5, 270, (0.3, 0.3, 0.35))
    w.clock(46.5, 3.0, Z0 + 0.22, 0)
    # instruction board
    w.box(37.4, 1.2, Z0 + 0.2, 41.8, 3.4, Z0 + 0.26, (0.95, 0.95, 0.9))
    w.text("INSTRUCTIONS", 38.2, 3.0, Z0 + 0.275, 0.2, (0.7, 0.1, 0.1), 0, 2.5)
    for i, ln in enumerate(("1. Switch off mobile phones", "2. No talking during exam", "3. Write name and roll no.",
                            "4. Raise hand to call invigilator", "5. Hand over paper to invigilator")):
        w.text(ln, 37.6, 2.55 - i * 0.28, Z0 + 0.275, 0.13, (0.1, 0.1, 0.15), 0, 1.6)
    w.box(51.4, 1.2, Z0 + 0.2, 55.6, 3.4, Z0 + 0.26, (0.75, 0.55, 0.3))
    w.text("EXAM NOTICE", 52.2, 3.0, Z0 + 0.275, 0.2, (1, 1, 1), 0, 2.5)
    for i, ln in enumerate(("Computer Graphics (CS-304)", "Duration: 20 minutes", "Maximum marks: 30", "No calculators allowed")):
        w.text(ln, 51.6, 2.55 - i * 0.3, Z0 + 0.275, 0.14, (1, 1, 0.9), 0, 1.6)
    # exam desks
    cols = [37.2 + 3.4 * i for i in range(6)]
    rows = [-45.5 + 2.1 * r for r in range(5)]
    for zd in rows:
        for xc in cols:
            w.desk(xc, zd, 1.2, 0.55)
            w.chair(xc, zd + 0.72, 0, (0.35, 0.35, 0.4))
            w.seat("exam", "exam", "exam", xc, zd + 0.72, 0, (xc, zd), "Exam desk")
    w.plant(X0 + 0.7, Z1 - 0.7, 1.3)
    w.plant(X1 - 0.7, Z1 - 0.7, 1.3)
    w.anchors["exam"] = dict(cols=cols, rows=rows, stack=(46.5, -47.75), front_z=-47.3, desk=(46.5, -48.8),
                             back_z=-34.6, start=(44.0, -47.3))


# --------------------------------------------------------------- canteen
def build_canteen(w):
    X0, X1, Z0, Z1 = 20.0, 42.0, 0.0, 18.0
    H = 4.0
    rnd = random.Random(14)
    w.keep_clear(X0 - 2, Z0 - 2, X1 + 2, Z1 + 2)
    w.shadow_ops.append(lambda: gfx.shadow_box(X0, 0, Z0, X1, 4.4, Z1))
    w.floor(X0, Z0, X1, Z1, "tile", (1.0, 0.95, 0.88), 0.03, 2.0)
    w.box(X0, H, Z0, X1, H + 0.3, Z1, (0.7, 0.7, 0.68), "concrete", 3.0)
    col = (1.0, 0.86, 0.66)
    w.wall("x", X0, X1, Z0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("x", X0, X1, Z1, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X1, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X0, 0, H, 0.4, [(9, 2.6, 2.8)], col, "brick", 2.5)
    for xc in (24, 29, 36):
        w.window("x", xc, Z0, 1.7, 1.8, 1.5)
        w.window("x", xc, Z1, 1.7, 1.8, 1.5)
    for zc in (3.5, 15.0):
        w.window("z", zc, X0, 1.7, 1.8, 1.5)
    w.double_door("z", 9, X0, 2.6, 1, "canteen door", 0.0, 2.8)
    w.sign("CANTEEN", X0 - 0.25, 3.45, 9, 3.4, 0.6, 270, (0.55, 0.2, 0.08), (1.0, 0.95, 0.7))
    w.room("University Canteen", "canteen", "canteen", X0, Z0, X1, Z1, 0, H)
    w.tube_row("canteen", "canteen", [24, 29], [3.5, 9, 14.5], 3.88, 1.4)
    w.tube_row("canteen", "canteen", [36], [4, 9, 14], 3.88, 1.4)
    for fx in (23.5, 28.5):
        for fz in (6, 12):
            w.fan("canteen", fx, 3.65, fz)
    w.switch("canteen", X0 + 0.2, 10.9, 90)
    # serving counter, cash register, display and menu board
    w.box(32.5, 0, 0.2, 33.7, 1.1, 17.8, (0.45, 0.28, 0.16), "wood", 1.0, solid=True)
    w.box(32.4, 1.1, 0.2, 33.8, 1.15, 17.8, (0.82, 0.8, 0.76), "concrete", 2.0)
    w.box(32.8, 1.15, 9.1, 33.4, 1.3, 9.9, (0.2, 0.2, 0.22))
    w.box(32.85, 1.3, 9.2, 33.0, 1.6, 9.8, (0.1, 0.25, 0.4), emit=True)
    for i in range(10):
        z = 1.5 + i * 0.75
        w.ops.append(lambda z=z, i=i: (glPushMatrix(), glTranslatef(33.1, 1.15, z), food.draw_food_3d(i, 0.17), glPopMatrix()))
    w.box(32.9, 1.15, 12.0, 33.5, 1.3, 14.2, (0.7, 0.7, 0.72))   # tray stack
    w.box(32.9, 1.15, 15.0, 33.4, 1.2, 17.2, (0.95, 0.95, 0.95))
    for rz in (4.5, 14.5):
        w.box(32.9, 3.0, rz - 0.04, 33.0, 4.0, rz + 0.04, (0.3, 0.3, 0.3))
    w.sign("", 33.05, 3.1, 9.6, 9.8, 1.7, 270, (0.06, 0.14, 0.12), (1.0, 0.85, 0.3))
    w.text("MENU", 33.0, 3.62, 9.17, 0.3, (1.0, 0.85, 0.3), 270, 2.5)
    w.box(33.0, 3.5, 4.9, 33.02, 3.53, 14.3, (1, 0.85, 0.3))
    for i, (nm, pr) in enumerate(C.MENU):
        col_z = 5.0 if i < 5 else 9.9
        w.text("%s  %s%d" % (nm, gfx.RUPEE, pr), 32.99, 3.18 - (i % 5) * 0.2, col_z, 0.14, (1, 1, 1), 270, 1.6)
    # kitchen
    w.box(36, 0, 0.4, 38.4, 0.9, 1.7, (0.6, 0.6, 0.62), solid=True)
    for bx in (36.6, 37.8):
        w.cyl(bx, 0.9, 1.1, 0.2, 0.03, (0.05, 0.05, 0.05))
    w.box(35.8, 2.2, 0.4, 38.6, 2.7, 1.7, (0.7, 0.7, 0.72))
    w.table(38.0, 15.8, 2.6, 0.9, 0.9, None, (0.75, 0.75, 0.78))
    w.cabinet(40.4, 0.5, 41.7, 1.6, 2.1, (0.9, 0.92, 0.95))
    w.cabinet(40.6, 16.3, 41.7, 17.6, 1.2, (0.7, 0.7, 0.72))
    w.table(40.5, 8.5, 1.6, 1.0, 0.9, None, (0.75, 0.75, 0.78))
    # dining tables with four chairs each
    for tx in (24.0, 28.0):
        for tz in (3.6, 6.2, 12.6, 15.4):
            w.table(tx, tz, 1.1, 1.1, 0.75, "wood")
            for dx, dz, yaw in ((-0.95, 0, 90), (0.95, 0, 270), (0, -0.95, 180), (0, 0.95, 0)):
                w.chair(tx + dx, tz + dz, yaw, (0.8, 0.45, 0.15))
                w.seat("canteen", "canteen", "canteen", tx + dx, tz + dz, yaw, (tx, tz), "Canteen table")
            w.cyl(tx - 0.25, 0.75, tz - 0.2, 0.14, 0.015, (0.97, 0.97, 0.97))
            w.cyl(tx + 0.25, 0.75, tz + 0.2, 0.14, 0.015, (0.97, 0.97, 0.97))
            w.cyl(tx + 0.3, 0.75, tz - 0.3, 0.05, 0.14, (0.3, 0.6, 0.9))
            w.cyl(tx - 0.35, 0.75, tz + 0.3, 0.04, 0.1, (0.95, 0.95, 0.95))
    w.plant(X0 + 0.7, Z0 + 0.8, 1.3)
    w.plant(X0 + 0.7, Z1 - 0.8, 1.3)
    w.bin(31.5, 1.0)
    w.sign("PLEASE KEEP THE CANTEEN CLEAN", 28.0, 3.2, Z1 - 0.22, 5.0, 0.4, 180, (0.1, 0.35, 0.15), (1, 1, 1))
    w.anchors["canteen"] = dict(order_pt=(31.6, 9.6), cashier=(34.4, 9.6, 270), tray_spot=(33.1, 1.15, 13.1),
                                cooks=[(37.2, 2.4, 0), (38.0, 14.6, 180)])


# ------------------------------------------------------------- tuck shop
SNACK_COLORS = [(0.9, 0.2, 0.2), (0.95, 0.6, 0.1), (0.95, 0.8, 0.15), (0.2, 0.55, 0.85), (0.25, 0.7, 0.35), (0.7, 0.25, 0.65)]


def _row(w, axis, a0, a1, fixed, side, y, kind, rnd):
    """A row of small product boxes standing on a shelf board (axis = direction the row runs in)."""
    a = a0
    while a < a1 - 0.1:
        if kind == "chips":
            sz, h, d = 0.17, 0.30, 0.07
        elif kind == "biscuit":
            sz, h, d = 0.15, 0.11, 0.10
        elif kind == "choc":
            sz, h, d = 0.12, 0.22, 0.03
        elif kind == "notebook":
            sz, h, d = 0.04, 0.30, 0.20
        else:
            sz, h, d = 0.03, 0.16, 0.03
        col = rnd.choice(SNACK_COLORS) if kind != "choc" else rnd.choice([(0.4, 0.22, 0.1), (0.25, 0.12, 0.08), (0.7, 0.3, 0.45), (0.2, 0.3, 0.7)])
        if kind == "notebook":
            col = rnd.choice([(0.2, 0.4, 0.8), (0.8, 0.25, 0.25), (0.25, 0.65, 0.35), (0.9, 0.75, 0.2)])
        c = a + sz / 2
        if axis == "x":
            zc = fixed + side * (d / 2 + 0.02)
            w.box(c - sz / 2, y, zc - d / 2, c + sz / 2, y + h, zc + d / 2, col)
        else:
            xc = fixed + side * (d / 2 + 0.02)
            w.box(xc - d / 2, y, c - sz / 2, xc + d / 2, y + h, c + sz / 2, col)
        a += sz + (0.02 if kind != "notebook" else 0.01)


def build_shop(w):
    X0, X1, Z0, Z1 = -44.0, -30.0, -13.0, -3.0
    H = 3.6
    rnd = random.Random(23)
    w.keep_clear(X0 - 2, Z0 - 3, X1 + 2, Z1 + 2)
    w.shadow_ops.append(lambda: gfx.shadow_box(X0, 0, Z0, X1, 4.0, Z1))
    w.floor(X0, Z0, X1, Z1, "tile", (1.0, 0.97, 0.9), 0.03, 2.0)
    w.box(X0, H, Z0, X1, H + 0.3, Z1, (0.7, 0.7, 0.68), "concrete", 3.0)
    col = (0.98, 0.9, 0.55)
    w.wall("x", X0, X1, Z0, 0, H, 0.4, [(-37.0, 1.6, 2.4)], col, "brick", 2.5)
    w.wall("x", X0, X1, Z1, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X0, 0, H, 0.4, (), col, "brick", 2.5)
    w.wall("z", Z0, Z1, X1, 0, H, 0.4, (), col, "brick", 2.5)
    for xc in (-33.0,):
        w.window("x", xc, Z0, 1.3, 1.8, 1.3)
    for zc in (-10.0, -5.5):
        w.window("z", zc, X1, 1.3, 1.6, 1.3)
    w.add_door("x", -37.8, Z0, 1.6, 1, "tuck shop door", 0.0, 2.4, (0.2, 0.45, 0.75))
    w.sign("TUCK SHOP", -37.0, 3.05, Z0 - 0.25, 4.4, 0.7, 180, (0.75, 0.15, 0.1), (1.0, 0.95, 0.6))
    w.room("Tuck Shop", "shop", "shop", X0, Z0, X1, Z1, 0, H)
    w.tube_row("shop", "shop", [-40, -34], [-10.5, -6.0], 3.28, 1.3)
    w.fan("shop", -37.0, 3.05, -10.0)
    # counter (wall to wall), cash register, bell
    w.box(X0 + 0.2, 0, -8.4, X1 - 0.2, 1.05, -7.6, (0.55, 0.36, 0.2), "wood", 1.0, solid=True)
    w.box(X0 + 0.2, 1.05, -8.5, X1 - 0.2, 1.1, -7.5, (0.85, 0.82, 0.75), "concrete", 2.0)
    w.box(-36.6, 1.1, -8.2, -36.0, 1.25, -7.8, (0.2, 0.2, 0.22))
    w.box(-36.55, 1.25, -8.15, -36.05, 1.5, -8.05, (0.1, 0.3, 0.45), emit=True)
    w.box(-39.0, 1.1, -8.1, -38.6, 1.4, -7.9, (0.95, 0.9, 0.2))     # snack jar
    w.sign("PAY HERE", -37.0, 2.5, -8.0, 2.2, 0.4, 0, (0.1, 0.35, 0.15), (1, 1, 1))
    w.box(-37.8, 2.7, -8.04, -37.74, 3.6, -8.0, (0.3, 0.3, 0.3))
    w.box(-36.26, 2.7, -8.04, -36.2, 3.6, -8.0, (0.3, 0.3, 0.3))
    # back shelves (behind counter, along the south wall)
    w.box(-43.5, 0, -3.9, -30.5, 2.4, -3.2, (0.5, 0.33, 0.18), "wood", 1.5, solid=True)
    levels = [0.4, 0.95, 1.5, 2.0]
    segs = [(-43.5, -39.5, "chips"), (-39.5, -36.0, "biscuit"), (-36.0, -33.0, "choc"), (-33.0, -30.5, "notebook")]
    for ly in levels:
        w.box(-43.5, ly - 0.03, -4.1, -30.5, ly, -3.9, (0.55, 0.36, 0.2))
        for a0, a1, kind in segs:
            _row(w, "x", a0 + 0.05, a1 - 0.05, -3.9, -1, ly, kind, rnd)
    for xs, lab in ((-41.5, "CHIPS"), (-37.7, "BISCUITS"), (-34.5, "CHOCOLATES"), (-31.9, "STATIONERY")):
        w.sign(lab, xs, 2.75, -3.3, 2.0 if len(lab) < 9 else 2.4, 0.32, 180, (0.15, 0.15, 0.2), (1, 0.9, 0.5))
    # customer side racks (west wall = snacks, east wall = stationery) and display tables
    w.box(-43.8, 0, -12.2, -43.2, 2.2, -9.2, (0.5, 0.33, 0.18), "wood", 1.5, solid=True)
    w.box(-30.8, 0, -12.2, -30.2, 2.2, -9.2, (0.5, 0.33, 0.18), "wood", 1.5, solid=True)
    for ly in (0.4, 1.0, 1.6):
        w.box(-43.2, ly - 0.03, -12.2, -42.95, ly, -9.2, (0.55, 0.36, 0.2))
        w.box(-30.8, ly - 0.03, -12.2, -31.05, ly, -9.2, (0.55, 0.36, 0.2))
        _row(w, "z", -12.1, -9.3, -43.2, 1, ly, "chips" if ly < 1.0 else "biscuit", rnd)
        _row(w, "z", -12.1, -9.3, -30.8, -1, ly, "notebook" if ly < 1.0 else "pen", rnd)
    w.sign("SNACKS", -43.78, 2.5, -10.7, 1.6, 0.35, 90, (0.75, 0.15, 0.1), (1, 1, 1))
    w.sign("STATIONERY", -30.22, 2.5, -10.7, 2.0, 0.35, 270, (0.1, 0.3, 0.6), (1, 1, 1))
    for tx, kind in ((-40.5, "choc"), (-33.5, "chips")):
        w.table(tx, -10.4, 1.6, 0.8, 0.8, "wood")
        for k in range(2):
            _row(w, "x", tx - 0.7, tx + 0.7, -10.4 + (0.1 if k else -0.1), 1, 0.8, kind, rnd)
    w.sign("CHOCOLATES", -40.5, 1.75, -10.4, 1.7, 0.3, 0, (0.4, 0.2, 0.1), (1, 0.9, 0.7))
    w.sign("CHIPS", -33.5, 1.75, -10.4, 1.2, 0.3, 0, (0.75, 0.15, 0.1), (1, 1, 1))
    # printing / xerox station on the north wall
    w.table(-41.0, -12.25, 2.2, 0.8, 0.8, "wood")
    w.box(-42.0, 0.8, -12.6, -40.2, 1.3, -11.9, (0.78, 0.78, 0.82))
    w.box(-41.7, 1.3, -12.55, -40.5, 1.34, -12.0, (0.97, 0.97, 0.95))
    w.box(-41.9, 0.85, -11.98, -40.3, 0.92, -11.6, (0.97, 0.97, 0.95))
    w.box(-41.9, 1.1, -11.92, -41.6, 1.16, -11.9, (0.2, 1.0, 0.3), emit=True)
    w.sign("PRINT & XEROX", -41.0, 2.4, Z0 + 0.3, 2.8, 0.4, 0, (0.1, 0.3, 0.6), (1, 1, 1))
    w.sign("B/W Rs 2   Colour Rs 10   Copy Rs 1  (per page)", -37.0, 3.2, -3.3, 6.0, 0.28, 180, (0.15, 0.15, 0.2), (1, 0.9, 0.5), size=0.15)
    w.plant(-30.9, -12.5, 1.1)
    w.anchors["shop"] = dict(order_pt=(-37.0, -9.4), keeper=(-37.0, -6.2, 0))
'''

# ======================================================================
# SECTION: systems
# ======================================================================
_SOURCES['systems'] = r'''"""Gameplay systems: Lecture (teacher + board), Exam (invigilator + papers), Library (books), Canteen (orders)."""
import datetime
import math
import random

from OpenGL.GL import *

from . import board, config as C, food, gfx
from .human import Human


# ================================================================= lecture
class Lecture:
    def __init__(self, world):
        self.world = world
        self.anchor = world.anchors["board"]
        hx, hz = world.anchors["teacher_home"]
        self.cx = world.anchors["class_cx"]
        self.zf = world.anchors["class_zf"]
        self.teacher = Human(hx, hz, 0, role="teacher", seed=77, zone="academic")
        self.teacher.speed = 0.9
        self.teacher.stride = 4.0
        self.idx = 0
        self.t = 0.0
        self.said = ""

    @property
    def topic(self):
        return C.TOPICS[self.idx]

    def next_topic(self):
        self.idx = (self.idx + 1) % len(C.TOPICS)
        self.t = 0.0

    def update(self, dt):
        self.t += dt
        if self.t >= C.TOPIC_PERIOD:
            self.next_topic()
        T, cx, zf = self.teacher, self.cx, self.zf
        z0 = zf + 1.7
        t = self.t
        if t < 5:
            tx, tz, yaw, st = cx - 2.8, z0, 0.0, "board"
        elif t < 12:
            tx, tz, yaw, st = cx + 0.8, z0, 0.0, "point"
        elif t < 21:
            tx, tz, yaw, st = cx - 1.5, z0 + 0.6, 180.0, "explain"
        elif t < 26:
            tx, tz, yaw, st = cx + 2.2, z0 + 0.6, 180.0, "explain"
        else:
            tx, tz, yaw, st = cx - 1.0, z0, 0.0, "point"
        if not T.move_to(tx, tz, dt, 0.9):
            return
        T.turn_toward(yaw, dt, 160.0)
        T.state = st


# ================================================================== exam
class Exam:
    def __init__(self, world):
        self.world = world
        a = world.anchors["exam"]
        self.a = a
        self.inv = Human(a["start"][0], a["start"][1], 180, role="teacher", seed=31, zone="exam")
        self.inv.speed = 1.15
        self.inv.stride = 5.0
        self.stage = "none"     # none, seated, waiting, delivered, writing, submitted, collected
        self.seat = None
        self.answers = [None] * len(C.EXAM_QUESTIONS)
        self.text = ""
        self.page = 0
        self.time_left = C.EXAM_MINUTES * 60.0
        self.score = None
        self.collected = 0
        self.stack = 12
        self._patrol()

    # ------------------------------------------------------- routing
    def _aisle_x(self, seat):
        return seat["x"] + 1.25

    def _patrol(self):
        a = self.a
        cols = a["cols"]
        path = []
        for i, c in enumerate(cols):
            ax = c + 1.25
            top, bot = a["front_z"], a["back_z"]
            path += [(ax, top), (ax, bot)] if i % 2 == 0 else [(ax, bot), (ax, top)]
        path.append((a["start"][0], a["front_z"]))
        self.inv.set_path(path, 1.0, True)

    def _to_front(self, steps):
        """Get from wherever the invigilator is to the free strip in front of the rows, using aisles only."""
        a, inv = self.a, self.inv
        if inv.z <= a["front_z"] + 0.4:
            return
        ax = inv.x
        if inv.z >= a["back_z"] - 0.4:
            ax = min((c + 1.25 for c in a["cols"]), key=lambda v: abs(v - inv.x))
            steps.append(("walk", ax, a["back_z"]))
        steps.append(("walk", ax, a["front_z"]))

    def _queue(self, steps):
        self.inv.path = []
        self.inv.steps = steps

    def _go_stack(self, steps):
        a = self.a
        sx, sz = a["stack"]
        self._to_front(steps)
        steps += [("walk", sx, a["front_z"]), ("walk", sx, sz), ("face", 0.0)]

    def _walk_to_desk(self, seat, steps):
        """Assumes the invigilator is in the free strip at the front."""
        ax = self._aisle_x(seat)
        steps += [("walk", ax, self.a["front_z"]), ("walk", ax, seat["desk"][1] + 0.1), ("face", 270.0)]

    def _resume(self):
        self._patrol()

    # --------------------------------------------------------- player
    def player_sat(self, seat):
        self.seat = seat
        if self.stage in ("none", "collected"):
            self.stage = "seated"
            self.answers = [None] * len(C.EXAM_QUESTIONS)
            self.text = ""
            self.page = 0
            self.time_left = C.EXAM_MINUTES * 60.0
            self.score = None
            seat["paper"] = None

    def start(self):
        """Student asks to begin: the invigilator fetches a paper and brings it to the desk."""
        if self.stage != "seated":
            return
        self.stage = "waiting"
        a, inv, seat = self.a, self.inv, self.seat
        steps = []
        self._go_stack(steps)

        def pick():
            inv.held = "paper"
            self.stack = max(0, self.stack - 1)
        steps.append(("do", "pick", 1.2, pick))
        self._walk_to_desk(seat, steps)

        def place():
            inv.held = None
            seat["paper"] = "on_desk"
            self.stage = "delivered"
        steps.append(("do", "place", 1.6, place))
        steps.append(("call", self._back_to_front))
        self._queue(steps)

    def _back_to_front(self):
        a, inv = self.a, self.inv
        steps = [("walk", inv.x, a["front_z"]), ("walk", a["start"][0], a["front_z"]), ("call", self._resume)]
        inv.steps = steps

    def open_paper(self):
        if self.stage in ("delivered", "writing"):
            self.stage = "writing"
            return True
        return False

    def answer(self, q, opt):
        self.answers[q] = opt

    def compute_score(self):
        s = 0
        for i, q in enumerate(C.EXAM_QUESTIONS):
            if q["ans"] == "text":
                if any(w in self.text.lower() for w in C.FILL_WORDS):
                    s += q["marks"]
            elif self.answers[i] == q["ans"]:
                s += q["marks"]
        return s

    def submit(self):
        if self.stage not in ("delivered", "writing"):
            return
        self.score = self.compute_score()
        self.stage = "submitted"
        inv, seat = self.inv, self.seat
        steps = []
        self._to_front(steps)
        self._walk_to_desk(seat, steps)

        def collect():
            seat["paper"] = None
            inv.held = "paper"
        steps.append(("do", "pick", 1.4, collect))
        a = self.a
        steps += [("walk", seat["x"] + 1.25, a["front_z"])]
        sx, sz = a["stack"]
        steps += [("walk", sx + 0.0, a["front_z"]), ("walk", sx + 0.0, sz), ("face", 0.0)]

        def drop():
            inv.held = None
            self.collected += 1
            self.stage = "collected"
        steps.append(("do", "place", 1.2, drop))
        steps.append(("call", self._back_to_front))
        self._queue(steps)

    def update(self, dt):
        self.inv.update(dt)
        if self.stage in ("delivered", "writing"):
            self.time_left -= dt
            if self.time_left <= 0:
                self.submit()

    def status(self):
        return {"none": "", "seated": "Seated - press E to start", "waiting": "Invigilator is bringing your paper",
                "delivered": "Question paper on your desk", "writing": "Examination in progress",
                "submitted": "Paper submitted - collected by invigilator", "collected": "Paper collected"}[self.stage]

    # ------------------------------------------------------------ draw
    def draw(self, t):
        glDisable(GL_TEXTURE_2D)
        for s in self.world.seats:
            if s["kind"] == "exam" and s["paper"] == "on_desk":
                dx, dz = s["desk"]
                big = s is self.seat
                gfx.box(dx - 0.17, 0.755, dz - 0.04 - (0.03 if big else 0), dx + 0.17 + (0.03 if big else 0), 0.762,
                        dz + 0.26, (0.98, 0.98, 0.96))
                glDisable(GL_LIGHTING)
                glColor3f(0.2, 0.2, 0.25)
                glLineWidth(1.0)
                glBegin(GL_LINES)
                for k in range(5):
                    glVertex3f(dx - 0.13, 0.7635, dz + 0.0 + k * 0.04)
                    glVertex3f(dx + 0.13, 0.7635, dz + 0.0 + k * 0.04)
                glEnd()
                glEnable(GL_LIGHTING)
        sx, sz = self.a["desk"]
        for i in range(min(self.stack, 8)):
            gfx.box(sx - 0.65, 0.78 + i * 0.012, sz - 0.15, sx - 0.3, 0.79 + i * 0.012, sz + 0.15, (0.98, 0.98, 0.96))
        for i in range(min(self.collected, 6)):
            gfx.box(sx + 0.3, 0.78 + i * 0.012, sz - 0.15, sx + 0.65, 0.79 + i * 0.012, sz + 0.15, (0.9, 0.95, 0.9))


# ================================================================ library
class Book:
    def __init__(self, data, slot):
        self.d = data
        self.x, self.y, self.z, self.side = slot
        self.state = "shelf"      # shelf, carried, issued
        self.issue_date = None
        self.due = None

    def center(self):
        return self.x, self.y + 0.23, self.z


class Library:
    def __init__(self, world):
        self.world = world
        self.books = [Book(d, s) for d, s in zip(C.BOOKS, world.anchors["book_slots"])]
        self.carried = None
        self.reading = False
        self.issue_pt = world.anchors["issue_pt"]
        self.return_pt = world.anchors["return_pt"]
        self.receipt = None

    @property
    def issued(self):
        return [b for b in self.books if b.state == "issued"]

    def target(self, eye, fwd, tol=0.5, maxd=4.5):
        """Book nearest to the line of sight (physical selection)."""
        best, bd = None, tol
        for b in self.books:
            if b.state != "shelf":
                continue
            cx, cy, cz = b.center()
            vx, vy, vz = cx - eye[0], cy - eye[1], cz - eye[2]
            along = vx * fwd[0] + vy * fwd[1] + vz * fwd[2]
            if along < 0.2 or along > maxd:
                continue
            px, py, pz = vx - fwd[0] * along, vy - fwd[1] * along, vz - fwd[2] * along
            d = math.sqrt(px * px + py * py + pz * pz)
            if d < bd:
                best, bd = b, d
        return best

    def nearest(self, px, pz, fx, fz, maxd=2.4):
        """Fallback: closest shelf book in front of the player (so picking is never fiddly)."""
        best, bd = None, maxd
        for b in self.books:
            if b.state != "shelf":
                continue
            vx, vz = b.x - px, b.z - pz
            d = math.hypot(vx, vz)
            if d < bd and (d < 0.6 or (vx * fx + vz * fz) / d > 0.35):
                best, bd = b, d
        return best

    def pick(self, b):
        if self.carried or b.state != "shelf":
            return False
        b.state = "carried"
        self.carried = b
        return True

    def put_back(self):
        if self.carried:
            self.carried.state = "shelf"
            self.carried = None
            self.reading = False

    def issue(self):
        b = self.carried
        if not b:
            return None
        if len(self.issued) >= 3:
            return "limit"
        b.state = "issued"
        today = datetime.date.today()
        b.issue_date = today
        b.due = today + datetime.timedelta(days=14)
        self.carried = None
        self.reading = False
        self.receipt = b
        return b

    def return_book(self, b):
        if b.state == "issued":
            b.state = "shelf"
            b.issue_date = b.due = None
            return True
        return False

    def draw(self, t, hl=None):
        for b in self.books:
            if b.state != "shelf":
                continue
            glPushMatrix()
            glTranslatef(b.x, b.y, b.z)
            if b.side < 0:
                glRotatef(180, 0, 1, 0)
            draw_cover(b.d, hl is b)
            glPopMatrix()


def draw_cover(d, highlight=False):
    """Book standing on its bottom edge, cover facing local +z."""
    w, h, th = 0.34, 0.46, 0.055
    gfx.box(-w / 2, 0, -th / 2, w / 2, h, th / 2, d["color"])
    gfx.box(-w / 2 + 0.02, 0.02, th / 2, w / 2 - 0.02, h - 0.02, th / 2 + 0.003, tuple(min(1, c + 0.12) for c in d["color"]))
    gfx.box(-w / 2 - 0.005, 0.0, -th / 2 + 0.01, -w / 2 + 0.03, h, th / 2, (0.12, 0.12, 0.12))
    gfx.box(-w / 2 + 0.03, 0.0, th / 2 - 0.045, w / 2 + 0.002, h, th / 2 - 0.01, (0.97, 0.97, 0.93))
    for i, ln in enumerate(d["lines"]):
        gfx.stroke(ln, -w / 2 + 0.05, h - 0.13 - i * 0.07, th / 2 + 0.006, 0.04, (1, 1, 0.9), 1.3)
    gfx.box(-0.07, 0.06, th / 2, 0.07, 0.1, th / 2 + 0.005, (1, 0.9, 0.5))
    if highlight:
        glDisable(GL_LIGHTING)
        glLineWidth(3.0)
        glColor3f(1.0, 0.9, 0.2)
        glBegin(GL_LINE_LOOP)
        glVertex3f(-w / 2 - 0.02, -0.02, th / 2 + 0.01)
        glVertex3f(w / 2 + 0.02, -0.02, th / 2 + 0.01)
        glVertex3f(w / 2 + 0.02, h + 0.02, th / 2 + 0.01)
        glVertex3f(-w / 2 - 0.02, h + 0.02, th / 2 + 0.01)
        glEnd()
        glEnable(GL_LIGHTING)


# ================================================================ canteen
class Canteen:
    prep = C.PREP_TIME
    noun = "food"

    def __init__(self, world):
        self.world = world
        a = world.anchors["canteen"]
        self.a = a
        self.cart = {}
        self.stage = "menu"       # menu, pay, processing, paid, status
        self.method = None
        self.order = None
        self.counter = 1000 + random.randint(10, 80)
        self.has_tray = False
        self.tray_on_table = None
        self.eating = 0.0
        self.meal_done = False
        self.proc_t = 0.0

    # cart helpers
    def add(self, i):
        self.cart[i] = self.cart.get(i, 0) + 1

    def dec(self, i):
        if i in self.cart:
            self.cart[i] -= 1
            if self.cart[i] <= 0:
                del self.cart[i]

    def remove(self, i):
        self.cart.pop(i, None)

    def subtotal(self):
        return sum(C.MENU[i][1] * q for i, q in self.cart.items())

    def gst(self):
        return round(self.subtotal() * C.GST, 2)

    def total(self):
        return round(self.subtotal() + self.gst(), 2)

    def count(self):
        return sum(self.cart.values())

    def checkout(self):
        if self.cart:
            self.stage = "pay"

    def pay(self):
        if self.method:
            self.stage = "processing"
            self.proc_t = 0.0

    def reset_menu(self):
        if self.order is None or self.order["status"] == "Collected":
            self.stage = "menu"

    @property
    def active(self):
        return self.order is not None and self.order["status"] != "Collected"

    def update(self, dt):
        if self.stage == "processing":
            self.proc_t += dt
            if self.proc_t > 1.8:
                self.counter += 1
                self.order = dict(no="ORD-%d" % self.counter, items=dict(self.cart), total=self.total(),
                                  subtotal=self.subtotal(), gst=self.gst(), method=self.method, age=0.0,
                                  status="Received")
                self.cart = {}
                self.stage = "paid"
        if self.order and self.order["status"] in ("Received", "Preparing"):
            o = self.order
            o["age"] += dt
            o["status"] = "Received" if o["age"] < 3 else "Preparing" if o["age"] < C.PREP_TIME else "Ready"
        if self.eating > 0 and self.tray_on_table:
            self.eating -= dt
            if self.eating <= 0:
                self.meal_done = True
                self.tray_on_table["eaten"] = True

    def collect(self):
        if self.order and self.order["status"] == "Ready":
            self.order["status"] = "Collected"
            self.has_tray = True
            self.meal_done = False
            return True
        return False

    def place_tray(self, seat):
        dx, dz = seat["desk"]
        self.tray_on_table = dict(x=dx, z=dz, items=dict(self.order["items"]), eaten=False)
        self.has_tray = False

    def start_eating(self):
        if self.tray_on_table and not self.tray_on_table["eaten"]:
            self.eating = 9.0

    def _tray(self, items, eaten=False):
        gfx.box(-0.3, 0.0, -0.2, 0.3, 0.025, 0.2, (0.72, 0.74, 0.78))
        glPushMatrix()
        glTranslatef(-0.2, 0.025, 0.0)
        for i in list(items)[:4]:
            if eaten:
                gfx.cyl(0, 0, 0, 0.1, 0.01, (0.97, 0.97, 0.97))
            else:
                food.draw_food_3d(i, 0.09)
            glTranslatef(0.17, 0, 0)
        glPopMatrix()

    def draw(self, t):
        o = self.order
        tx, ty, tz = self.a["tray_spot"]
        if o and o["status"] == "Ready":
            glPushMatrix()
            glTranslatef(tx, ty, tz)
            glRotatef(90, 0, 1, 0)
            self._tray(o["items"])
            gfx.box(-0.15, 0.3, -0.01, 0.15, 0.45, 0.01, (1, 1, 1))
            gfx.stroke(o["no"][-4:], -0.12, 0.35, 0.012, 0.07, (0.8, 0.1, 0.1), 2.0)
            glPopMatrix()
        if self.tray_on_table:
            tr = self.tray_on_table
            glPushMatrix()
            glTranslatef(tr["x"], 0.75, tr["z"])
            self._tray(tr["items"], tr["eaten"])
            glPopMatrix()


# ============================================================== tuck shop
class Shop:
    """Snacks, stationery and printing. Same checkout flow as the canteen; items go into the player's bag."""
    prep = C.SHOP_PREP
    noun = "shop"

    def __init__(self, world):
        self.world = world
        self.a = world.anchors["shop"]
        self.cart = {}
        self.stage = "menu"
        self.method = None
        self.order = None
        self.counter = 500 + random.randint(10, 80)
        self.proc_t = 0.0
        self.tab = 0

    def add(self, i):
        self.cart[i] = self.cart.get(i, 0) + C.SHOP_ITEMS[i][4]

    def dec(self, i):
        if i in self.cart:
            self.cart[i] -= C.SHOP_ITEMS[i][4]
            if self.cart[i] <= 0:
                del self.cart[i]

    def remove(self, i):
        self.cart.pop(i, None)

    def subtotal(self):
        return sum(C.SHOP_ITEMS[i][1] * q for i, q in self.cart.items())

    def gst(self):
        return round(self.subtotal() * C.GST, 2)

    def total(self):
        return round(self.subtotal() + self.gst(), 2)

    def count(self):
        return len(self.cart)

    def checkout(self):
        if self.cart:
            self.stage = "pay"

    def pay(self):
        if self.method:
            self.stage = "processing"
            self.proc_t = 0.0

    @property
    def active(self):
        return self.order is not None and self.order["status"] != "Collected"

    def update(self, dt):
        if self.stage == "processing":
            self.proc_t += dt
            if self.proc_t > 1.8:
                self.counter += 1
                self.order = dict(no="SHP-%d" % self.counter, items=dict(self.cart), total=self.total(),
                                  subtotal=self.subtotal(), gst=self.gst(), method=self.method, age=0.0,
                                  status="Received")
                self.cart = {}
                self.stage = "paid"
        if self.order and self.order["status"] in ("Received", "Preparing"):
            o = self.order
            o["age"] += dt
            o["status"] = "Received" if o["age"] < 2 else "Preparing" if o["age"] < self.prep else "Ready"

    def collect(self):
        if self.order and self.order["status"] == "Ready":
            self.order["status"] = "Collected"
            return dict(self.order["items"])
        return None
'''

# ======================================================================
# SECTION: player
# ======================================================================
_SOURCES['player'] = r'''"""First-person player: free movement, collision, jumping, stairs, sitting, head bob."""
import math

from . import config as C


def _ang(a, b):
    return (b - a + 180.0) % 360.0 - 180.0


class Player:
    def __init__(self, x, z, yaw=0.0):
        self.x, self.z, self.y = x, z, 0.0
        self.yaw, self.pitch = yaw, 0.0
        self.vy = 0.0
        self.grounded = True
        self.sitting = None
        self.anim = None            # (x0,z0,x1,z1,t,dur,yaw0,yaw1) for sit / stand transitions
        self.eye_h = C.EYE_HEIGHT
        self.bob = 0.0
        self.bob_amp = 0.0
        self.moving = False
        self.running = False
        self.jump_req = False
        self.hand_phase = 0.0

    # ------------------------------------------------------------ view
    def eye(self):
        by = math.sin(self.bob * 2.0) * 0.035 * self.bob_amp
        return self.x, self.y + self.eye_h + by, self.z

    def forward(self):
        cy, sy = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        cp, sp = math.cos(math.radians(self.pitch)), math.sin(math.radians(self.pitch))
        return sy * cp, sp, -cy * cp

    def forward2d(self):
        r = math.radians(self.yaw)
        return math.sin(r), -math.cos(r)

    def look(self, dx, dy):
        self.yaw = (self.yaw + dx * C.MOUSE_SENS) % 360.0
        self.pitch = max(-85.0, min(85.0, self.pitch - dy * C.MOUSE_SENS))
        if self.sitting:
            d = _ang(self.sitting["yaw"], self.yaw)
            if abs(d) > 95:
                self.yaw = (self.sitting["yaw"] + (95 if d > 0 else -95)) % 360.0
            self.pitch = max(-60.0, min(55.0, self.pitch))

    # --------------------------------------------------- sit and stand
    def sit(self, seat):
        self.sitting = seat
        self.anim = [self.x, self.z, seat["x"], seat["z"], 0.0, 0.7, self.yaw, seat["yaw"]]
        self.vy = 0.0

    def stand(self, world):
        seat = self.sitting
        if not seat:
            return
        fx, fz = math.sin(math.radians(seat["yaw"])), -math.cos(math.radians(seat["yaw"]))
        rx, rz = -fz, fx
        cands = [(-0.62, 0), (-0.9, 0), (0, 0.9), (0, -0.9), (-0.4, 0.5), (-0.4, -0.5), (-1.2, 0)]
        tx, tz = seat["x"] - fx * 0.62, seat["z"] - fz * 0.62
        for b, s in cands:
            cx = seat["x"] + fx * b + rx * s
            cz = seat["z"] + fz * b + rz * s
            if not world.collides(cx, cz, seat.get("y", 0.0)):
                tx, tz = cx, cz
                break
        self.anim = [self.x, self.z, tx, tz, 0.0, 0.6, self.yaw, self.yaw]
        self.sitting = None

    # ---------------------------------------------------------- update
    def update(self, dt, keys, run, world, enabled=True):
        dt = min(dt, 0.05)
        target_eye = C.SEATED_EYE if self.sitting else C.EYE_HEIGHT
        self.eye_h += (target_eye - self.eye_h) * min(1.0, dt * 8.0)
        self.moving = False
        if self.anim:
            x0, z0, x1, z1, t, dur, ya, yb = self.anim
            t += dt
            k = min(1.0, t / dur)
            k = k * k * (3 - 2 * k)
            self.x, self.z = x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
            if self.sitting:
                self.yaw = (ya + _ang(ya, yb) * k) % 360.0
            self.anim[4] = t
            if t >= dur:
                self.anim = None
            self.bob_amp *= 0.8
            return
        if self.sitting:
            self.bob_amp *= 0.8
            return
        f = (1 if "w" in keys else 0) - (1 if "s" in keys else 0)
        r = (1 if "d" in keys else 0) - (1 if "a" in keys else 0)
        moved = 0.0
        self.running = False
        if enabled and (f or r):
            n = math.hypot(f, r)
            f, r = f / n, r / n
            self.running = run
            spd = C.RUN_SPEED if run else C.WALK_SPEED
            sy, cy = math.sin(math.radians(self.yaw)), math.cos(math.radians(self.yaw))
            dx = (sy * f + cy * r) * spd * dt
            dz = (-cy * f + sy * r) * spd * dt
            nx, nz = world.move(self.x, self.z, dx, dz, self.y)
            moved = math.hypot(nx - self.x, nz - self.z)
            self.x, self.z = nx, nz
            self.moving = moved > 1e-4
        x0, x1, z0, z1 = C.BOUNDS
        self.x = min(max(self.x, x0), x1)
        self.z = min(max(self.z, z0), z1)
        # vertical motion: jumping, gravity, stairs
        ground = world.floor_height(self.x, self.z, self.y)
        if enabled and self.jump_req and self.grounded:
            self.vy = C.JUMP_SPEED
            self.grounded = False
        self.jump_req = False
        if self.grounded and self.y - ground < 0.55:
            self.y = ground
            self.vy = 0.0
        else:
            self.grounded = False
            self.vy -= C.GRAVITY * dt
            self.y += self.vy * dt
            if self.y <= ground and self.vy <= 0:
                self.y, self.vy, self.grounded = ground, 0.0, True
        # head bob (walking animation for the camera and hands)
        if self.moving and self.grounded:
            self.bob += moved * (1.9 if self.running else 2.3)
            self.hand_phase += moved * 2.0
            self.bob_amp += (1.0 - self.bob_amp) * min(1.0, dt * 8.0)
        else:
            self.bob_amp *= max(0.0, 1.0 - dt * 7.0)
'''

# ======================================================================
# SECTION: ui
# ======================================================================
_SOURCES['ui'] = r'''"""Immediate-mode 2D interface drawn with OpenGL (HUD, welcome/pause, exam paper, canteen app, library panels)."""
import math
import textwrap

from . import config as C
from . import food, gfx

R = gfx.RUPEE
PANEL = (0.06, 0.09, 0.16)
PANEL2 = (0.11, 0.15, 0.25)
ACCENT = (1.0, 0.60, 0.12)
GREENC = (0.16, 0.68, 0.38)
REDC = (0.82, 0.26, 0.26)
GRAYC = (0.27, 0.32, 0.44)
TEXT = (0.95, 0.96, 0.98)
DIM = (0.64, 0.70, 0.80)
KIND = {"accent": ACCENT, "green": GREENC, "red": REDC, "gray": GRAYC, "blue": (0.2, 0.45, 0.85)}
MAP_RECTS = [((-24, -54, 24, -26), (0.8, 0.45, 0.35)), ((-62, -50, -36, -28), (0.8, 0.65, 0.4)),
             ((34, -50, 58, -32), (0.6, 0.5, 0.75)), ((20, 0, 42, 18), (0.9, 0.6, 0.25)),
             ((-80, 2, -36, 46), (0.35, 0.65, 0.3)), ((-30, 4, -6, 34), (0.3, 0.7, 0.4)),
             ((12, 30, 60, 58), (0.45, 0.45, 0.5)), ((-44, -13, -30, -3), (0.9, 0.8, 0.3)), ((-4, -23, 4, 92), (0.3, 0.3, 0.33)),
             ((-86, -23, 86, -17), (0.3, 0.3, 0.33))]


def money(v):
    return ("%s%d" % (R, v)) if abs(v - round(v)) < 1e-6 else ("%s%.2f" % (R, v))


def shop_icon(kind, cx, cy, s):
    """Small flat icons for the tuck shop. (cx, cy) = bottom centre, s = size in pixels."""
    u = s / 100.0

    def R(x, y, w, h, c):
        gfx.rect2d(cx + x * u, cy - (y + h) * u, w * u, h * u, c)

    def E(x, y, rx, ry, c):
        gfx.ellipse2d(cx + x * u, cy - y * u, rx * u, ry * u, c)

    def T(a, b, c3, col):
        gfx.tri2d((cx + a[0] * u, cy - a[1] * u), (cx + b[0] * u, cy - b[1] * u), (cx + c3[0] * u, cy - c3[1] * u), col)

    W, DK = (0.97, 0.97, 0.95), (0.15, 0.15, 0.2)
    if kind in ("chips", "chips2", "chips3"):
        col = {"chips": (0.9, 0.2, 0.2), "chips2": (0.95, 0.55, 0.1), "chips3": (0.95, 0.8, 0.15)}[kind]
        R(-26, 0, 52, 82, col)
        for i in range(7):
            T((-26 + i * 7.5, 82), (-26 + i * 7.5 + 7.5, 82), (-26 + i * 7.5 + 3.7, 90), col)
        E(0, 42, 16, 16, W)
        E(0, 42, 9, 9, (0.95, 0.75, 0.2))
    elif kind in ("biscuit", "biscuit2", "cookie"):
        c1 = {"biscuit": (0.86, 0.62, 0.3), "biscuit2": (0.75, 0.55, 0.3), "cookie": (0.62, 0.4, 0.2)}[kind]
        E(-14, 24, 26, 26, c1)
        E(18, 40, 26, 26, tuple(min(1, v + 0.05) for v in c1))
        for dx, dy in ((-20, 28), (-8, 18), (14, 44), (26, 36), (20, 30)):
            E(dx, dy, 3.5, 3.5, (0.3, 0.17, 0.08))
    elif kind in ("choc", "choc2"):
        c1 = (0.42, 0.24, 0.12) if kind == "choc" else (0.22, 0.12, 0.08)
        R(-30, 6, 60, 84, c1)
        for i in range(1, 4):
            R(-30, 6 + i * 21, 60, 1.5, (0.1, 0.05, 0.03))
        R(-30, 6, 2, 84, (0.1, 0.05, 0.03))
        R(0, 6, 1.5, 84, (0.1, 0.05, 0.03))
        R(-30, 40, 60, 18, (0.95, 0.75, 0.2) if kind == "choc" else (0.7, 0.15, 0.2))
    elif kind == "candy":
        E(0, 42, 20, 20, (0.95, 0.4, 0.6))
        T((-18, 42), (-44, 60), (-44, 24), (0.95, 0.75, 0.2))
        T((18, 42), (44, 60), (44, 24), (0.95, 0.75, 0.2))
    elif kind == "wafer":
        R(-36, 22, 72, 30, (0.9, 0.7, 0.3))
        for i in range(9):
            R(-36 + i * 8, 22, 1.5, 30, (0.6, 0.4, 0.15))
    elif kind in ("notebook", "bind"):
        R(-28, 4, 56, 84, (0.2, 0.4, 0.8) if kind == "notebook" else (0.8, 0.3, 0.3))
        R(-28, 4, 8, 84, DK)
        R(-12, 52, 34, 18, W)
        for i in range(4):
            R(-12, 20 + i * 8, 34, 1.5, W)
        if kind == "bind":
            for i in range(8):
                E(-28, 12 + i * 10, 4, 4, (0.8, 0.8, 0.85))
    elif kind == "pen":
        R(-5, 4, 10, 62, (0.2, 0.4, 0.9))
        R(-5, 66, 10, 26, (0.1, 0.2, 0.55))
        T((-5, 4), (5, 4), (0, -4), DK)
    elif kind == "pencil":
        R(-6, 18, 12, 66, (1.0, 0.85, 0.2))
        T((-6, 18), (6, 18), (0, 2), (0.9, 0.7, 0.45))
        R(-6, 84, 12, 10, (0.95, 0.5, 0.6))
    elif kind == "eraser":
        R(-30, 26, 60, 38, (0.95, 0.5, 0.6))
        R(-30, 26, 20, 38, (0.2, 0.4, 0.8))
    elif kind == "sharp":
        R(-22, 26, 44, 34, (0.5, 0.52, 0.58))
        E(8, 43, 8, 8, DK)
    elif kind == "ruler":
        R(-44, 36, 88, 22, (0.92, 0.86, 0.5))
        for i in range(12):
            R(-40 + i * 7, 50, 1.5, 8 if i % 2 else 12, DK)
    elif kind == "geom":
        R(-38, 14, 76, 62, (0.72, 0.74, 0.8))
        R(-38, 56, 76, 6, (0.5, 0.52, 0.6))
        T((-20, 20), (6, 20), (-20, 54), (0.9, 0.9, 0.5))
        E(20, 38, 12, 12, (0.9, 0.9, 0.95))
    elif kind == "hl":
        R(-10, 0, 20, 66, (1.0, 0.95, 0.2))
        R(-10, 66, 20, 24, (0.95, 0.5, 0.1))
        T((-10, 0), (10, 0), (0, -9), (1.0, 0.95, 0.2))
    elif kind == "glue":
        R(-14, 0, 28, 62, W)
        R(-14, 44, 28, 18, (0.2, 0.5, 0.9))
        R(-12, 62, 24, 24, (0.9, 0.3, 0.3))
    elif kind == "calc":
        R(-26, 0, 52, 86, (0.2, 0.2, 0.25))
        R(-20, 62, 40, 18, (0.55, 0.85, 0.6))
        for i in range(4):
            for j in range(4):
                E(-15 + i * 10, 8 + j * 11, 3.5, 3.5, (0.8, 0.8, 0.85))
    else:   # print / printc / copy / lam
        R(-36, 12, 72, 38, (0.78, 0.78, 0.82))
        R(-24, 50, 48, 34, W)
        for i in range(3):
            R(-18, 58 + i * 8, 36, 1.5, (0.5, 0.5, 0.55))
        R(-26, 18, 52, 6, DK)
        if kind == "printc":
            E(-20, 36, 5, 5, (0.9, 0.2, 0.2))
            E(-8, 36, 5, 5, (0.2, 0.7, 0.3))
            E(4, 36, 5, 5, (0.2, 0.4, 0.9))
        if kind == "lam":
            R(-24, 50, 48, 6, (0.7, 0.9, 1.0))


class UI:
    def __init__(self):
        self.buttons = []
        self.W, self.H = C.WIN_W, C.WIN_H
        self.mx = self.my = 0
        self.ox = self.oy = 0

    # ---------------------------------------------------------- basics
    def begin(self, W, H, mx, my):
        self.W, self.H, self.mx, self.my = W, H, mx, my
        self.ox, self.oy = (W - 1280) / 2.0, (H - 720) / 2.0
        self.buttons = []

    def hit(self, mx, my):
        for x, y, w, h, key in reversed(self.buttons):
            if x <= mx <= x + w and y <= my <= y + h:
                return key
        return None

    def over(self, x, y, w, h):
        return x <= self.mx <= x + w and y <= self.my <= y + h

    def btn(self, key, x, y, w, h, label, kind="accent", enabled=True, size=18):
        base = KIND[kind] if enabled else (0.25, 0.27, 0.32)
        if enabled and self.over(x, y, w, h):
            base = tuple(min(1.0, c + 0.14) for c in base)
        gfx.rrect2d(x + 2, y + 3, w, h, (0, 0, 0), 0.35, 8)
        gfx.rrect2d(x, y, w, h, base, 1.0, 8)
        gfx.text2d(x + w / 2, y + h / 2 + (6 if size == 18 else 4), label, size,
                   TEXT if enabled else (0.55, 0.57, 0.62), center=True)
        if enabled:
            self.buttons.append((x, y, w, h, key))

    def panel(self, x, y, w, h, alpha=0.82, color=PANEL, r=10):
        gfx.rrect2d(x, y, w, h, color, alpha, r)
        gfx.rroutline2d(x, y, w, h, (1, 1, 1), 0.12, r, 1.5)

    def label(self, x, y, s, size=18, color=TEXT, **kw):
        gfx.text2d(x, y, s, size, color, **kw)

    def wrap(self, x, y, s, width, size=18, color=TEXT, lh=24):
        for i, ln in enumerate(textwrap.wrap(s, width)):
            gfx.text2d(x, y + i * lh, ln, size, color)
        return y + lh * len(textwrap.wrap(s, width))

    def dim(self, a=0.55):
        gfx.rect2d(0, 0, self.W, self.H, (0.02, 0.03, 0.06), a)

    # ----------------------------------------------------------- HUD
    def draw_hud(self, g):
        W, H = self.W, self.H
        p = g.player
        # crosshair
        cx, cy = W / 2, H / 2
        gfx.line2d(cx - 8, cy, cx - 3, cy, (1, 1, 1), 0.9, 2)
        gfx.line2d(cx + 3, cy, cx + 8, cy, (1, 1, 1), 0.9, 2)
        gfx.line2d(cx, cy - 8, cx, cy - 3, (1, 1, 1), 0.9, 2)
        gfx.line2d(cx, cy + 3, cx, cy + 8, (1, 1, 1), 0.9, 2)
        # location and activity
        self.panel(16, 16, 350, 78)
        gfx.rrect2d(16, 16, 6, 78, ACCENT, 1.0, 3)
        self.label(34, 38, "CURRENT LOCATION", 10, DIM)
        self.label(34, 62, g.location["name"], 18, TEXT)
        self.label(34, 84, "Activity: " + g.activity(), 12, (0.8, 0.9, 1.0))
        self._minimap(g)
        # status panel
        lines = g.status_lines()
        if lines:
            h = 34 + 24 * len(lines)
            x = W - 316
            self.panel(x, 182, 300, h)
            self.label(x + 14, 204, "STATUS", 10, DIM)
            for i, (k, v) in enumerate(lines):
                self.label(x + 14, 228 + i * 24, k + ":", 12, DIM)
                self.label(x + 96, 228 + i * 24, v[:30], 12, TEXT)
        # book card
        if g.look_book and not g.lib.carried:
            b = g.look_book.d
            x, y = W - 336, H / 2 - 80
            self.panel(x, y, 320, 190, 0.88)
            gfx.rrect2d(x + 14, y + 14, 56, 76, b["color"], 1.0, 4)
            self.label(x + 86, y + 34, b["title"][:22], 18, ACCENT)
            self.label(x + 86, y + 58, b["author"][:26], 12, DIM)
            self.label(x + 86, y + 78, "Book ID: " + b["id"], 12, TEXT)
            self.label(x + 14, y + 118, "Availability: ", 12, DIM)
            self.label(x + 100, y + 118, "Available", 12, (0.4, 1.0, 0.5))
            self.label(x + 14, y + 140, "Shelf: Computer Science", 12, DIM)
            self.label(x + 14, y + 162, "Press E to pick up this book", 12, TEXT)
        # carried item
        if g.lib.carried:
            b = g.lib.carried.d
            self.panel(W - 336, H - 118, 320, 60, 0.85)
            gfx.rrect2d(W - 324, H - 110, 30, 44, b["color"], 1.0, 3)
            self.label(W - 284, H - 90, "Carrying: " + b["title"][:20], 12, TEXT)
            self.label(W - 284, H - 70, "[R] read   [G] put back   [E] issue at desk", 10, DIM)
        elif g.canteen.has_tray:
            self.panel(W - 336, H - 118, 320, 60, 0.85)
            self.label(W - 322, H - 90, "Carrying: food tray", 12, TEXT)
            self.label(W - 322, H - 70, "Sit at a canteen table and press E", 10, DIM)
        # prompt
        if g.prompt:
            s = g.prompt[0]
            w = gfx.text_width(s, 18) + 62
            x, y = W / 2 - w / 2, H - 92
            self.panel(x, y, w, 44, 0.88)
            gfx.rrect2d(x + 8, y + 8, 28, 28, ACCENT, 1.0, 6)
            self.label(x + 22, y + 28, "E", 18, (0.1, 0.1, 0.1), center=True)
            self.label(x + 46, y + 28, s.replace("Press E to ", "").capitalize() if s.startswith("Press E to ") else s, 18)
        # eating bar
        if g.canteen.eating > 0:
            gfx.rrect2d(W / 2 - 150, H - 150, 300, 22, (0, 0, 0), 0.6, 6)
            gfx.rrect2d(W / 2 - 148, H - 148, 296 * (1 - g.canteen.eating / 9.0), 18, GREENC, 1.0, 5)
            self.label(W / 2, H - 156, "Eating...", 12, TEXT, center=True)
        # dialog
        if g.dialog:
            sp, tx, _ = g.dialog
            self.panel(W / 2 - 360, H - 210, 720, 96, 0.9)
            self.label(W / 2 - 340, H - 182, sp, 18, ACCENT)
            self.wrap(W / 2 - 340, H - 156, tx, 80, 12, TEXT, 20)
        # toasts
        for i, (tx, ttl) in enumerate(g.toasts[-4:]):
            a = min(1.0, ttl)
            w = gfx.text_width(tx, 18) + 40
            self.panel(W / 2 - w / 2, 22 + i * 52, w, 40, 0.85 * a)
            self.label(W / 2, 48 + i * 52, tx, 18, TEXT, alpha=a, center=True)
        # help
        if g.show_help:
            lines = ["WASD  Move        Mouse  Look", "Shift  Run         Space  Jump",
                     "E  Interact       Q  Stand up", "R  Read book      G  Put book back",
                     "I  Issued books   H  Hide help", "ESC  Pause"]
            self.panel(16, H - 16 - 22 * len(lines) - 14, 270, 22 * len(lines) + 14, 0.7)
            for i, ln in enumerate(lines):
                self.label(28, H - 16 - 22 * len(lines) + 14 + i * 22, ln, 12, TEXT)

    def _minimap(self, g):
        W = self.W
        x0, y0, S = W - 166, 16, 150
        gfx.rrect2d(x0 - 4, y0 - 4, S + 8, S + 8, PANEL, 0.85, 8)
        gfx.rect2d(x0, y0, S, S, (0.28, 0.5, 0.28), 1.0)
        bx0, bx1, bz0, bz1 = C.BOUNDS

        def mp(wx, wz):
            return x0 + (wx - bx0) / (bx1 - bx0) * S, y0 + (wz - bz0) / (bz1 - bz0) * S
        for (a, b, c_, d), col in MAP_RECTS:
            ax, ay = mp(a, b)
            cx, cy = mp(c_, d)
            gfx.rect2d(max(x0, ax), max(y0, ay), min(x0 + S, cx) - max(x0, ax), min(y0 + S, cy) - max(y0, ay), col, 1.0)
        p = g.player
        px, pz = mp(p.x, p.z)
        fx, fz = p.forward2d()
        rx, rz = -fz, fx
        gfx.tri2d((px + fx * 8, pz + fz * 8), (px - fx * 4 + rx * 4.5, pz - fz * 4 + rz * 4.5),
                  (px - fx * 4 - rx * 4.5, pz - fz * 4 - rz * 4.5), (1, 1, 0.2))
        self.label(x0 + S / 2, y0 + S + 18, "CAMPUS MAP", 10, DIM, center=True)

    # ----------------------------------------------------- welcome/pause
    def draw_welcome(self, g, loading=False):
        W, H = self.W, self.H
        self.dim(0.62 if not loading else 1.0)
        cx = W / 2
        gfx.stroke2d(C.UNIVERSITY, cx, 150, 44, ACCENT, 1.0, 3.5, True)
        self.label(cx, 195, "3D  STUDENT  LIFE  SIMULATION", 24, TEXT, center=True)
        if loading:
            self.label(cx, H / 2 + 20, "Building the campus ... please wait", 18, DIM, center=True)
            return
        self.panel(cx - 420, 230, 840, 300, 0.85)
        left = ["W A S D  -  walk", "Mouse  -  look around", "Shift  -  run", "Space  -  jump", "E  -  interact / open / sit",
                "Q  -  stand up from a seat"]
        right = ["R  -  read carried book", "G  -  put book back", "I  -  issued books list",
                 "H  -  show / hide help", "ESC  -  pause", "F11  -  full screen"]
        self.label(cx - 390, 266, "CONTROLS", 12, DIM)
        for i, s in enumerate(left):
            self.label(cx - 390, 300 + i * 28, s, 18)
        for i, s in enumerate(right):
            self.label(cx + 20, 300 + i * 28, s, 18)
        self.label(cx, 500, "Scan your ID at the gate, ask the teacher for permission to enter class, talk to friends, take the exam, borrow books, order food.",
                   12, DIM, center=True)
        self.btn("start", cx - 140, 560, 280, 56, "START  (Enter)", "accent")

    def draw_pause(self, g):
        W, H = self.W, self.H
        self.dim(0.6)
        cx = W / 2
        self.panel(cx - 220, H / 2 - 170, 440, 340, 0.92)
        gfx.stroke2d("PAUSED", cx, H / 2 - 100, 38, ACCENT, 1.0, 3.0, True)
        self.label(cx, H / 2 - 50, "Press ESC to resume", 12, DIM, center=True)
        self.btn("resume", cx - 130, H / 2 - 20, 260, 52, "Resume", "green")
        self.btn("help", cx - 130, H / 2 + 46, 260, 52, "Show / hide controls", "gray")
        self.btn("quit", cx - 130, H / 2 + 112, 260, 44, "Quit", "red")

    # ------------------------------------------------------- exam paper
    def draw_exam(self, g):
        ex = g.exam
        ox, oy = self.ox, self.oy
        self.dim(0.6)
        px, py, pw, ph = ox + 290, oy + 16, 700, 688
        gfx.rrect2d(px + 6, py + 8, pw, ph, (0, 0, 0), 0.4, 6)
        gfx.rrect2d(px, py, pw, ph, (0.98, 0.97, 0.93), 1.0, 6)
        ink = (0.1, 0.1, 0.16)
        gfx.stroke2d(C.UNIVERSITY, px + pw / 2, py + 52, 26, (0.1, 0.2, 0.5), 1.0, 2.5, True)
        self.label(px + pw / 2, py + 82, "END SEMESTER EXAMINATION  -  COMPUTER GRAPHICS (CS-304)", 12, ink, center=True)
        self.label(px + 30, py + 110, "Time Allowed: %d minutes     Maximum Marks: 30     Name: ____________" % C.EXAM_MINUTES, 12, ink)
        mm, ss = divmod(max(0, int(ex.time_left)), 60)
        col = REDC if ex.time_left < 120 else (0.1, 0.4, 0.2)
        self.label(px + pw - 30, py + 138, "Time left: %02d:%02d" % (mm, ss), 18, col, right=True)
        gfx.line2d(px + 30, py + 150, px + pw - 30, py + 150, ink, 1.0, 1.5)
        if ex.stage == "submitted" or ex.stage == "collected":
            gfx.stroke2d("ANSWER SHEET SUBMITTED", px + pw / 2, py + 270, 30, (0.1, 0.5, 0.25), 1.0, 3.0, True)
            self.label(px + pw / 2, py + 320, "Your paper has been handed over to the invigilator.", 18, ink, center=True)
            self.label(px + pw / 2, py + 370, "Marks obtained:  %d / 30" % (ex.score or 0), 24, (0.1, 0.2, 0.5), center=True)
            self.label(px + pw / 2, py + 410, "(auto-evaluated)", 12, (0.4, 0.4, 0.45), center=True)
            self.btn("close_exam", px + pw / 2 - 110, py + 480, 220, 52, "Close", "green")
            return
        i = ex.page
        q = C.EXAM_QUESTIONS[i]
        self.label(px + 30, py + 188, "Question %d of %d" % (i + 1, len(C.EXAM_QUESTIONS)), 12, (0.45, 0.45, 0.5))
        self.label(px + pw - 30, py + 188, "[%d marks]" % q["marks"], 12, (0.45, 0.45, 0.5), right=True)
        self.wrap(px + 30, py + 222, "Q%d. %s" % (i + 1, q["q"]), 62, 18, ink, 26)
        if q["ans"] == "text":
            bx, by = px + 30, py + 300
            gfx.rrect2d(bx, by, pw - 60, 70, (1, 1, 1), 1.0, 6)
            gfx.rroutline2d(bx, by, pw - 60, 70, (0.2, 0.4, 0.8), 1.0, 6, 2.0)
            cur = "|" if int(g.time * 2) % 2 == 0 else ""
            self.label(bx + 14, by + 42, ex.text[-62:] + cur, 18, ink)
            self.label(bx, by + 96, "Type your answer using the keyboard.", 12, (0.45, 0.45, 0.5))
        else:
            for k, o in enumerate(q["opts"]):
                bx, by = px + 30, py + 296 + k * 62
                sel = ex.answers[i] == k
                hov = self.over(bx, by, pw - 60, 50)
                gfx.rrect2d(bx, by, pw - 60, 50, (0.86, 0.95, 0.88) if sel else (0.93, 0.94, 0.97) if not hov else (0.86, 0.9, 1.0), 1.0, 8)
                gfx.rroutline2d(bx, by, pw - 60, 50, GREENC if sel else (0.6, 0.65, 0.78), 1.0, 8, 2.0)
                gfx.ellipse2d(bx + 28, by + 25, 11, 11, (1, 1, 1))
                gfx.ellipse2d(bx + 28, by + 25, 11, 11, (0.5, 0.55, 0.7), 0.0)
                if sel:
                    gfx.ellipse2d(bx + 28, by + 25, 7, 7, GREENC)
                self.label(bx + 56, by + 31, "%s)  %s" % ("ABCD"[k], o), 18, ink)
                self.buttons.append((bx, by, pw - 60, 50, ("opt", k)))
        # navigation
        ny = py + ph - 74
        self.btn("prev", px + 30, ny, 110, 46, "< Prev", "gray", i > 0)
        self.btn("next", px + 150, ny, 110, 46, "Next >", "blue", i < len(C.EXAM_QUESTIONS) - 1)
        for k in range(len(C.EXAM_QUESTIONS)):
            done = (ex.answers[k] is not None) if C.EXAM_QUESTIONS[k]["ans"] != "text" else bool(ex.text)
            gfx.ellipse2d(px + 300 + k * 30, ny + 23, 11, 11, GREENC if done else (0.7, 0.7, 0.75))
            if k == i:
                gfx.ellipse2d(px + 300 + k * 30, ny + 23, 5, 5, (1, 1, 1))
            self.buttons.append((px + 289 + k * 30, ny + 12, 22, 22, ("page", k)))
        self.btn("submit", px + pw - 240, ny, 210, 46, "Submit Paper", "green")
        self.btn("close_exam", px + pw - 330, ny, 80, 46, "Close", "gray", size=12)

    # ---------------------------------------------------- canteen app
    def draw_canteen(self, g):
        self._store(g, g.canteen, "canteen")

    def draw_shop(self, g):
        self._store(g, g.shop, "shop")

    def _store(self, g, c, kind):
        shop = kind == "shop"
        menu = [(n, p_) for n, p_, *_ in C.SHOP_ITEMS] if shop else C.MENU
        ox, oy = self.ox, self.oy
        self.dim(0.62)
        X, Y, Wd, Ht = ox + 40, oy + 24, 1200, 672
        self.panel(X, Y, Wd, Ht, 0.96, (0.08, 0.1, 0.17), 14)
        gfx.rrect2d(X, Y, Wd, 62, (0.12, 0.45, 0.68) if shop else (0.9, 0.42, 0.1), 1.0, 14)
        gfx.stroke2d("TUCK SHOP" if shop else "UNI CANTEEN", X + 24, Y + 44, 30, (1, 1, 1), 1.0, 3.0)
        self.label(X + 290, Y + 40, "Chips, biscuits, chocolates, stationery and printing - pay - collect at the counter"
                   if shop else "Order fresh food - pay - collect at the counter", 12, (1, 0.95, 0.85))
        self.btn("close_canteen", X + Wd - 110, Y + 10, 96, 42, "Close", "gray", size=12)
        friends = g.friends_here()
        if friends and c.stage == "menu":
            self.btn("picks", X + Wd - 330, Y + 10, 206, 42, "Ask friends (%d)" % len(friends), "blue", size=12)
        o = c.order
        if c.stage == "menu":
            if shop:
                self._shop_cards(X, Y, c)
            else:
                self._cards(X, Y, c)
            if g.show_picks and friends:
                self._picks(g, X, Y, c, kind, friends, menu)
        elif c.stage == "pay":
            self._pay(X, Y, c)
        elif c.stage == "processing":
            self.label(X + 460, Y + 300, "Processing payment" + "." * (int(g.time * 3) % 4), 24, TEXT, center=True)
            gfx.rrect2d(X + 260, Y + 340, 400, 16, (0, 0, 0), 0.5, 6)
            gfx.rrect2d(X + 262, Y + 342, 396 * min(1.0, c.proc_t / 1.8), 12, ACCENT, 1.0, 5)
        elif c.stage == "paid":
            ccx, ccy = X + 460, Y + 220
            gfx.ellipse2d(ccx, ccy, 56, 56, GREENC)
            gfx.line2d(ccx - 26, ccy, ccx - 8, ccy + 20, (1, 1, 1), 1.0, 7)
            gfx.line2d(ccx - 8, ccy + 20, ccx + 28, ccy - 20, (1, 1, 1), 1.0, 7)
            gfx.stroke2d("PAYMENT SUCCESSFUL", ccx, ccy + 120, 32, TEXT, 1.0, 3.0, True)
            self.label(ccx, ccy + 160, "(simulated payment - no real money was used)", 12, DIM, center=True)
            self.label(ccx, ccy + 205, "Order number", 12, DIM, center=True)
            gfx.stroke2d(o["no"], ccx, ccy + 250, 40, ACCENT, 1.0, 3.5, True)
            self.btn("track", ccx - 130, ccy + 285, 260, 52, "Track my order", "accent")
        elif c.stage == "status":
            self._status(X, Y, c, g)
        self._bill(X, Y, c, menu)

    def _picks(self, g, X, Y, c, kind, friends, menu):
        x, y, w = X + 24, Y + 78, 850
        h = 90 + 62 * len(friends[:4])
        self.panel(x, y, w, h, 0.98, (0.1, 0.14, 0.24), 12)
        self.label(x + 20, y + 34, "Your friends are discussing what to take ...", 18, ACCENT)
        for k, f in enumerate(friends[:4]):
            ry = y + 56 + k * 62
            i = g.friend_pick(f, kind)
            nm, pr = menu[i]
            gfx.ellipse2d(x + 44, ry + 24, 20, 20, (0.3, 0.5, 0.8))
            self.label(x + 44, ry + 31, f.name[:1], 18, TEXT, center=True)
            self.label(x + 80, ry + 20, f.name, 12, (0.5, 1.0, 0.7))
            self.label(x + 80, ry + 40, "\"I'd like %s - it is only %s!\"" % (nm, money(pr)), 18, TEXT)
            self.btn(("fadd", i), x + w - 190, ry + 6, 170, 38, "Add to cart", "green", size=12)
        self.btn("picks", x + w - 100, y + 8, 84, 30, "Hide", "gray", size=12)

    def _shop_cards(self, X, Y, c):
        for t, name in enumerate(C.SHOP_TABS):
            self.btn(("tab", t), X + 24 + t * 150, Y + 72, 140, 34, name, "blue" if c.tab == t else "gray", size=12)
        items = [(i, it) for i, it in enumerate(C.SHOP_ITEMS) if it[2] == c.tab]
        for n, (i, (nm, pr, _, icon, step)) in enumerate(items[:10]):
            cx0 = X + 24 + (n % 5) * 170
            cy0 = Y + 114 + (n // 5) * 256
            hov = self.over(cx0, cy0, 156, 244)
            gfx.rrect2d(cx0, cy0, 156, 244, (0.15, 0.2, 0.32) if hov else PANEL2, 1.0, 12)
            gfx.ellipse2d(cx0 + 78, cy0 + 60, 52, 52, (0.2, 0.27, 0.42))
            shop_icon(icon, cx0 + 78, cy0 + 96, 78)
            self.label(cx0 + 78, cy0 + 128, nm, 12 if len(nm) > 12 else 18, TEXT, center=True)
            self.label(cx0 + 78, cy0 + 158, money(pr) + (" / page" if step > 1 else ""), 18 if step > 1 else 24, ACCENT, center=True)
            q = c.cart.get(i, 0)
            self.btn(("add", i), cx0 + 18, cy0 + 184, 120, 38, "Add %d pages" % step if step > 1 else ("Add to cart" if not q else "Add more"),
                     "green", size=12)
            if q:
                gfx.ellipse2d(cx0 + 138, cy0 + 18, 15, 15, REDC)
                self.label(cx0 + 138, cy0 + 24, str(q), 12, TEXT, center=True)

    def _cards(self, X, Y, c):
        for i, (nm, pr) in enumerate(C.MENU):
            cx0 = X + 24 + (i % 5) * 170
            cy0 = Y + 84 + (i // 5) * 290
            hov = self.over(cx0, cy0, 156, 270)
            gfx.rrect2d(cx0, cy0, 156, 270, (0.15, 0.2, 0.32) if hov else PANEL2, 1.0, 12)
            gfx.ellipse2d(cx0 + 78, cy0 + 72, 62, 62, (0.2, 0.27, 0.42))
            food.draw_icon(i, cx0 + 78, cy0 + 108, 96)
            self.label(cx0 + 78, cy0 + 158, nm, 18, TEXT, center=True)
            self.label(cx0 + 78, cy0 + 192, money(pr), 24, ACCENT, center=True)
            q = c.cart.get(i, 0)
            self.btn(("add", i), cx0 + 18, cy0 + 214, 120, 38, "Add to cart" if not q else "Add more", "green", size=12)
            if q:
                gfx.ellipse2d(cx0 + 138, cy0 + 18, 15, 15, REDC)
                self.label(cx0 + 138, cy0 + 24, str(q), 12, TEXT, center=True)

    def _pay(self, X, Y, c):
        self.label(X + 460, Y + 130, "Choose a payment method", 24, TEXT, center=True)
        self.label(X + 460, Y + 156, "This is a simulation only", 12, DIM, center=True)
        for k, (m, desc) in enumerate((("UPI", "Pay with any UPI app"), ("Card", "Debit / credit card"),
                                       ("Cash at counter", "Pay while collecting"))):
            by = Y + 190 + k * 92
            sel = c.method == m
            gfx.rrect2d(X + 210, by, 500, 76, (0.14, 0.3, 0.2) if sel else PANEL2, 1.0, 12)
            gfx.rroutline2d(X + 210, by, 500, 76, GREENC if sel else (0.4, 0.45, 0.6), 1.0, 12, 2.5)
            self.label(X + 240, by + 34, m, 18, TEXT)
            self.label(X + 240, by + 58, desc, 12, DIM)
            self.buttons.append((X + 210, by, 500, 76, ("method", m)))
        self.btn("pay", X + 210, Y + 480, 330, 56, "Pay " + money(c.total()), "green", bool(c.method))
        self.btn("back_menu", X + 556, Y + 480, 154, 56, "Back", "gray")

    def _status(self, X, Y, c, g):
        o = c.order
        steps = ["Received", "Preparing", "Ready", "Collected"]
        cur = steps.index(o["status"])
        self.label(X + 460, Y + 130, "Order " + o["no"], 24, ACCENT, center=True)
        for k, s in enumerate(steps):
            sx = X + 190 + k * 190
            if k < 3:
                gfx.line2d(sx, Y + 220, sx + 190, Y + 220, GREENC if k < cur else (0.35, 0.4, 0.5), 1.0, 5)
            gfx.ellipse2d(sx, Y + 220, 20, 20, GREENC if k <= cur else (0.35, 0.4, 0.5))
            self.label(sx, Y + 270, s, 12, TEXT if k <= cur else DIM, center=True)
        frac = min(1.0, o["age"] / c.prep) if o["status"] != "Collected" else 1.0
        gfx.rrect2d(X + 190, Y + 320, 570, 18, (0, 0, 0), 0.5, 7)
        gfx.rrect2d(X + 192, Y + 322, 566 * frac, 14, ACCENT, 1.0, 6)
        if c.noun == "shop":
            msg = {"Received": "Order received at the counter.", "Preparing": "The shopkeeper is packing your items ...",
                   "Ready": "Your items are READY! Walk to the counter and press E to collect them.",
                   "Collected": "Collected! Open your bag with B."}[o["status"]]
        else:
            msg = {"Received": "Order received by the kitchen.", "Preparing": "The cooks are preparing your food ...",
                   "Ready": "Your order is READY! Walk to the counter and press E to collect it.",
                   "Collected": "You collected the order. Find a table and enjoy your meal!"}[o["status"]]
        self.label(X + 460, Y + 380, msg, 18, TEXT, center=True)
        if o["status"] != "Collected":
            self.label(X + 460, Y + 410, "Estimated wait: %d s" % max(0, int(c.prep - o["age"])), 12, DIM, center=True)
        self.btn("close_canteen", X + 330, Y + 460, 260, 52, "Close and walk to counter", "accent")
        if o["status"] == "Collected":
            self.btn("new_order", X + 330, Y + 526, 260, 46, "Place another order", "gray")

    def _bill(self, X, Y, c, menu=None):
        menu = menu or C.MENU
        bx, by, bw = X + 900, Y + 80, 280
        self.panel(bx, by, bw, 572, 0.9, PANEL2, 12)
        o = c.order
        show_order = c.stage in ("paid", "status") and o
        items = o["items"] if show_order else c.cart
        self.label(bx + 16, by + 32, "FINAL BILL" if show_order else "YOUR CART", 18, ACCENT)
        if show_order:
            self.label(bx + 16, by + 54, "%s   (%s)" % (o["no"], o["method"]), 12, DIM)
        if not items:
            self.label(bx + bw / 2, by + 150, "Cart is empty", 18, DIM, center=True)
            self.label(bx + bw / 2, by + 176, "Add items to start", 12, DIM, center=True)
        for k, (i, q) in enumerate(list(items.items())[:7]):
            ry = by + 74 + k * 52
            nm, pr = menu[i]
            self.label(bx + 16, ry + 18, nm[:20], 18 if len(nm) < 15 else 12, TEXT)
            self.label(bx + 16, ry + 38, "%s x %d = %s" % (money(pr), q, money(pr * q)), 12, DIM)
            if c.stage == "menu":
                self.btn(("dec", i), bx + 178, ry + 8, 28, 28, "-", "gray", size=12)
                self.btn(("add", i), bx + 212, ry + 8, 28, 28, "+", "gray", size=12)
                self.btn(("rem", i), bx + 246, ry + 8, 28, 28, "x", "red", size=12)
            else:
                self.label(bx + bw - 16, ry + 22, "x%d" % q, 18, TEXT, right=True)
        sub = o["subtotal"] if show_order else c.subtotal()
        gst = o["gst"] if show_order else c.gst()
        tot = o["total"] if show_order else c.total()
        ty = by + 450
        gfx.line2d(bx + 14, ty - 20, bx + bw - 14, ty - 20, (1, 1, 1), 0.25, 1.5)
        self.label(bx + 16, ty, "Subtotal", 12, DIM)
        self.label(bx + bw - 16, ty, money(sub), 12, TEXT, right=True)
        self.label(bx + 16, ty + 22, "GST (5%)", 12, DIM)
        self.label(bx + bw - 16, ty + 22, money(gst), 12, TEXT, right=True)
        self.label(bx + 16, ty + 54, "TOTAL", 18, TEXT)
        self.label(bx + bw - 16, ty + 54, money(tot), 24, ACCENT, right=True)
        if c.stage == "menu":
            self.btn("checkout", bx + 16, by + 512, bw - 32, 46, "Checkout", "green", bool(c.cart))

    def draw_bag(self, g):
        ox, oy = self.ox, self.oy
        self.dim(0.55)
        X, Y, Wd, Ht = ox + 340, oy + 110, 600, 500
        self.panel(X, Y, Wd, Ht, 0.95, PANEL, 14)
        gfx.stroke2d("MY BAG", X + 28, Y + 52, 30, ACCENT, 1.0, 3.0)
        self.btn("close_bag", X + Wd - 110, Y + 14, 94, 40, "Close", "gray", size=12)
        rows = list(g.bag.items())
        if g.lib.carried:
            rows.insert(0, ("Library book: " + g.lib.carried.d["title"], 1))
        for b in g.lib.issued:
            rows.append(("Issued book: " + b.d["title"], 1))
        if not rows:
            self.label(X + Wd / 2, Y + 230, "Your bag is empty.", 18, DIM, center=True)
            self.label(X + Wd / 2, Y + 260, "Buy things at the tuck shop or issue a library book.", 12, DIM, center=True)
        for k, (nm, q) in enumerate(rows[:12]):
            self.label(X + 30, Y + 100 + k * 30, nm[:42], 18)
            self.label(X + Wd - 30, Y + 100 + k * 30, "x%d" % q, 18, ACCENT, right=True)

    # ------------------------------------------------- chat and ID card
    def draw_chat(self, g):
        c = g.chat
        if not c:
            return
        W, H = self.W, self.H
        n = len(c["options"])
        h = 120 + n * 50
        x, y, w = W / 2 - 400, H - h - 20, 800
        self.panel(x, y, w, h, 0.93, PANEL, 14)
        gfx.rrect2d(x, y, 8, h, ACCENT if c["kind"] == "teacher" else GREENC, 1.0, 4)
        self.label(x + 26, y + 32, c["name"], 24, ACCENT if c["kind"] == "teacher" else (0.5, 1.0, 0.7))
        self.label(x + w - 20, y + 30, "Teacher" if c["kind"] == "teacher" else "Friend", 12, DIM, right=True)
        self.wrap(x + 26, y + 62, c["reply"], 86, 18, TEXT, 24)
        for i, (label, key) in enumerate(c["options"]):
            by = y + 110 + i * 50
            bx = x + 20
            hov = self.over(bx, by, w - 40, 42)
            gfx.rrect2d(bx, by, w - 40, 42, (0.2, 0.28, 0.45) if hov else PANEL2, 1.0, 8)
            self.label(bx + 16, by + 27, "%d   %s" % (i + 1, label), 18, TEXT)
            self.buttons.append((bx, by, w - 40, 42, ("chat", key)))
        self.label(x + w - 20, y + h - 8, "ESC to close", 10, DIM, right=True)

    def draw_idcard(self, g):
        ox, oy = self.ox, self.oy
        self.dim(0.6)
        cx, cy = self.W / 2, self.H / 2
        self.label(cx, cy - 250, "GATE SECURITY - ID CARD READER", 18, DIM, center=True)
        x, y, w, h = cx - 260, cy - 200, 520, 330
        gfx.rrect2d(x + 6, y + 8, w, h, (0, 0, 0), 0.4, 18)
        gfx.rrect2d(x, y, w, h, (0.96, 0.97, 1.0), 1.0, 18)
        gfx.rrect2d(x, y, w, 70, (0.08, 0.2, 0.5), 1.0, 18)
        gfx.rect2d(x, y + 40, w, 30, (0.08, 0.2, 0.5))
        gfx.stroke2d(C.UNIVERSITY, x + w / 2, y + 48, 30, (1, 0.9, 0.5), 1.0, 3.0, True)
        self.label(x + w / 2, y + 66, "STUDENT IDENTITY CARD", 12, (0.85, 0.9, 1.0), center=True)
        gfx.rrect2d(x + 24, y + 96, 120, 150, (0.75, 0.82, 0.95), 1.0, 8)
        gfx.ellipse2d(x + 84, y + 150, 30, 30, (0.55, 0.62, 0.8))
        gfx.ellipse2d(x + 84, y + 232, 50, 40, (0.55, 0.62, 0.8))
        ink = (0.1, 0.1, 0.18)
        editing = not g.id_ok and g.scan_t is None
        self.label(x + 164, y + 112, "Name", 12, (0.4, 0.4, 0.5))
        bx = x + 164
        gfx.rrect2d(bx, y + 120, 330, 34, (1, 1, 1), 1.0, 6)
        gfx.rroutline2d(bx, y + 120, 330, 34, (0.2, 0.4, 0.8) if editing else (0.7, 0.7, 0.8), 1.0, 6, 2.0)
        cur = "|" if editing and int(g.time * 2) % 2 == 0 else ""
        self.label(bx + 10, y + 144, g.id_name + cur, 18, ink)
        self.label(x + 164, y + 182, "ID No:  " + C.STUDENT_ID, 18, ink)
        self.label(x + 164, y + 210, "Course:  " + C.COURSE, 12, ink)
        self.label(x + 164, y + 232, "Valid till:  June 2030", 12, ink)
        for k in range(38):
            gfx.rect2d(x + 164 + k * 8.6, y + 250, 2 + (k * 7 % 4), 36, ink)
        # scanning laser and result
        if g.scan_t is not None:
            f = min(1.0, g.scan_t / 2.2)
            if not g.id_ok:
                gfx.rect2d(x, y + 70 + (h - 70) * f - 2, w, 4, (1.0, 0.1, 0.1), 0.85)
                self.label(cx, y + h + 40, "Scanning" + "." * (int(g.time * 4) % 4), 24, (1.0, 0.8, 0.3), center=True)
            else:
                gfx.rrect2d(x, y, w, h, (0.1, 0.7, 0.3), 0.18, 18)
                self.label(cx, y + h + 40, "ACCESS GRANTED - the gate is opening", 24, (0.4, 1.0, 0.5), center=True)
        else:
            self.btn("scan", cx - 120, y + h + 20, 240, 50, "Scan ID Card (Enter)", "green")
            self.label(cx, y + h + 90, "Type your name, then scan. ESC to cancel.", 12, DIM, center=True)

    # --------------------------------------------------- library panels
    def draw_issued(self, g):
        ox, oy = self.ox, self.oy
        lib = g.lib
        self.dim(0.55)
        X, Y, Wd, Ht = ox + 200, oy + 110, 880, 500
        self.panel(X, Y, Wd, Ht, 0.95, PANEL, 14)
        gfx.stroke2d("ISSUED BOOKS", X + 30, Y + 54, 30, ACCENT, 1.0, 3.0)
        self.btn("close_issued", X + Wd - 110, Y + 14, 94, 40, "Close", "gray", size=12)
        for k, h in enumerate(("Title", "Book ID", "Issued", "Due", "Status")):
            self.label(X + (30, 330, 430, 550, 670)[k], Y + 96, h, 12, DIM)
        gfx.line2d(X + 24, Y + 106, X + Wd - 24, Y + 106, (1, 1, 1), 0.2, 1.5)
        issued = lib.issued
        if not issued:
            self.label(X + Wd / 2, Y + 230, "No books issued yet.", 18, DIM, center=True)
            self.label(X + Wd / 2, Y + 260, "Pick a book from a shelf and issue it at the librarian's desk.", 12, DIM, center=True)
        near = g.near_return()
        for k, b in enumerate(issued):
            ry = Y + 120 + k * 64
            self.label(X + 30, ry + 28, b.d["title"][:26], 18)
            self.label(X + 330, ry + 28, b.d["id"], 12)
            self.label(X + 430, ry + 28, b.issue_date.strftime("%d %b %Y"), 12)
            self.label(X + 550, ry + 28, b.due.strftime("%d %b %Y"), 12)
            self.label(X + 670, ry + 28, "Not returned", 12, (1.0, 0.8, 0.3))
            self.btn(("ret", b.d["id"]), X + 770, ry + 6, 90, 40, "Return", "green", near, size=12)
        if issued and not near:
            self.label(X + 30, Y + Ht - 24, "Go to the BOOK RETURN counter in the library to return books.", 12, (1.0, 0.8, 0.3))

    def draw_receipt(self, g):
        b = g.lib.receipt
        self.dim(0.55)
        cx, cy = self.W / 2, self.H / 2
        self.panel(cx - 280, cy - 190, 560, 380, 0.96, PANEL, 14)
        gfx.ellipse2d(cx, cy - 120, 32, 32, GREENC)
        gfx.line2d(cx - 15, cy - 120, cx - 4, cy - 108, (1, 1, 1), 1.0, 5)
        gfx.line2d(cx - 4, cy - 108, cx + 17, cy - 134, (1, 1, 1), 1.0, 5)
        gfx.stroke2d("BOOK ISSUED", cx, cy - 56, 30, TEXT, 1.0, 3.0, True)
        rows = [("Title", b.d["title"]), ("Author", b.d["author"][:34]), ("Book ID", b.d["id"]),
                ("Issue date", b.issue_date.strftime("%d %b %Y")), ("Return by", b.due.strftime("%d %b %Y")),
                ("Return status", "Not returned yet")]
        for i, (k, v) in enumerate(rows):
            self.label(cx - 240, cy - 12 + i * 28, k, 12, DIM)
            self.label(cx - 110, cy - 12 + i * 28, v, 12, TEXT)
        self.btn("ok_receipt", cx - 90, cy + 140, 180, 44, "OK", "green")

    def draw_book_open(self, g):
        b = g.lib.carried.d
        cx, cy = self.W / 2, self.H / 2
        self.dim(0.35)
        gfx.rrect2d(cx - 330, cy - 220, 660, 440, (0.4, 0.28, 0.16), 1.0, 10)
        gfx.rrect2d(cx - 318, cy - 208, 312, 416, (0.98, 0.96, 0.9), 1.0, 6)
        gfx.rrect2d(cx + 6, cy - 208, 312, 416, (0.98, 0.96, 0.9), 1.0, 6)
        ink = (0.15, 0.15, 0.2)
        self.label(cx - 162, cy - 150, b["title"], 18, ink, center=True)
        self.label(cx - 162, cy - 120, b["author"][:34], 12, (0.4, 0.4, 0.45), center=True)
        gfx.rrect2d(cx - 230, cy - 90, 136, 190, b["color"], 1.0, 6)
        for i, ln in enumerate(b["lines"]):
            self.label(cx - 162, cy + 0 + i * 24, ln, 12, (1, 1, 0.9), center=True)
        for i, ln in enumerate(b["excerpt"]):
            self.label(cx + 28, cy - 140 + i * 30, ln, 12 if i else 18, ink)
        self.label(cx, cy + 240, "Press R to close the book", 12, TEXT, center=True)
'''

# ======================================================================
# SECTION: game
# ======================================================================
_SOURCES['game'] = r'''"""Game: window callbacks, input, interaction logic, NPC population and the render loop."""
import math
import random
import sys

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

from . import config as C
from . import board, gfx
from .human import Human
from .player import Player
from .systems import Canteen, Exam, Lecture, Library, Shop, draw_cover
from .ui import UI, money
from .world import World

SHIFT_KEYS = (112, 113)   # freeglut GLUT_KEY_SHIFT_L / SHIFT_R
GUARD_LINES = ["Good morning! Welcome to Global Tech University. Walk straight to the Academic Block.",
               "The Library is on the left, the Examination Hall on the right and the Canteen is east of the main road.",
               "Your Computer Graphics class is on the ground floor of the Academic Block. Don't be late!"]


class Game:
    def __init__(self):
        self.W, self.H = C.WIN_W, C.WIN_H
        self.mx = self.my = 0
        self.keys = set()
        self.shift = False
        self.state = "welcome"        # welcome, play, paused
        self.ui_mode = None           # None, exam, canteen, issued, receipt
        self.loaded = False
        self.ready_to_load = False
        self.time = 0.0
        self.last_ms = 0
        self.ui = UI()
        self.player = Player(C.SPAWN[0], C.SPAWN[1], C.SPAWN[2])
        self.toasts, self.dialog = [], None
        self.prompt = None
        self.look_book = None
        self.show_help = True
        self.skip_motion = 0
        self.fullscreen = False
        self.location = dict(name="Main University Gate", zone="outside", key="outside")
        self.humans, self.talkers = [], []
        self.guard_i = 0
        self.id_ok = False
        self.id_name = C.STUDENT_NAME
        self.scan_t = None
        self.permit_enter = False
        self.permit_leave = False
        self.was_inside = False
        self.chat = None
        self.hint_lib = False
        self.hint_cg = False
        self.followers = []          # friends who were asked to come along
        self.trail = []              # breadcrumbs of the player's path; followers walk along it
        self.bag = {}
        self.show_picks = False
        self.chatter, self.chatter_t, self.chat_zone = [], 0.0, None

    # ================================================================ setup
    def setup(self):
        gfx.init_gl()
        gfx.load_textures()
        gfx.build_sky()
        self.world = World()
        self.world.build()
        self.lecture = Lecture(self.world)
        self.exam = Exam(self.world)
        self.lib = Library(self.world)
        self.canteen = Canteen(self.world)
        self.shop = Shop(self.world)
        self.populate()
        self.loaded = True

    def populate(self):
        rnd = random.Random(5)
        w = self.world
        frac = {"class": 0.62, "exam": 0.62, "library": 0.6, "canteen": 0.45}
        for s in w.seats:
            k = s["kind"]
            if s.get("mine"):
                continue                      # the player's own seat stays free
            if k not in frac or (not s.get("fixed") and rnd.random() > frac[k]):
                continue
            h = Human(s["x"], s["z"], s["yaw"], seed=rnd.random(), zone=s["zone"])
            if k == "class":
                cyc = [("look", rnd.uniform(3, 6)), ("write", rnd.uniform(5, 10)), ("sit", rnd.uniform(2, 4)),
                       ("look", rnd.uniform(3, 5)), ("write", rnd.uniform(4, 8))]
                if rnd.random() < 0.25:
                    cyc.insert(2, ("raise", 2.2))
            elif k == "exam":
                cyc = [("write", rnd.uniform(10, 25)), ("sit", rnd.uniform(2, 5))]
                s["paper"] = "on_desk"
            elif k == "library":
                cyc = [("read", rnd.uniform(10, 20)), ("write", rnd.uniform(5, 9)), ("look", 3.0)]
            else:
                cyc = [("eat", rnd.uniform(6, 10)), ("sit", rnd.uniform(2, 4))]
            h.set_cycle(cyc, rnd)
            if k != "exam":
                h.name = s.get("fixed") or rnd.choice(C.NAMES)
            s["npc"] = h
            self.humans.append(h)
        # staff
        gx, gz, gy = w.anchors["guard"]
        guard = Human(gx, gz, gy, role="guard", seed=3, zone="outside")
        guard.state = "guard"
        lx, lz, ly = w.anchors["librarian"]
        libn = Human(lx, lz, ly, seed=12, zone="library")
        libn.set_cycle([("stand", 7.0), ("talk", 3.0)], rnd)
        cx, cz, cy = w.anchors["canteen"]["cashier"]
        cash = Human(cx, cz, cy, seed=13, zone="canteen")
        cash.set_cycle([("stand", 6.0), ("talk", 3.0)], rnd)
        self.humans += [guard, libn, cash, self.lecture.teacher, self.exam.inv]
        for kx, kz, ky in w.anchors["canteen"]["cooks"]:
            c = Human(kx, kz, ky, seed=rnd.random(), zone="canteen")
            c.state = "cook"
            self.humans.append(c)
        self.lecture.teacher.name = C.TEACHER_NAME
        kx, kz, ky = w.anchors["shop"]["keeper"]
        keeper = Human(kx, kz, ky, seed=44, zone="shop")
        keeper.set_cycle([("stand", 6.0), ("talk", 3.0)], rnd)
        self.humans.append(keeper)
        self.talkers = [(guard, "Security Guard", "guard", 3.2), (libn, "Librarian", "librarian", 3.2),
                        (cash, "Cashier", "cashier", 3.2), (keeper, "Shopkeeper", "shopkeeper", 3.6),
                        (self.lecture.teacher, "Teacher", "teacher", 4.0)]

        def walker(path, zone, speed, k=0):
            h = Human(path[0][0], path[0][1], 0, seed=rnd.random(), zone=zone)
            h.name = rnd.choice(C.NAMES)
            h.set_path(path, speed, True)
            h.pi = rnd.randrange(len(path))
            h.x, h.z = path[h.pi]
            self.humans.append(h)

        for sp in (1.2, 1.4, 1.1):
            walker([(-22, -38.0), (22, -38.0)], "academic", sp)
        walker([(-6, -28), (-6, -34), (3, -34), (3, -28)], "academic", 1.0)
        for sp in (1.3, 1.6, 1.2):
            walker([(-48, -24.6), (48, -24.6)], "outside", sp)
        for sp in (1.3, 1.5, 1.1):
            walker([(5.0, 68), (5.0, -16)], "outside", sp)
        walker([(-18, 14), (-12, 19), (-18, 25), (-24, 19)], "outside", 0.9)
        walker([(-24, 30), (-8, 30), (-8, 8), (-24, 8)], "outside", 1.0)
        for i in range(3):
            walker([(-78, 4), (-38, 4), (-38, 44), (-78, 44)], "outside", 2.4 + i * 0.3)
        walker([(14, 40), (14, 56), (30, 56)], "outside", 1.2)
        walker([(5, 9), (19, 9)], "outside", 1.4)
        walker([(21.5, 9), (30.5, 9)], "canteen", 0.9)
        walker([(-58, -44.25), (-42.5, -44.25), (-42.5, -40.75), (-58, -40.75), (-60.9, -40.75), (-60.9, -44.25)], "library", 0.8)

        def group(cx, cz, n, r):
            for i in range(n):
                a = i / n * 2 * math.pi
                x, z = cx + r * math.cos(a), cz + r * math.sin(a)
                yaw = math.degrees(math.atan2(cx - x, -(cz - z)))
                h = Human(x, z, yaw, seed=rnd.random(), zone="outside")
                h.name = rnd.choice(C.NAMES)
                h.set_cycle([("talk", rnd.uniform(3, 6)), ("stand", rnd.uniform(1, 3))], rnd)
                self.humans.append(h)
        group(20, -25.2, 3, 0.8)
        group(-20, -24.2, 3, 0.8)
        group(-12, 30, 3, 0.8)
        group(14, 12, 2, 0.7)
        group(-44, -24.3, 2, 0.7)

    # ============================================================== helpers
    def toast(self, s, ttl=3.2):
        self.toasts.append([s, ttl])

    def say(self, who, text, ttl=6.0):
        self.dialog = (who, text, ttl)

    def set_ui(self, mode):
        self.ui_mode = mode
        self.update_capture()

    @property
    def captured(self):
        return self.state == "play" and self.ui_mode is None

    def update_capture(self):
        if self.captured:
            glutSetCursor(GLUT_CURSOR_NONE)
            glutWarpPointer(self.W // 2, self.H // 2)
            self.skip_motion = 2
        else:
            glutSetCursor(GLUT_CURSOR_LEFT_ARROW)

    def start(self):
        self.state = "play"
        self.update_capture()
        self.toast("Welcome to " + C.UNIVERSITY + "! Scan your ID card at the reader beside the gate.", 6.0)

    def activity(self):
        p = self.player
        if p.sitting:
            k = p.sitting["kind"]
            if k == "class":
                return "Attending lecture"
            if k == "exam":
                return {"seated": "Seated in the exam hall", "waiting": "Waiting for question paper",
                        "delivered": "Question paper received", "writing": "Writing the examination",
                        "submitted": "Paper submitted", "collected": "Paper submitted"}.get(self.exam.stage, "Sitting")
            if k == "library":
                return "Reading in the library"
            if k == "canteen":
                return "Eating a meal" if self.canteen.eating > 0 else "Sitting at a canteen table"
            return "Sitting"
        if self.lib.carried:
            return "Carrying a library book"
        if self.canteen.has_tray:
            return "Carrying a food tray"
        if p.moving:
            return "Running" if p.running else "Walking"
        return "Standing"

    def status_lines(self):
        out = []
        p = self.player
        if not self.id_ok:
            out.append(("Task", "Scan ID card at the gate"))
        if self.location["key"] == "cg" or (p.sitting and p.sitting["kind"] == "class"):
            out.append(("Lecture", self.lecture.topic["title"]))
        if self.exam.stage != "none" and self.location["key"] == "exam":
            out.append(("Exam", self.exam.status()))
        if self.lib.carried:
            out.append(("Book", self.lib.carried.d["title"]))
        if self.lib.issued:
            out.append(("Issued", "%d book(s)" % len(self.lib.issued)))
        if self.canteen.count():
            out.append(("Cart", "%d items  %s" % (self.canteen.count(), money(self.canteen.total()))))
        if self.canteen.active:
            out.append(("Order", "%s  %s" % (self.canteen.order["no"], self.canteen.order["status"])))
        if self.shop.count():
            out.append(("Cart", "%d lines  %s" % (self.shop.count(), money(self.shop.total()))))
        if self.shop.active:
            out.append(("Order", "%s  %s" % (self.shop.order["no"], self.shop.order["status"])))
        if self.followers:
            out.append(("Friends", "%d with you" % len(self.followers)))
        if self.bag:
            out.append(("Bag", "%d item(s)  [B]" % sum(self.bag.values())))
        if self.world.light_on.get(self.location["key"], True) is False:
            out.append(("Lights", "OFF"))
        return out

    def near_return(self):
        px, pz = self.world.anchors["return_pt"]
        p = self.player
        return self.location["zone"] == "library" and math.hypot(p.x - px, p.z - pz) < 2.8

    # ============================================================ interaction
    def sit(self, seat):
        self.player.sit(seat)
        seat["taken"] = True
        if seat["kind"] == "exam":
            self.exam.player_sat(seat)
        self.toast("You sat down. Press Q to stand up.")
        self.friends_sit(seat)

    def stand(self):
        p = self.player
        if p.sitting and not p.anim:
            p.sitting["taken"] = False
            p.stand(self.world)
            self.set_ui(None)
            self.release_friends()

    def compute_interaction(self):
        p, w = self.player, self.world
        self.prompt, self.look_book = None, None
        fx, fz = p.forward2d()
        cands = []

        def facing(tx, tz, mind=1.0):
            vx, vz = tx - p.x, tz - p.z
            d = math.hypot(vx, vz)
            if d < mind:
                return True, d
            return (vx * fx + vz * fz) / d > 0.3, d

        if p.sitting:
            if p.anim:
                return
            s = p.sitting
            k = s["kind"]
            if k == "exam":
                st = self.exam.stage
                if st == "seated":
                    cands.append((0, "Press E to start the examination", self.exam.start))
                elif st == "waiting":
                    cands.append((0, "The invigilator is bringing your question paper...", None))
                elif st in ("delivered", "writing"):
                    cands.append((0, "Press E to open the question paper", self.open_exam))
                else:
                    cands.append((0, "Press Q to stand up and leave the hall", None))
            elif k == "canteen":
                c = self.canteen
                if c.has_tray:
                    cands.append((0, "Press E to put the tray on the table", lambda: self.put_tray(s)))
                elif c.eating > 0:
                    cands.append((0, "Enjoy your meal...", None))
                elif c.tray_on_table and not c.tray_on_table["eaten"] and (c.tray_on_table["x"], c.tray_on_table["z"]) == tuple(s["desk"]):
                    cands.append((0, "Press E to eat your food", c.start_eating))
            elif k == "library" and self.lib.carried:
                cands.append((0, "Press R to read the book", None))
            if k in ("class", "library", "canteen"):
                near = [(math.hypot(h.x - p.x, h.z - p.z), h) for h in self.humans
                        if h.name and h.role == "student" and h.zone == self.location["zone"]]
                near = [t for t in near if t[0] < 2.3]
                if near:
                    h = min(near, key=lambda t: t[0])[1]
                    cands.append((0, "Press E to talk to your friend", lambda h=h: self.open_chat(h, "friend")))
            if not cands:
                cands.append((0, "Press Q to stand up", None))
            self.prompt = (cands[0][1], cands[0][2])
            return
        for d in w.doors:
            if abs(d.y - p.y) > 2.5:
                continue
            cx, cz = d.center()
            ok, dist = facing(cx, cz, 1.2)
            if ok and dist < 2.7:
                if d.locked and not d.is_open:
                    if d.kind == "cg":
                        if self.location["key"] == "cg":
                            cands.append((dist, "Press E to ask the teacher's permission to leave", self.ask_leave))
                        else:
                            cands.append((dist, "Press E to knock and ask the teacher's permission to enter", self.ask_enter))
                    else:
                        cands.append((dist, "The gate is closed - scan your ID card at the reader first", None))
                else:
                    cands.append((dist, "Press E to %s %s" % ("close" if d.is_open else "open", d.label), d.toggle))
        for s in w.seats:
            if s["npc"] or s["taken"] or abs(s["y"] - p.y) > 1.5:
                continue
            ok, dist = facing(s["x"], s["z"], 0.9)
            if ok and dist < 1.7:
                txt = {"class": "Press E to sit with your friends" if s.get("mine") else "Press E to sit and attend the lecture", "exam": "Press E to sit at this exam desk",
                       "library": "Press E to sit and read", "canteen": "Press E to sit"}.get(s["kind"], "Press E to sit")
                cands.append((dist + 0.4, txt, lambda s=s: self.sit(s)))
        for sw in w.switches:
            if abs(sw["y"] - p.y) > 1.5:
                continue
            dist = math.hypot(sw["x"] - p.x, sw["z"] - p.z)
            if dist < 1.6:
                on = w.light_on.get(sw["key"], True)
                cands.append((dist + 0.2, "Press E to switch %s the lights" % ("off" if on else "on"),
                              lambda k=sw["key"]: self.toggle_lights(k)))
        for h, name, kind, rng in self.talkers:
            dist = math.hypot(h.x - p.x, h.z - p.z)
            if dist < rng and h.zone == self.location["zone"] and facing(h.x, h.z, 1.0)[0]:
                act = (lambda h=h: self.open_chat(h, "teacher")) if kind == "teacher" else (lambda k=kind: self.talk(k))
                cands.append((dist + 0.3, "Press E to talk to the " + name.lower(), act))
        for h in self.humans:
            if h.name and h.role == "student" and h.zone == self.location["zone"]:
                dist = math.hypot(h.x - p.x, h.z - p.z)
                if dist < 2.8 and abs(h.y - p.y) < 1.5 and facing(h.x, h.z, 1.0)[0]:
                    cands.append((dist + 0.5, "Press E to talk to your friend", lambda h=h: self.open_chat(h, "friend")))
        if not self.id_ok:
            rx, rz = w.anchors["reader"]
            dist = math.hypot(rx - p.x, rz - p.z)
            if dist < 2.8:
                cands.append((dist, "Press E to scan your ID card", self.open_id))
        zone = self.location["zone"]
        if zone == "library":
            ex, ey, ez = p.eye()
            fwd = p.forward()
            lib = self.lib
            if not lib.carried:
                b = lib.target((ex, ey, ez), fwd) or lib.nearest(p.x, p.z, fx, fz)
                self.look_book = b
                if b:
                    cands.append((0.1, "Press E to pick up '%s'" % b.d["title"], lambda b=b: self.pick_book(b)))
            else:
                ix, iz = w.anchors["issue_pt"]
                if math.hypot(p.x - ix, p.z - iz) < 2.6:
                    cands.append((0.1, "Press E to issue '%s'" % lib.carried.d["title"], self.issue_book))
            if lib.issued and self.near_return():
                cands.append((0.2, "Press E to return a book", lambda: self.set_ui("issued")))
        if zone == "canteen":
            ox, oz = w.anchors["canteen"]["order_pt"]
            if math.hypot(p.x - ox, p.z - oz) < 2.8 and not self.canteen.has_tray:
                c = self.canteen
                if c.order and c.order["status"] == "Ready":
                    cands.append((0.1, "Press E to collect order " + c.order["no"], self.collect_order))
                elif c.active:
                    cands.append((0.2, "Press E to check your order", self.open_canteen))
                else:
                    cands.append((0.2, "Press E to order food", self.open_canteen))
        if zone == "shop":
            ox, oz = w.anchors["shop"]["order_pt"]
            if math.hypot(p.x - ox, p.z - oz) < 2.8:
                sh = self.shop
                if sh.order and sh.order["status"] == "Ready":
                    cands.append((0.1, "Press E to collect your items " + sh.order["no"], self.collect_shop))
                elif sh.active:
                    cands.append((0.2, "Press E to check your shop order", self.open_shop))
                else:
                    cands.append((0.2, "Press E to shop at the tuck shop", self.open_shop))
        if cands:
            cands.sort(key=lambda c: c[0])
            self.prompt = (cands[0][1], cands[0][2])

    # ----------------------------------------------------------- actions
    def toggle_lights(self, key):
        self.world.light_on[key] = not self.world.light_on.get(key, True)
        self.toast("Lights switched " + ("on" if self.world.light_on[key] else "off"))

    def talk(self, kind):
        if kind == "guard":
            self.say("Security Guard", GUARD_LINES[self.guard_i % len(GUARD_LINES)])
            self.guard_i += 1
        elif kind == "librarian":
            self.say("Librarian", "Pick a book from the shelves, bring it to my desk and I will issue it. Return books at the Book Return counter.")
        elif kind == "shopkeeper":
            self.say("Shopkeeper", "Welcome to the tuck shop! Chips, biscuits, chocolates, all stationery and printing - come to the counter and press E.")
        elif kind == "cashier":
            self.say("Cashier", "Welcome to the canteen! Stand at the counter and press E to order.")
        else:
            self.lecture.next_topic()
            self.say("Teacher", "Good question! Let's move on to: " + self.lecture.topic["title"] + ".")

    # ---- ID card, permissions and conversations
    def open_id(self):
        self.scan_t = None
        self.set_ui("idcard")

    def begin_scan(self):
        if not self.id_name.strip():
            self.id_name = C.STUDENT_NAME
        if self.scan_t is None and not self.id_ok:
            self.scan_t = 0.0

    def grant_access(self):
        self.id_ok = True
        self.world.id_ok = True
        for d in (self.world.gate, self.world.gate.partner):
            d.locked = False
            d.target = 95.0
        self.toast("ACCESS GRANTED - Welcome to %s, %s!" % (C.UNIVERSITY, self.id_name.strip()), 5.0)

    def ask_enter(self):
        self.permit_enter = True
        self.say("Teacher", "You: 'May I come in, ma\'am?'   Teacher: 'Yes, come in and take a seat quickly.'")
        self.toast("Permission granted - you may enter the class.")

    def ask_leave(self):
        self.permit_leave = True
        self.say("Teacher", "You: 'May I leave the class, ma\'am?'   Teacher: 'Yes, you may go. Come back soon.'")
        self.toast("Permission granted - you may leave the class.")

    def update_locks(self, dt):
        d = self.world.cg_door
        p = self.player
        inside = self.location["key"] == "cg"
        cx, cz = d.center()
        if inside:
            self.was_inside = True
            d.locked = not self.permit_leave
            if not self.permit_leave and d.is_open and math.hypot(cx - p.x, cz - p.z) > 1.8:
                d.target = 0.0      # nobody leaves without permission: the door swings shut behind you
        else:
            if self.was_inside:
                self.was_inside = False
                self.permit_enter = self.permit_leave = False
                d.target = 0.0
            d.locked = not self.permit_enter
            if not self.permit_enter and d.is_open and math.hypot(cx - p.x, cz - p.z) > 1.8:
                d.target = 0.0

    def open_chat(self, h, kind):
        if kind == "teacher":
            reply = "Good morning! How can I help you?"
            opts = [("Good morning, ma'am! (greet)", "t_greet"), ("Could you explain this topic again?", "t_explain"),
                    ("Please move to the next topic", "t_next"), ("May I have permission to leave the class?", "t_leave"),
                    ("Thank you, ma'am. (end)", "end")]
        else:
            reply = random.choice(["Hey! Good to see you.", "Oh hi! What's up?", "Hello! Nice to see a friend here."])
            opts = [("Hi! How are you?", "f_hi"), ("What is the teacher explaining?", "f_topic"),
                    ("Let's go to the canteen together", "f_canteen"), ("Let's go to the tuck shop together", "f_shop"),
                    ("Have you borrowed any library books?", "f_books"),
                    ("You can stay here" if h in self.followers else "Come with me!", "f_stay" if h in self.followers else "f_follow"),
                    ("See you later! (end)", "end")]
        self.chat = dict(name=h.name or "Teacher", kind=kind, reply=reply, options=opts, who=h)
        self.set_ui("chat")

    def chat_choose(self, key):
        c = self.chat
        if not c:
            return
        if key == "end":
            self.chat = None
            self.set_ui(None)
        elif key == "t_greet":
            c["reply"] = "Good morning! Please be seated and follow the board."
        elif key == "t_explain":
            t = self.lecture.topic
            c["reply"] = "Sure. %s: %s." % (t["title"], "; ".join(t["lines"]))
        elif key == "t_next":
            self.lecture.next_topic()
            c["reply"] = "All right, let's move on to: " + self.lecture.topic["title"] + "."
        elif key == "t_leave":
            if self.location["key"] == "cg":
                self.permit_leave = True
                c["reply"] = "Yes, you may leave. Please come back soon."
                self.toast("Permission granted - you may leave the class.")
            else:
                c["reply"] = "You are not in my class right now, but you are always welcome to join."
        elif key == "f_hi":
            c["reply"] = random.choice(["I'm good, thanks! Ready for the lecture?", "Great! The dosa in the canteen was amazing today.",
                                        "A bit sleepy honestly - so many assignments!"])
        elif key == "f_topic":
            c["reply"] = "Today's topic is '%s'. It will be in the exam, so take notes!" % self.lecture.topic["title"]
        elif key == "f_canteen":
            self.start_follow(c["who"])
            c["reply"] = "Good idea, I'm hungry too! Lead the way to the canteen - I'll follow you."
            self.toast("%s is coming with you." % c["who"].name)
        elif key == "f_shop":
            self.start_follow(c["who"])
            c["reply"] = "Sure! I need some chips and a notebook. Let's go to the tuck shop - I'm right behind you."
            self.toast("%s is coming with you." % c["who"].name)
        elif key == "f_follow":
            self.start_follow(c["who"])
            c["reply"] = random.choice(["Sure, I'll come with you!", "Okay, lead the way!", "Let's go together!"])
            c["options"][5] = ("You can stay here", "f_stay")
            self.toast("%s is coming with you." % c["who"].name)
        elif key == "f_stay":
            self.stop_follow(c["who"])
            c["reply"] = "Okay, I'll wait here. Call me when you need me!"
            c["options"][5] = ("Come with me!", "f_follow")
        elif key == "f_books":
            c["reply"] = "I want '%s' from the library. Check the New Arrivals shelves!" % random.choice(C.BOOKS)["title"]

    def pick_book(self, b):
        if self.lib.pick(b):
            self.toast("Picked up: " + b.d["title"])

    def issue_book(self):
        r = self.lib.issue()
        if r == "limit":
            self.toast("Issue limit reached (3 books). Return a book first.")
        elif r:
            self.set_ui("receipt")

    def open_exam(self):
        if self.exam.open_paper():
            self.set_ui("exam")

    def open_canteen(self):
        c = self.canteen
        if c.order and c.order["status"] != "Collected":
            c.stage = "status"
        elif c.stage in ("paid", "status", "processing", "pay"):
            c.stage = "menu" if not c.cart else c.stage
            if c.stage in ("paid", "status"):
                c.stage = "menu"
        self.show_picks = False
        self.set_ui("canteen")

    def open_shop(self):
        s = self.shop
        if s.order and s.order["status"] != "Collected":
            s.stage = "status"
        elif s.stage in ("paid", "status"):
            s.stage = "menu"
        self.show_picks = False
        self.set_ui("shop")

    def collect_shop(self):
        items = self.shop.collect()
        if items:
            for i, q in items.items():
                nm = C.SHOP_ITEMS[i][0]
                self.bag[nm] = self.bag.get(nm, 0) + q
            self.toast("Collected your items - open your bag with B.")

    # ---- friends who come along
    def friends_here(self):
        z = self.location["zone"]
        return [h for h in self.followers if h.zone == z]

    def friend_pick(self, h, kind):
        if kind == "canteen":
            return C.CANTEEN_PICKS.get(h.name, sum(map(ord, h.name)) % len(C.MENU))
        names = [it[0] for it in C.SHOP_ITEMS]
        nm = C.SHOP_PICKS.get(h.name)
        return names.index(nm) if nm in names else sum(map(ord, h.name)) % 20

    def start_follow(self, h):
        if h in self.followers:
            return
        for s in self.world.seats:
            if s["npc"] is h:
                s["npc"] = None
        h.cycle, h.path, h.steps, h.seated = [], [], [], None
        h.world, h.avoid, h.following = self.world, True, True
        self.followers.append(h)

    def stop_follow(self, h):
        if h in self.followers:
            self.followers.remove(h)
        h.following, h.avoid = False, False
        if not h.seated:
            h.set_cycle([("stand", 5.0), ("talk", 3.0)])

    def trail_point(self, dist):
        acc, px, pz = 0.0, self.player.x, self.player.z
        for x, z in reversed(self.trail):
            acc += math.hypot(px - x, pz - z)
            if acc >= dist:
                return x, z
            px, pz = x, z
        return None

    def update_followers(self, dt):
        p, w = self.player, self.world
        if not self.trail or math.hypot(p.x - self.trail[-1][0], p.z - self.trail[-1][1]) > 0.4:
            self.trail.append((p.x, p.z))
            del self.trail[:-400]
        for i, h in enumerate(self.followers):
            if h.seated or h.steps:
                continue
            h.zone = w.locate(h.x, h.y + 0.5, h.z)["zone"]
            tgt = self.trail_point(1.7 + 0.95 * i)
            d = math.hypot(tgt[0] - h.x, tgt[1] - h.z) if tgt else 0.0
            if tgt and d > 0.25:
                sp = min(6.0, 2.0 + d * 1.3)
                h.stride = min(10.0, sp * 4.2)
                h.move_to(tgt[0], tgt[1], dt, sp)
            else:
                h.turn_toward(math.degrees(math.atan2(p.x - h.x, -(p.z - h.z))), dt, 200.0)
                h.state = "stand"
            h.y = w.floor_height(h.x, h.z, h.y)

    def friends_sit(self, seat):
        """When the player sits at a canteen / library table the friends find chairs at the same table."""
        if seat["kind"] not in ("canteen", "library") or not self.followers:
            return
        free = [s for s in self.world.seats if s["kind"] == seat["kind"] and not s["npc"] and not s["taken"]]
        free.sort(key=lambda s: (s["desk"] != seat["desk"], math.hypot(s["x"] - seat["x"], s["z"] - seat["z"])))
        for h in self.followers:
            if h.seated or h.steps or not free:
                continue
            s = free.pop(0)
            s["npc"] = h
            yaw = math.radians(s["yaw"])
            fx, fz = math.sin(yaw), -math.cos(yaw)
            h.steps = [("walk", s["x"] - fx * 0.75, s["z"] - fz * 0.75), ("walk", s["x"], s["z"]),
                       ("call", lambda h=h, s=s: self._friend_seated(h, s))]
            h.pending = s

    def _friend_seated(self, h, s):
        h.x, h.z, h.yaw, h.y = s["x"], s["z"], s["yaw"], s["y"]
        h.seated = s
        h.zone = s["zone"]
        h.pending = None
        h.set_cycle([("eat", 7.0), ("sit", 3.0)] if s["kind"] == "canteen" else [("read", 10.0), ("sit", 3.0)])

    def release_friends(self):
        for h in self.followers:
            s = h.seated or getattr(h, "pending", None)
            if s and s["npc"] is h:
                s["npc"] = None
            h.seated, h.pending = None, None
            h.steps, h.cycle = [], []
            h.state = "stand"

    def schedule_chatter(self, zone):
        fs = self.friends_here()[:3]
        if not fs:
            return
        kind = "canteen" if zone == "canteen" else "shop"
        menu = C.MENU if kind == "canteen" else [(n, p_) for n, p_, *_ in C.SHOP_ITEMS]
        lines = [(1.0, fs[0].name, "What should we take? I'm so hungry!" if kind == "canteen"
                  else "Let's get some snacks and stationery!")]
        for h in fs:
            nm = menu[self.friend_pick(h, kind)][0]
            lines.append((4.2, h.name, ("I'll have %s. What will you take?" if kind == "canteen"
                                        else "I want %s today. What about you?") % nm))
        lines.append((4.2, fs[0].name, "Tap 'Ask friends' on the order screen to add our picks!"))
        self.chatter, self.chatter_t = lines, 0.0

    def collect_order(self):
        if self.canteen.collect():
            self.toast("Order collected! Find a table and sit down.")

    def put_tray(self, seat):
        self.canteen.place_tray(seat)
        self.toast("Tray placed on the table.")

    # ============================================================== input
    def on_escape(self):
        if self.state == "welcome":
            return
        if self.ui_mode:
            if self.ui_mode == "receipt":
                self.on_button("ok_receipt")
            else:
                self.set_ui(None)
        elif self.state == "play":
            self.state = "paused"
            self.keys.clear()
            self.update_capture()
        elif self.state == "paused":
            self.state = "play"
            self.update_capture()

    def on_key(self, key, x, y):
        k = key.decode("latin-1") if isinstance(key, bytes) else key
        self.shift = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)
        lk = k.lower()
        if k == "\x1b":
            return self.on_escape()
        if self.state == "welcome":
            if k in ("\r", " "):
                self.start()
            return
        if self.state != "play":
            return
        if self.ui_mode == "exam" and self.exam.stage in ("delivered", "writing") and \
                C.EXAM_QUESTIONS[self.exam.page]["ans"] == "text":
            if k in ("\x08", "\x7f"):
                self.exam.text = self.exam.text[:-1]
            elif 32 <= ord(k) < 127 and len(self.exam.text) < 70:
                self.exam.text += k
            return
        if self.ui_mode == "idcard":
            if not self.id_ok and self.scan_t is None:
                if k in ("\x08", "\x7f"):
                    self.id_name = self.id_name[:-1]
                elif k == "\r":
                    self.begin_scan()
                elif 32 <= ord(k) < 127 and len(self.id_name) < 22:
                    self.id_name += k
            return
        if self.ui_mode == "chat":
            if self.chat and len(k) == 1 and k.isdigit() and 1 <= int(k) <= len(self.chat["options"]):
                self.chat_choose(self.chat["options"][int(k) - 1][1])
            return
        if self.ui_mode:
            return
        if lk in ("w", "a", "s", "d"):
            self.keys.add(lk)
        elif lk == "e":
            if self.prompt and self.prompt[1]:
                self.prompt[1]()
        elif lk == "q":
            self.stand()
        elif k == " ":
            self.player.jump_req = True
        elif lk == "r" and self.lib.carried:
            self.lib.reading = not self.lib.reading
        elif lk == "g" and self.lib.carried:
            self.lib.put_back()
            self.toast("Book put back on the shelf.")
        elif lk == "i":
            self.set_ui("issued")
        elif lk == "b":
            self.set_ui("bag")
        elif lk == "h":
            self.show_help = not self.show_help

    def on_key_up(self, key, x, y):
        k = key.decode("latin-1") if isinstance(key, bytes) else key
        self.shift = bool(glutGetModifiers() & GLUT_ACTIVE_SHIFT)
        self.keys.discard(k.lower())

    def on_special(self, key, x, y):
        if key in SHIFT_KEYS:
            self.shift = True
        elif key == 11:      # F11
            self.fullscreen = not self.fullscreen
            if self.fullscreen:
                glutFullScreen()
            else:
                glutReshapeWindow(C.WIN_W, C.WIN_H)
                glutPositionWindow(60, 40)

    def on_special_up(self, key, x, y):
        if key in SHIFT_KEYS:
            self.shift = False

    def on_mouse(self, button, st, x, y):
        self.mx, self.my = x, y
        if st != GLUT_DOWN or button != GLUT_LEFT_BUTTON:
            return
        if self.state == "welcome" and self.loaded:
            self.start()
            return
        k = self.ui.hit(x, y)
        if k is not None:
            self.on_button(k)

    def on_motion(self, x, y):
        self.mx, self.my = x, y
        if not self.captured:
            return
        cx, cy = self.W // 2, self.H // 2
        if x == cx and y == cy:
            return
        if self.skip_motion > 0:
            self.skip_motion -= 1
        else:
            self.player.look(x - cx, y - cy)
        glutWarpPointer(cx, cy)

    def on_button(self, key):
        ex, lib = self.exam, self.lib
        c = self.shop if self.ui_mode == "shop" else self.canteen
        if key == "start":
            self.start()
        elif key == "resume":
            self.on_escape()
        elif key == "help":
            self.show_help = not self.show_help
        elif key == "quit":
            try:
                glutLeaveMainLoop()
            except Exception:
                sys.exit(0)
        elif key in ("close_exam", "close_canteen", "close_issued", "close_bag"):
            self.set_ui(None)
        elif isinstance(key, tuple):
            t = key[0]
            if t == "opt":
                ex.answer(ex.page, key[1])
            elif t == "page":
                ex.page = key[1]
            elif t == "tab":
                c.tab = key[1]
            elif t == "fadd":
                c.add(key[1])
                self.toast("Added to your cart - friend's pick!")
            elif t == "add":
                c.add(key[1])
            elif t == "dec":
                c.dec(key[1])
            elif t == "rem":
                c.remove(key[1])
            elif t == "method":
                c.method = key[1]
            elif t == "chat":
                self.chat_choose(key[1])
            elif t == "ret":
                for b in lib.issued:
                    if b.d["id"] == key[1] and lib.return_book(b):
                        self.toast("Returned: " + b.d["title"] + " (back on the shelf)")
        elif key == "prev":
            ex.page = max(0, ex.page - 1)
        elif key == "next":
            ex.page = min(len(C.EXAM_QUESTIONS) - 1, ex.page + 1)
        elif key == "submit":
            ex.submit()
        elif key == "checkout":
            c.checkout()
        elif key == "pay":
            c.pay()
        elif key == "back_menu":
            c.stage = "menu"
        elif key == "track":
            c.stage = "status"
        elif key == "new_order":
            c.stage = "menu"
            c.method = None
        elif key == "ok_receipt":
            self.set_ui(None)
        elif key == "picks":
            self.show_picks = not self.show_picks
        elif key == "scan":
            self.begin_scan()
        elif key == "close_id":
            self.set_ui(None)

    # ============================================================== update
    def tick(self, _=0):
        glutTimerFunc(16, self.tick, 0)
        now = glutGet(GLUT_ELAPSED_TIME)
        dt = min(0.1, max(0.0, (now - self.last_ms) / 1000.0)) if self.last_ms else 0.016
        self.last_ms = now
        if not self.loaded:
            if self.ready_to_load:
                self.setup()
            glutPostRedisplay()
            return
        self.update(dt)
        glutPostRedisplay()

    def update(self, dt):
        if self.state != "paused":
            self.time += dt
            self.world.update(dt)
            self.lecture.update(dt)
            self.exam.update(dt)
            self.canteen.update(dt)
            self.shop.update(dt)
            for h in self.humans:
                if h is not self.lecture.teacher and h is not self.exam.inv:
                    h.update(dt)
        if self.state == "play":
            p = self.player
            p.update(dt, self.keys, self.shift, self.world, self.ui_mode is None)
            self.location = self.world.locate(p.x, p.y + 0.5, p.z)
            self.update_locks(dt)
            self.update_followers(dt)
            zone = self.location["zone"]
            if zone in ("canteen", "shop"):
                if self.chat_zone != zone and self.friends_here():
                    self.chat_zone = zone
                    self.schedule_chatter(zone)
            else:
                self.chat_zone, self.chatter = None, []
            if self.chatter and self.ui_mode is None:
                self.chatter_t += dt
                if self.chatter_t >= self.chatter[0][0]:
                    _, who, text = self.chatter.pop(0)
                    self.say(who, text, 4.2)
                    self.chatter_t = 0.0
            self.compute_interaction()
            if self.location["key"] == "cg" and not self.hint_cg:
                self.hint_cg = True
                self.toast("Your friends are at the last desk on the right - sit in the free middle seat and talk to them (E).", 7.0)
            if self.location["key"] == "library" and not self.hint_lib:
                self.hint_lib = True
                self.toast("Look at the coloured NEW ARRIVALS books in the middle aisle, then press E to pick one up.", 6.0)
            if self.scan_t is not None:
                self.scan_t += dt
                if self.scan_t >= 2.2 and not self.id_ok:
                    self.grant_access()
                if self.id_ok and self.scan_t > 3.6 and self.ui_mode == "idcard":
                    self.set_ui(None)
        for t in self.toasts:
            t[1] -= dt
        self.toasts = [t for t in self.toasts if t[1] > 0]
        if self.dialog:
            self.dialog = (self.dialog[0], self.dialog[1], self.dialog[2] - dt)
            if self.dialog[2] <= 0:
                self.dialog = None
        if self.state != "welcome":
            return
        self.location = self.world.locate(self.player.x, 0.5, self.player.z)

    # ============================================================== render
    def on_reshape(self, w, h):
        self.W, self.H = max(1, w), max(1, h)
        glViewport(0, 0, self.W, self.H)
        if self.captured:
            self.skip_motion = 2

    def display(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT)
        if not self.loaded:
            gfx.begin2d(self.W, self.H)
            self.ui.begin(self.W, self.H, self.mx, self.my)
            self.ui.draw_welcome(self, loading=True)
            gfx.end2d()
            glutSwapBuffers()
            self.ready_to_load = True
            return
        p, w = self.player, self.world
        zone = self.location["zone"]
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(C.FOV, self.W / float(self.H), C.NEAR, C.FAR)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        ex, ey, ez = p.eye()
        fx, fy, fz = p.forward()
        gluLookAt(ex, ey, ez, ex + fx, ey + fy, ez + fz, 0, 1, 0)
        gfx.draw_sky((ex, ey, ez), self.time)
        gfx.set_sun()
        w.draw_static()
        w.draw_shadows()
        w.draw_dynamic(zone, (ex, ez))
        hx, hz = p.forward2d()
        for h in self.humans:
            if h.zone != zone:
                continue
            dx, dz = h.x - ex, h.z - ez
            d = math.hypot(dx, dz)
            if d > 70 or (d > 2.5 and (dx * hx + dz * hz) / d < 0.25):
                continue
            h.draw(self.time)
        if zone == "academic" and abs(ex - self.lecture.cx) < 14 and ez < -38:
            board.draw_board(self.lecture.anchor, self.lecture.topic, self.lecture.t / C.TOPIC_PERIOD, self.time)
        if zone == "exam":
            self.exam.draw(self.time)
        if zone == "library":
            self.lib.draw(self.time, self.look_book)
        if zone == "canteen":
            self.canteen.draw(self.time)
        w.draw_glass()
        self.draw_first_person()
        gfx.begin2d(self.W, self.H)
        self.ui.begin(self.W, self.H, self.mx, self.my)
        if self.state == "welcome":
            self.ui.draw_welcome(self)
        else:
            if w.light_on.get(self.location["key"], True) is False and zone != "outside":
                gfx.rect2d(0, 0, self.W, self.H, (0, 0, 0), 0.42)
            self.ui.draw_hud(self)
            if self.lib.reading and self.lib.carried:
                self.ui.draw_book_open(self)
            if self.ui_mode == "exam":
                self.ui.draw_exam(self)
            elif self.ui_mode == "canteen":
                self.ui.draw_canteen(self)
            elif self.ui_mode == "issued":
                self.ui.draw_issued(self)
            elif self.ui_mode == "receipt":
                self.ui.draw_receipt(self)
            elif self.ui_mode == "shop":
                self.ui.draw_shop(self)
            elif self.ui_mode == "bag":
                self.ui.draw_bag(self)
            elif self.ui_mode == "chat":
                self.ui.draw_chat(self)
            elif self.ui_mode == "idcard":
                self.ui.draw_idcard(self)
            if self.state == "paused":
                self.ui.draw_pause(self)
        gfx.end2d()
        glutSwapBuffers()

    def draw_first_person(self):
        """Hands, carried book / tray drawn in camera space (walking sway animation)."""
        p = self.player
        if p.sitting and not self.lib.carried:
            return
        glClear(GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glLightfv(GL_LIGHT0, GL_POSITION, (0.3, 0.8, 0.6, 0.0))
        sw = math.sin(p.hand_phase) * 0.05 * p.bob_amp
        by = math.sin(p.bob * 2.0) * 0.012 * p.bob_amp
        if not p.sitting:
            for side, ph in ((-1, 1.0), (1, -1.0)):
                glPushMatrix()
                glTranslatef(side * 0.27, -0.33 + by, -0.40 + sw * ph)
                glRotatef(-10 * side, 0, 0, 1)
                glRotatef(-18, 1, 0, 0)
                gfx.box(-0.045, -0.045, -0.30, 0.045, 0.045, 0.05, (0.2, 0.42, 0.78))
                gfx.box(-0.04, -0.04, -0.38, 0.04, 0.04, -0.30, (0.92, 0.74, 0.60))
                glPopMatrix()
        if self.lib.carried:
            glPushMatrix()
            glTranslatef(0.20, -0.30 + by, -0.55)
            glRotatef(-25, 1, 0, 0)
            glRotatef(-12, 0, 1, 0)
            draw_cover(self.lib.carried.d)
            glPopMatrix()
        elif self.canteen.has_tray and self.canteen.order:
            glPushMatrix()
            glTranslatef(0.0, -0.32 + by, -0.62)
            glRotatef(-10, 1, 0, 0)
            self.canteen._tray(self.canteen.order["items"])
            glPopMatrix()
        glPopMatrix()


def run():
    game = Game()
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH | GLUT_STENCIL)
    glutInitWindowSize(C.WIN_W, C.WIN_H)
    glutInitWindowPosition(60, 40)
    glutCreateWindow(b"Global Tech University - 3D Student Life Simulation")
    glutDisplayFunc(game.display)
    glutReshapeFunc(game.on_reshape)
    glutKeyboardFunc(game.on_key)
    glutKeyboardUpFunc(game.on_key_up)
    glutSpecialFunc(game.on_special)
    glutSpecialUpFunc(game.on_special_up)
    glutMouseFunc(game.on_mouse)
    glutMotionFunc(game.on_motion)
    glutPassiveMotionFunc(game.on_motion)
    glutIgnoreKeyRepeat(1)
    glutTimerFunc(16, game.tick, 0)
    glutMainLoop()
'''

# ----------------------------------------------------------------------------- loader
class _Loader(importlib.abc.Loader):
    def create_module(self, spec):
        return None

    def exec_module(self, module):
        name = module.__spec__.name
        if name == "sim":
            return
        src = _SOURCES[name.split(".", 1)[1]]
        exec(compile(src, "<%s>" % name, "exec"), module.__dict__)


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "sim":
            spec = importlib.util.spec_from_loader("sim", _Loader(), is_package=True)
            spec.submodule_search_locations = []
            return spec
        if fullname.startswith("sim.") and fullname.split(".", 1)[1] in _SOURCES:
            return importlib.util.spec_from_loader(fullname, _Loader())
        return None


sys.meta_path.insert(0, _Finder())


def main():
    try:
        from sim.game import run  # type: ignore  (loaded by the import hook above)
    except ImportError as e:
        print("Missing dependency:", e)
        print("Install with:  pip install PyOpenGL PyOpenGL_accelerate")
        sys.exit(1)
    try:
        run()
    except Exception as e:
        if "NullFunctionError" in type(e).__name__ or "freeglut" in str(e).lower():
            print("GLUT / freeglut was not found - see the notes in the chat / README.")
        raise


if __name__ == "__main__":
    main()