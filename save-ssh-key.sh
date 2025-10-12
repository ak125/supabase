#!/bin/bash

echo "🔑 Configuration de la clé SSH pour le VPS..."

# Créer le dossier .ssh s'il n'existe pas
mkdir -p ~/.ssh

# Créer le fichier de clé privée
cat > ~/.ssh/automecanik_key.ppk << 'EOF'
PuTTY-User-Key-File-2: ssh-rsa
Encryption: aes256-cbc
Comment: rsa-key-automecanik-20240315
Public-Lines: 6
AAAAB3NzaC1yc2EAAAADAQABAAABAQC/7HVLKCVd9/nPt5VAislgLA3fbal/Tek6
Ab2k1YjMaG+NemVHyE5M5NU1ZXM0yK0e0r9mRwiYSajDNuoEXhUrl1jB2LP27c2r
p0DxRTWdMWxnoCtEUBaTkbgiqMH928GoiNPxDu56XmnGU0HjGlKjqGm2qX64MGf5
ESn3pCFNUni1MN5+FNJ6lWfCHNToj5RPyQ5zLI5ijylEZpJ4Vft5jeDBF56GiwIP
T7prbuPnFHerOZ/KA1jHFnm1gz6aQ3uda3Wk1AwjFrr0uvTeu8K852kjZFCWzzCL
fT5/HUHTZburs6jV9/HRzcUCL4pkE9dinddYmFOQ2wavJWWgtNtJ
Private-Lines: 14
h2Eq9BqoDBNUW8X5HoFOBochZEwAPzgIgWLQ4JtrlPDR/Tvz/28TcRHlBQwA/UL0
rdzJS1wHwoDqld6fVwUTpWiIO7BevKmHGp+G4Gm5DiRnmUuuFpWywnNNA2kFB/6V
5i1JwtWEW4i9OH2EiwLO/WGFShHPqDfROIIQzr/09HJULKNuNtwNqMOAO1WLwjg/
bRbez/YX8jPZcGqIoyedVdII4UCEttTR/ImLDspUG+ZhLisHAnGP0uNXJEJQ3fL7
TIpzebVp9L3AN+JBoiDz3ZCG9anidQtyr/855/KSVtGNS4XVpc1yN5Yf7xznNG+R
VHvZNiaoUXR2UkIVWR1fMi8BQCRNCt8tZzQzmEOAYztLgy9BY1hFI9MJLj9r1TPL
emm9iHwmY+8+dM4vqs49LlTRq3avl0QiKrx128Ya9ds1/JXXQGXh/wiLq0Ld9Nd+
q83sRm55OJFuYHKxuhifd2Zkzfep9owE1eNkSHtpEAYbrcihibSj2z3LMczZQVFM
KSODJLZ+fiUnyS/pM+MZB+SyQ5f6DXFtRf9552vVOyCxXqizTMZAUHzPKWMP7Yld
yQEv/EggG6S3YvwFiAV/IHo50Gb5O4Tk43U2U/6PF+dVAQEtGBkWoSkMy30uZCfH
kf1WUcBJAaBiTN+cui28JddH/2snxHvj4pIdPYxK2/DO/q9sN9xui/eQ6+ScnuSD
k7gw4CMibvS4dyQ2Eb5J91A2n8Io1rV6yWcMqMk5PnKXbzwu0Fw7C5YG61r1Ohwz
bMF79JxyzdqVh9vJPAAYonUnt22a4GG5mS98qOx0qDEAlln1pYi18B0EeeLYWzDR
uwvkZB5aC12QQnDfU4dIFJ7HZrj31oVFM3HhOwobLCewzcL8ebNxyV+Dn76ctQDA
Private-MAC: abc2492e302c733d0f8187b2c81387fed262b8fd
EOF

echo "✅ Clé PuTTY sauvegardée"

# Installer puttygen si nécessaire
echo "📦 Installation de putty-tools..."
sudo apt-get update -qq
sudo apt-get install -y putty-tools

echo ""
echo "🔄 Conversion de la clé PuTTY vers format OpenSSH..."
echo "Mot de passe de la clé : 07910554"

# Convertir la clé avec le mot de passe
echo "07910554" | puttygen ~/.ssh/automecanik_key.ppk -O private-openssh -o ~/.ssh/automecanik_key --passphrase-fd 0

# Définir les permissions correctes
chmod 600 ~/.ssh/automecanik_key

echo "✅ Clé SSH convertie et prête à l'utilisation"
echo "📁 Emplacement : ~/.ssh/automecanik_key"