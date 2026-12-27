#!/bin/bash
cd "$(dirname "$0")"
pkill -9 -f "proxy.py" 2>/dev/null

if [ ! -f "config.py" ]; then
    echo "=========================================="
    echo "[注意] config.py がありません。"
    echo "config.example.py をコピーして config.py を作り、"
    echo "中の X_AUTH_TOKEN と X_CT0 を書き換えてから、"
    echo "もう一度このファイルを起動してください。"
    echo "(このまま続けると、本物のタイムラインは取得できません)"
    echo "=========================================="
    read -p "それでも確認用に起動しますか？ [y/N]: " ans
    if [ "$ans" != "y" ] && [ "$ans" != "Y" ]; then
        exit 0
    fi
fi

CURRENT_IP=$(ipconfig getifaddr en0)
echo "PAC URL: http://${CURRENT_IP}:8081/proxy.pac"
echo "(実機が無いときは、別のターミナルタブからこれで確認できます)"
echo "  curl -k -x http://127.0.0.1:8081 \"https://twitter.com/1/statuses/home_timeline.json\""
echo ""

caffeinate -i mitmdump -p 8081 -s proxy.py \
    --set tls_version_client_min=TLS1 \
    --set tls_version_client_max=TLS1_2 \
    --set connection_strategy=lazy \
    --ssl-insecure
