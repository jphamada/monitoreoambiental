# 🌿 Monitor Ambiental — Boletín Oficial Argentina

App Streamlit que monitorea normativa ambiental publicada en el Boletín Oficial a través de la base Infoleg del Ministerio de Justicia.

---

## Deploy en Streamlit Community Cloud (5 pasos)

### 1. Subir los archivos a GitHub

Creá un repositorio nuevo (puede ser privado) y subí estos tres archivos:

```
app.py
requirements.txt
README.md
```

### 2. Crear cuenta en Streamlit Community Cloud

Ingresá a [share.streamlit.io](https://share.streamlit.io) y conectá tu cuenta de GitHub.

### 3. Crear una nueva app

- Hacé clic en **"New app"**
- Seleccioná el repositorio y la rama (`main`)
- En **"Main file path"** ingresá `app.py`

### 4. Deploy

- Hacé clic en **"Deploy!"**
- Streamlit instala las dependencias automáticamente desde `requirements.txt`
- En menos de 2 minutos la app está disponible en una URL pública del tipo `https://tuusuario-monitor-ambiental.streamlit.app`

### 5. ¡Listo!

Compartí la URL. No requiere login ni instalación de nada.

---

## Uso de la app

| Acción | Descripción |
|--------|-------------|
| **Checkboxes de palabras clave** | Activá o desactivá cada término ambiental |
| **Opciones avanzadas** | Cambiá el rango de fechas o activá la base completa |
| **Buscar nuevas normas** | Descarga y filtra el CSV de Infoleg en tiempo real |
| **Filtro de texto** | Busca dentro de los resultados ya cargados |
| **Filtro por tipo** | Muestra solo Leyes, Decretos, Resoluciones, etc. |

### Fuentes de datos

- **CSV de muestreo** (por defecto): descarga rápida, ideal para pruebas
- **ZIP completo**: base actualizada mensualmente con toda la normativa nacional

La app guarda la fecha de última búsqueda en `st.session_state` (persiste mientras la sesión esté activa) y en un archivo `ultima_busqueda.json` (persiste entre reinicios del servidor si el entorno lo permite).

---

## Correr localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Palabras clave monitoreadas

`ambiente` · `residuos` · `biodiversidad` · `humedales` · `emisiones` · `bosques` · `energía renovable` · `cambio climático` · `contaminación` · `áreas protegidas`
