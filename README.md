# Mini-Projet Cloud — Plateforme Microservices

---

## Technologies

| Service              | Rôle                                |
| -------------------- | ----------------------------------- |
| Flask                | API REST (microservices)            |
| PostgreSQL           | Base de données                     |
| Redis                | Cache                               |
| Nginx                | Load balancer + reverse proxy HTTPS |
| Prometheus + Grafana | Monitoring                          |
| GitHub Actions       | CI/CD                               |

---

## Lancement

```bash
git clone https://github.com/zina-mbarek/mini-projet-cloud-2ing.git
cd mini-projet-cloud-docker
docker compose up --build
```

---

## Services disponibles

| Service     | URL                     |
| ----------- | ----------------------- |
| API (HTTP)  | http://localhost/tasks  |
| API (HTTPS) | https://localhost/tasks |
| Grafana     | http://localhost:3000   |

Grafana : `admin` / `admin`

> Pour HTTPS : le certificat est auto-signé, accepter l'avertissement du navigateur.

---

## Tester l'API

```bash
# Créer une tâche
curl -Lk https://localhost/tasks -X POST -H "Content-Type: application/json" -d '{"title": "ma tache"}'

# Lire les tâches
curl -Lk https://localhost/tasks

# Supprimer la tâche 1
curl -Lk -X DELETE https://localhost/tasks/1
```

---

## Scalabilité

Lancer 3 instances Flask avec load balancing automatique via Nginx :

```bash
docker compose up --scale app1=3 --build
```

Tester la répartition de charge :

```bash
for i in {1..6}; do curl -Lk https://localhost/health; echo ""; done
```

---

## Arrêter

```bash
docker compose down
```

Les données PostgreSQL et la configuration Grafana sont conservées grâce aux volumes Docker.
