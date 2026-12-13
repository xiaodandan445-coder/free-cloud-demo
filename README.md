# 白嫖服务器 · 演示站

一分钱不花的公网可访问站点，用来证明这台机器真的存在。

- `serve.py` — 单文件 Web 服务，零第三方依赖，端口 8080
- `index.html` — 页面（服务器信息由 serve.py 注入）
- `.devcontainer/devcontainer.json` — 丢进 Codespaces 自动跑起来，8080 自动公开
- `deploy.sh` — 有真服务器（阿里云/腾讯云/华为云）时一条命令上线

## 路线 A：GitHub Codespaces（0 卡 0 实名，5 分钟）

1. 打开本仓库，绿色 `Code` 按钮 → `Codespaces` 标签 → `Create codespace on main`
2. 等 30~60 秒，容器起来后 serve.py 自动运行
3. 右下角弹出 `8080` 端口 → 点地球图标 `Open in Browser`
4. 端口右键 → `Port Visibility` → `Public`，得到 `https://xxxx-8080.app.github.dev` 这种公网地址

额度：GitHub 免费账号每月 120 核时（2 核机器 = 60 小时）+ 15 GB 存储，不用绑卡，用完自动停，不产生账单。

## 路线 B：真实 ECS（阿里云国内站免费试用 3 个月）

```bash
scp serve.py index.html deploy.sh root@<公网IP>:/root/
ssh root@<公网IP>
chmod +x deploy.sh && ./deploy.sh
```

然后去控制台安全组放行 8080。

## 接口

| 路径 | 说明 |
|---|---|
| `/` | 页面 |
| `/api/status` | JSON：主机名、内核、CPU、内存、磁盘、运行时长 |
| `/health` | 返回 `ok` |
