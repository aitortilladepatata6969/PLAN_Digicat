# -*- coding: utf-8 -*-
EARTH_RADIUS = 6371.0  # km
# Nivel inicial (se ajustará automáticamente con TARGET_HEX_EDGE_KM)
SUBDIV_INIT = 4

# Grid
MERIDIAN_STEP_INIT = 15
PARALLEL_STEP_INIT = 10

# Esfera
SEGMENTS_LAT = 48
SEGMENTS_LON = 96
LINE_SAMPLES = 160

# Apariencia
BG_COLOR = (0.0, 0.0, 0.0, 1.0)
SPHERE_COLOR = (0.85, 0.85, 0.85)
COLOR_MERIDIAN = (0.20, 0.60, 1.00)
COLOR_PARALLEL = (0.00, 0.80, 0.40)
COLOR_HIGHLIGHT = (1.00, 0.85, 0.10)
WIRE_COLOR = (1.0, 1.0, 1.0)
LINE_WIDTH = 2.0

LINES_OFFSET = 1.002

# Objetivo de tamaño del lado del hexágono (km)
TARGET_HEX_EDGE_KM = 75.0

# Tope práctico para evitar crashes por memoria
MAX_SUBDIV_LEVEL = 8
