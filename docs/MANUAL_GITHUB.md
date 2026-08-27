# Montaje rápido en GitHub y Streamlit

1. Crea en GitHub un repositorio público llamado `ecovision-rna` sin añadir archivos iniciales.
2. Descomprime el ZIP y abre una terminal dentro de `EcoVision_RNA_GitHub`.
3. Ejecuta:

```bash
git init
git branch -M main
git add .
git commit -m "Proyecto final EcoVision RNA"
git remote add origin https://github.com/samaelvaldivia/ecovision-rna.git
git push -u origin main
```

4. Entra en https://share.streamlit.io, conecta GitHub y selecciona:

- Repository: `samaelvaldivia/ecovision-rna`
- Branch: `main`
- Main file path: `app.py`
- Python: `3.12`

5. Espera la instalación de `requirements.txt` y abre la URL generada.
6. Reemplaza en README, CITATION y `docs/ENTREGA_MOODLE.txt` los textos `samaelvaldivia` y `TU-APP`.

Consulta el manual PDF para el procedimiento explicado, solución de errores y guion de video.

