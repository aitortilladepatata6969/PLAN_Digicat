# Esfera GPU (Pyglet + ModernGL) — Objetivo hex ~75 km

Proyecto modular con cache y auto-escala del wireframe a hexágonos de ~75 km.

## Estructura

```
esfera_gpu/
├─ app.py
├─ config.py
├─ requirements.txt
├─ shaders/
│  ├─ sphere.vert
│  ├─ sphere.frag
│  ├─ lines.vert
│  └─ lines.frag
├─ rendering/
│  ├─ context.py
│  ├─ camera.py
│  ├─ hud.py
│  ├─ draw_sphere.py
│  ├─ draw_lines.py
│  └─ labels.py
├─ geometry/
│  ├─ sphere_mesh.py
│  ├─ grid.py
│  ├─ polyhedra.py
│  ├─ dual_cache.py
│  └─ scale.py
└─ input/
   ├─ state.py
   └─ controls.py
```

## Instalación

```
pip install -r esfera_gpu/requirements.txt
```

## Ejecución

```
python esfera_gpu/app.py
```

## Controles

- Ratón: Izq=rotar, Rueda=zoom
- R: reset cámara
- W/M/P/L/G/H: toggles
- SPACE: ON/OFF rotación
- [ / ]: velocidad rotación
- Z / X: paso meridianos -/+
- C / V: paso paralelos -/+
- N / B: subdivisión -/+ (ahora con guardas y cache)
