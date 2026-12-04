# Image officielle épinglée par digest (3.12.16-slim-trixie, relevé le 04/12/2026).
# La même empreinte dans les deux lignes FROM.

# --- Étape 1 : installer les dépendances (jetée ensuite) ---
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS build
COPY requirements.txt /tmp/requirements.txt
# Empreintes vérifiées, paquets précompilés seulement : aucun script d'installation exécuté.
RUN python -m venv /venv \
 && /venv/bin/pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/requirements.txt \
 && /venv/bin/pip uninstall -y pip

# --- Étape 2 : l'image qui sera exécutée ---
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
# Utilisateur sans privilèges ; pip est retiré, l'application n'en a pas besoin.
RUN python -m pip uninstall -y pip \
 && useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin app \
 && mkdir /data \
 && chown app /data

WORKDIR /srv
# Le code appartient à root : l'application peut le lire, pas le modifier.
COPY --from=build /venv /venv
COPY coffre ./coffre

ENV PATH="/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data

# Le commit qui a produit l'image, renvoyé par /version (aucun secret ici).
ARG GIT_SHA=inconnu
ENV GIT_SHA=$GIT_SHA

USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
# --no-access-log : le lien de dépôt contient un jeton.
CMD ["python", "-m", "uvicorn", "coffre.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-server-header"]
