#!/usr/bin/env bash
# Installe tous les outils dans un dossier, prêt à être servi par n'importe quel serveur web.
#
#   bash installer.sh                    dans ./outils-communes
#   bash installer.sh /srv/outils        ailleurs
#
# Il faut : git, tar et Python 3.12 ou plus. Rien n'est installé sur la machine, tout reste dans le dossier.
# Relancer la même commande met à jour. L'installation d'avant est gardée : pour revenir en arrière,
# refaire pointer le lien « www » vers le dossier précédent.
set -euo pipefail

DOSSIER="${1:-outils-communes}"
ADRESSE="${ADRESSE_SOURCE:-https://github.com/SandrineAnne}"   # un miroir interne convient aussi
PYTHON="${PYTHON:-python3}"

for c in git tar "$PYTHON"; do command -v "$c" >/dev/null || { echo "Il manque : $c" >&2; exit 1; }; done
"$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 12))' || { echo "Il faut Python 3.12 ou plus (ou : PYTHON=python3.13 bash installer.sh)" >&2; exit 1; }

mkdir -p "$DOSSIER/sources"
cd "$DOSSIER"
VERSION="www-$(date +%Y%m%d-%H%M%S)"
mkdir "$VERSION"

prendre() {   # une copie du dépôt, ou sa mise à jour
  if [ -d "sources/$1/.git" ]; then
    git -C "sources/$1" fetch --quiet --depth 1 origin HEAD && git -C "sources/$1" reset --quiet --hard FETCH_HEAD
  else
    git clone --quiet --depth 1 "$ADRESSE/$1.git" "sources/$1"
  fi
}

poser() {     # les fichiers du dépôt, sans son historique : $1 dépôt, $2 sous-dossier à servir (facultatif), $3 destination
  mkdir -p "$VERSION/$3"
  if [ -n "$2" ]; then tar -C "sources/$1/$2" -cf - . | tar -C "$VERSION/$3" -xf -
  else git -C "sources/$1" archive HEAD | tar -C "$VERSION/$3" -xf -; fi
}

echo "La page des outils"
prendre SandrineAnne.github.io; poser SandrineAnne.github.io "" .

# Ces outils sont prêts tels quels dans leur dépôt.
for d in Assistant-des-secretaires-de-mairies Analyse-besoins-sociaux-autonome cycle-budgetaire Du-PLF-2027-au-BP-2027 \
         gerer-des-plannings-annualises boussole-de-territoire Construire-base-Grist-avec-un-LLM rh-en-commune \
         moins-chercher-mieux-servir; do
  echo "$d"; prendre "$d"; poser "$d" "" "$d"
done

# Ces trois-là se fabriquent, en quelques secondes.
echo "achat-juste-et-dans-les-regles"
prendre achat-juste-et-dans-les-regles
(cd sources/achat-juste-et-dans-les-regles && "$PYTHON" build/assembler.py && "$PYTHON" build/publier.py) >/dev/null
poser achat-juste-et-dans-les-regles site achat-juste-et-dans-les-regles

echo "les-cles-de-la-salle"
prendre les-cles-de-la-salle
(cd sources/les-cles-de-la-salle && "$PYTHON" robot/loiret.py && "$PYTHON" assembler.py && "$PYTHON" robot/modele.py "$(date +%F)" && "$PYTHON" robot/site.py) >/dev/null
poser les-cles-de-la-salle site les-cles-de-la-salle

echo "au-beau-fixe"
prendre au-beau-fixe
(cd sources/au-beau-fixe && "$PYTHON" assembler.py) >/dev/null
poser au-beau-fixe site au-beau-fixe

# Ces trois sites ont leur propre page dans « site ».
for d in vivre-dans-les-loges vivre-pays-giennois fraicheur-des-outils; do
  echo "$d"; prendre "$d"; poser "$d" site "$d"
done

ln -sfn "$VERSION" www
echo
echo "Prêt : $(pwd)/www ($(du -shL www | cut -f1))"
echo "Pour essayer : $PYTHON -m http.server 8080 --directory \"$(pwd)/www\"   puis ouvrir http://localhost:8080/"
