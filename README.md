# Projet Cloud & DevOps 2026 - Plateforme de Diffusion

Ce projet couvre la mise en place d'une plateforme cloud-native de diffusion de contenu statique.
Elle est composée d'une application Flask, de ressources AKS (Kubernetes), Docker, et gérée via CI/CD (GitHub Actions).

## 🚀 Fonctionnalités

- API REST pour retourner des événements, actualités et FAQ.
- Health checks dynamiques (`/healthz`, `/readyz`).
- Système de cache en mémoire pour optimiser les appels vers Azure Blob Storage.
- L'application se replie automatiquement sur les fichiers locaux (`/data`) si le stockage cloud est indisponible.

## 📁 Architecture du projet

```
📦 projet-cloud-2026
 ┣ 📂 .github
 ┃ ┗ 📂 workflows
 ┃   ┗ 📜 ci.yml
 ┣ 📂 app
 ┃ ┣ 📂 templates
 ┃ ┃ ┗ 📜 index.html
 ┃ ┣ 📜 main.py
 ┃ ┗ 📜 storage.py
 ┣ 📂 data
 ┃ ┣ 📜 events.json
 ┃ ┣ 📜 faq.yaml
 ┃ ┗ 📜 news.json
 ┣ 📂 k8s
 ┃ ┣ 📜 configmap.yaml
 ┃ ┣ 📜 deployment.yaml
 ┃ ┣ 📜 ingress.yaml
 ┃ ┣ 📜 namespace.yaml
 ┃ ┣ 📜 secret.yaml
 ┃ ┗ 📜 service.yaml
 ┣ 📂 tests
 ┃ ┗ 📜 test_api.py
 ┣ 📜 .gitignore
 ┣ 📜 Dockerfile
 ┣ 📜 README.md
 ┗ 📜 requirements.txt
```

---

## 🛠️ Réponses aux questions techniques

### 1. Gestion de version (Git)
**Pourquoi cette stratégie Git ?**
Nous avons opté pour un modèle **Trunk-based Development**. Il s'intègre parfaitement avec GitHub Actions car on pousse et on merge fréquemment de petits changements sur une seule branche principale (`main`), ce qui déclenche un pipeline automatique réduisant les conflits et accélérant les déploiements.
**Comment garantir un historique lisible et maintenable ?**
En effectuant des "squash commits" avant de fusionner les branches de fonctionnalités, et en utilisant des conventions comme "Conventional Commits" (feat:, fix:, docs:, etc.).
**Quels fichiers ne doivent jamais être versionnés ?**
- Les clés/secrets (ex: `.env`).
- Les caches logiciels/système (`__pycache__`, `.pytest_cache`).
- Les environnements virtuels (`venv`, `ENV`).

### 2. Conteneurisation (Docker)
**Comment réduire la taille de l’image ?**
- Utilisation de `python:3.9-slim`, une image légère en omettant les build tools non nécessaires.
- Pas de dépendances redondantes, l'utilisation de `--no-cache-dir`.
**Pourquoi l’image Docker est-elle un paquet binaire d’application ?**
Parce qu'elle regroupe à la fois l'application compilée ou interprétée, le runtime (Python), les dépendances du système d'exploitation et les configurations, offrant une portabilité universelle avec le principe : "Build once, run anywhere".
**Pourquoi le conteneur doit être stateless ?**
Les conteneurs stateless garantissent que chaque nouvelle instance n'est pas dépendante du contexte de la machine. Si un nœud du cluster Kubernetes échoue, le conteneur peut être redéployé de manière identique ailleurs sans aucune perte de session, d'état ou de datas (qui sont elles stockées dans Azure Blob Storage).

### 3. Orchestration Kubernetes (AKS)
**Rôle de chaque ressource Kubernetes :**
- `Namespace` : Isoler logiquement le projet du reste du cluster.
- `ConfigMap` : Externaliser les variables non sensibles (ex: TTL cache).
- `Secret` : Stocker de manière obfusquée la chaîne de connexion Azure Blob Storage.
- `Deployment` : Définir la stratégie de réplication et le modèle du pod. Gère le cycle de vie et garantit le Rolling Update.
- `Service` : Offrir une IP stable et faire de l'équilibrage de charge réseau entre les pods d'un deployment.
- `Ingress` : Passerelle pour exposer au monde extérieur les endpoints HTTP(s) de nos services.
**Différence entre readiness et liveness ?**
- `Liveness Probe` : Vérifie si l'application est en "vie". Si elle échoue (ex: deadlock), Kubernetes tue et redémarre le conteneur. (Ici sur `/healthz`)
- `Readiness Probe` : Vérifie si l'application est prête à recevoir le trafic (ex: connexion Azure OK). Si elle échoue, le pod n'est pas redémarré, mais le trafic HTTP n'y est plus routé. (Ici sur `/readyz`)
**Impact des resources sur la scalabilité ?**
Limiter (`limits`) et demander (`requests`) des ressources CPU/Memoire permet au cluster AKS de planifier efficacement les Pods sur les nœuds appropriés. Sans demande, un pod pourrait monopoliser la ram provoquant la mort d'autres applications, et l'autoscaling (HPA) ne pourrait pas calculer de métriques fiables.

### 4. CI/CD avec GitHub Actions
**Pourquoi GHCR plutôt qu’Azure Container Registry ?**
GHCR s'intègre nativement à GitHub Actions sans authentifications complexes et est gratuit pour les repos publics, ce qui simplifie énormément la preuve de concept pour une équipe en contexte étudiant.
**Comment gérer les secrets dans le pipeline ?**
Les secrets sont enregistrés directement dans les *GitHub Secrets* (ex: `${{ secrets.AZURE_CREDENTIALS }}`). Ils ne s'affichent jamais dans les logs car GitHub Actions les masque dynamiquement. Dans les fichiers manifestes, le secret remplace les variables via substitution standard (`sed` ou `envsubst`) de manière temporaire durant le run.
**Quelle stratégie de rollback ?**
Dans un Rolling Update, en cas d'échec du smoke test ou en écoutant les metrics, nous pouvons revenir très simplement en arrière soit via `kubectl rollout undo deployment/cloud-projet-deployment`, soit en réexécutant un ancien Workflow GitHub successfull de la version précédente.

### 5. Surveillance & journalisation (Azure Monitor – simple)
**Quelles métriques sont réellement utiles ?**
Le CPU/RAM (pour suivre les goulots d'étrangement), les temps de réponse de l'API (latences de Azure Storage) et les Codes HTTP (erreurs 5xx signalant des crashes logiciels).
**Pourquoi éviter une journalisation excessive ?**
Le stockage des logs sur Azure Log Analytics devient extrêmement coûteux. Un log au niveau `DEBUG` génère des gigaoctets de texte rapidement. En production, on privilégie `INFO`, `WARNING`, et `ERROR`.
**Comment limiter les coûts Azure Monitor ?**
En définissant une rétention très courte (ex: 30 jours), en filtrant avec soin les namespaces monitorés et en loggant les requêtes utiles au niveau Nginx Ingress plutôt qu'à l'entrée/sortie de chaque bloc applicatif.

### 6. Sécurité
**Pourquoi ne pas stocker de secrets dans Git ?**
Git conserve l'historique infiniment. Un secret commit publiquement une fois est corrompu pour toujours car les robots web les scannent en quelques millisecondes et peuvent accéder immédiatement à la base Azure ou miner de la crypto sur notre compte cloud.
**Avantages Managed Identity vs clé statique ?**
Managed Identity élimine les chaînes de connexion en dur. Azure gère la rotation des rôles et l'authentification sous-jacente au travers d'IAM : c'est Microsoft qui certifie l'identité du pod (AKS Workload Identity), garantissant la non-fuite des identifiants et le "Least privilege".
**Risques de fuite dans les logs ?**
Si une erreur HTTP 500 trace toute la stack d'exception, elle inclut souvent les mots de passe de requêtes envoyées, des tokens d'autorisation HTTP, ou la phrase de connexion Azure. Les logs doivent ainsi être masqués (sanitize) au niveau logiciel avant d'être inscrits.

---

## 💻 Instructions de test en local

1. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

2. **Run tests**
```bash
pytest tests/
```

3. **Demarrer flask en local**
```bash
python app/main.py
```

4. **Docker en local**
```bash
docker build -t projet-cloud-2026:local .
docker run -p 5000:5000 projet-cloud-2026:local
```
