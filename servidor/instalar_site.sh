R="https://api.github.com/repos/lsncardoso/ofertas-coletor/contents"
H="Accept: application/vnd.github.raw"
mkdir -p ~/bots/site/dados ~/.config/systemd/user
cd ~/bots/amazon-ofertas && curl -fsSL -H "$H" "$R/servidor/bot.py?ref=main" -o bot.py && curl -fsSL -H "$H" "$R/servidor/vitrine.py?ref=main" -o vitrine.py
curl -fsSL -H "$H" "$R/site/index.html?ref=main" -o ~/bots/site/index.html
cat > ~/.config/systemd/user/site-ofertas.service <<'UNIT'
[Unit]
Description=Site Caca-Descontos
[Service]
WorkingDirectory=%h/bots/site
ExecStart=/usr/bin/python3 -m http.server 8088 --bind 0.0.0.0
Restart=always
[Install]
WantedBy=default.target
UNIT
systemctl --user daemon-reload && systemctl --user enable --now site-ofertas && systemctl --user restart amazon-ofertas && sleep 3 && systemctl --user is-active site-ofertas amazon-ofertas
