# Utiliser une image Python légère
FROM python:3.9-slim

# Create a non-root user
RUN useradd -m appuser

# Définir le répertoire de travail
WORKDIR /app

# Copier les fichiers de dépendances
COPY requirements.txt .

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier tout le code du projet dans l'image
COPY . .

# Change ownership
RUN chown -R appuser:appuser /app

# Switch to the non-root user
USER appuser

# Exposer le port 5000 pour Flask
EXPOSE 5000

# Définir la variable d'environnement pour Flask
ENV FLASK_APP=app/main.py

# Commande de démarrage
CMD ["python", "app/main.py"]
