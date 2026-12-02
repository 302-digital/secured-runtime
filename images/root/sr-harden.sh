#!/bin/sh
# Финальный шаг укрепления. Запускается ПОСЛЕДНИМ RUN в каждом образе.
#  1. снимает setuid/setgid со всех файлов;
#  2. удаляет пакетный менеджер, но оставляет базу пакетов (/lib/apk/db),
#     чтобы сканеры (Trivy, Syft) видели состав образа;
#  3. удаляет сам себя.
set -eu

find / -xdev -type f \( -perm -4000 -o -perm -2000 \) -exec chmod a-s {} +

rm -f /sbin/apk
rm -rf /var/cache/apk/* /etc/apk/cache

rm -f "$0"
