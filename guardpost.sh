#!/bin/bash
echo "🛡️ GuardPost ativado e monitorando logs..."
tail -F logs/access.log | while read line

do
    echo 'Lendo:' $line
    if [[ "$line" == *"BLOCK_IP"* ]]; then
        # Extrai o IP
        IP=$(echo $line | awk '{print $2}')
        echo "🚨 Ameaça detectada! Banindo o IP: $IP"
        # O comando que realmente bane
        sudo iptables -A INPUT -s $IP -j DROP
    fi
done