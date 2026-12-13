#!/usr/bin/env bash
# 白嫖服务器 · 一键上线（真实 Linux 服务器：阿里云 / 腾讯云 / 华为云 免费试用 ECS）
# 用法：把 serve.py / index.html / deploy.sh 传到服务器，chmod +x deploy.sh && ./deploy.sh

set -e

APP_DIR=/opt/demo
PORT=8080
SVC=demo-site

echo '== 1/5 安装依赖 =='
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -y -qq && sudo apt-get install -y -qq python3 curl
elif command -v dnf >/dev/null 2>&1; then
  sudo dnf install -y -q python3 curl
elif command -v yum >/dev/null 2>&1; then
  sudo yum install -y -q python3 curl
fi

echo "== 2/5 拷贝文件到 $APP_DIR =="
sudo mkdir -p "$APP_DIR"
sudo cp serve.py index.html "$APP_DIR"/

echo '== 3/5 注册 systemd 服务（开机自启 + 崩溃自动拉起）=='
sudo tee /etc/systemd/system/$SVC.service >/dev/null <<EOF
[Unit]
Description=Free cloud demo site
After=network.target

[Service]
Type=simple
WorkingDirectory=$APP_DIR
Environment=PORT=$PORT
ExecStart=/usr/bin/python3 $APP_DIR/serve.py
Restart=always
RestartSec=3
User=root

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now $SVC
sleep 1
sudo systemctl --no-pager --lines=0 status $SVC || true

echo "== 4/5 放行 $PORT 端口 =="
if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q active; then
  sudo ufw allow $PORT/tcp || true
fi
if command -v firewall-cmd >/dev/null 2>&1; then
  sudo firewall-cmd --permanent --add-port=$PORT/tcp || true
  sudo firewall-cmd --reload || true
fi
sudo iptables -C INPUT -p tcp --dport $PORT -j ACCEPT 2>/dev/null || \
  sudo iptables -I INPUT -p tcp --dport $PORT -j ACCEPT || true

echo '== 5/5 自检 =='
sleep 1
curl -s -o /dev/null -w '本机检测：HTTP %{http_code}\n' "http://127.0.0.1:$PORT/" || true
IP=$(curl -s --max-time 5 https://api.ipify.org || echo '公网IP')
echo ''
echo '================================'
echo ' 上线完成'
echo " 访问地址：http://$IP:$PORT"
echo " 接口：    http://$IP:$PORT/api/status"
echo " 日志：    sudo journalctl -u $SVC -f"
echo '================================'
echo "注意：外网打不开时，去云控制台【安全组】手动放行 $PORT（脚本改不了）"
echo '注意：国内 80 端口需备案，所以这里用 8080，视频里如实说即可'
