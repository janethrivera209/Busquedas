Despliegue en Render — instrucciones rápidas

1) Asegúrate de haber commit/pusheado este repositorio a GitHub/GitLab/Bitbucket.

2) Archivos importantes añadidos en la raíz:
- `Procfile` — contiene: web: gunicorn flask_search.app:app --bind 0.0.0.0:$PORT
- `requirements.txt` — Flask y gunicorn
- `runtime.txt` — versión de Python sugerida

3) Pasos en Render (interfaz web):
- Login en https://render.com
- New -> Web Service
- Conecta tu repositorio donde has pushado este proyecto
- Branch: `main` (o la rama que uses)
- Build Command: `pip install -r requirements.txt`
- Start Command: deja vacío (Render detectará `Procfile`) o pon `gunicorn flask_search.app:app`
- Environment: Public (o Private según prefieras)
- Click Create Web Service

4) Variables de entorno opcionales:
- PORT: Render la setea automáticamente

5) Notas y troubleshooting
- Si Render falla en instalar dependencias, revisa el log y asegúrate de que `requirements.txt` está en la raíz.
- Si tu app espera bases de datos u otros servicios, configúralos desde la UI de Render.

6) Comandos rápidos para local si quieres probar lo mismo que Render:
```bash
python -m pip install -r requirements.txt
gunicorn flask_search.app:app -b 0.0.0.0:5603
```

Si quieres, puedo comitear y pushear estos archivos por ti (necesitaré permiso para ejecutar git push aquí). También puedo generar un pequeño `render.yaml` si quieres una creación infra-as-code más avanzada.
