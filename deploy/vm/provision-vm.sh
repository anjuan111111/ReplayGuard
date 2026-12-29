#!/usr/bin/env bash
# 在 replayguard-test 虚拟机内执行（由主机经 deploy/scripts/vm_ssh.py 通过 SSH 传入）
# 作用：为 ReplayGuard 初始化独立的平台库、被测 litemall 库与账号，并让 litemall 服务改用独立库。
set -euo pipefail

RG_DB="litemall_rg"
RG_DB_USER="rg_litemall"
RG_DB_PASS="RgLitemall@2026"
PLATFORM_DB="replayguard"
PLATFORM_USER="replayguard"
PLATFORM_PASS="replayguard123"
JDBC_URL="jdbc:mysql://localhost:3306/litemall_rg?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true&verifyServerCertificate=false&useSSL=false"

echo "[1/6] hostname"
hostnamectl set-hostname replayguard-test || true
sudo sed -i 's/ubuntu-test/replayguard-test/g' /etc/hosts || true

echo "[2/6] create databases and users"
sudo mysql <<SQL
CREATE DATABASE IF NOT EXISTS \`${RG_DB}\` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${RG_DB_USER}'@'%' IDENTIFIED BY '${RG_DB_PASS}';
ALTER USER '${RG_DB_USER}'@'%' IDENTIFIED BY '${RG_DB_PASS}';
GRANT ALL PRIVILEGES ON \`${RG_DB}\`.* TO '${RG_DB_USER}'@'%';
CREATE DATABASE IF NOT EXISTS \`${PLATFORM_DB}\` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${PLATFORM_USER}'@'%' IDENTIFIED BY '${PLATFORM_PASS}';
ALTER USER '${PLATFORM_USER}'@'%' IDENTIFIED BY '${PLATFORM_PASS}';
GRANT ALL PRIVILEGES ON \`${PLATFORM_DB}\`.* TO '${PLATFORM_USER}'@'%';
FLUSH PRIVILEGES;
SQL

echo "[3/6] copy litemall data into litemall_rg (if empty)"
TBL_COUNT=$(sudo mysql -N -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='${RG_DB}'")
if [ "${TBL_COUNT}" = "0" ]; then
  sudo mysqldump --single-transaction --routines --triggers litemall | sudo mysql "${RG_DB}"
fi
sudo mysql -N -e "SELECT '${RG_DB} tables:', COUNT(*) FROM information_schema.tables WHERE table_schema='${RG_DB}';"

echo "[4/6] systemd drop-in pointing litemall to litemall_rg / rg_litemall"
sudo mkdir -p /etc/systemd/system/litemall.service.d
sudo tee /etc/systemd/system/litemall.service.d/10-replayguard.conf >/dev/null <<EOF
[Service]
ExecStart=
ExecStart=/usr/bin/java -Xms512m -Xmx1024m -jar /opt/litemall/litemall-all-0.1.0-exec.jar --spring.datasource.druid.url=${JDBC_URL} --spring.datasource.druid.username=${RG_DB_USER} --spring.datasource.druid.password=${RG_DB_PASS}
EOF
sudo systemctl daemon-reload
sudo systemctl restart litemall

echo "[5/6] wait litemall api"
CODE=000
for i in $(seq 1 90); do
  CODE=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/wx/home/index || true)
  if [ "${CODE}" = "200" ]; then break; fi
  sleep 2
done
echo "litemall api http=${CODE}"
[ "${CODE}" = "200" ] || { echo "litemall did not become ready"; sudo journalctl -u litemall -n 30 --no-pager; exit 1; }

echo "[6/6] drop legacy litemall db/user (keeps backup sql files)"
sudo mysql -e "DROP DATABASE IF EXISTS \`litemall\`; DROP USER IF EXISTS 'litemall'@'%'; FLUSH PRIVILEGES;" || true
echo "provision done"
