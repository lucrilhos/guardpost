#!/bin/bash
# GuardPost - Monitoramento de logs e bloqueio de IPs suspeitos
cd "$(dirname "$0")"
mkdir -p logs
touch logs/access.log logs/firewall.log

echo "🛡️ GuardPost ativado e monitorando logs..."

tail -n 0 -f logs/access.log | while read -r linha; do
    # Verifica se o log contém padrões suspeitos (exemplo: tentativas de login falhas)
    if [[ "$linha" == BLOCK_IP* ]]; then
        ip=$(echo "$linha" | awk '{print $2}')  # extrai o IP do log que vem da segunda palavra da linha
        echo "⚠️ Atenção! Tentativa de login falha detectada do IP: $ip"

        # Modelo IPV4
        # Verificação de quatro grupos numéricos separados por pontos e com 3 números por casa 
        # *correção: a casa decimal de 0-9 é válida, mas adequar o conjunto com {1,3} afunila para um modelo de ip realista
        if [[ ! "$ip" =~ ^[0-9]{1,3}+\.[0-9]{1,3}+\.[0-9]{1,3}+\.[0-9]{1,3}$ ]]; then
            echo "❌ IP inválido: $ip. Ignorando..."
            continue
        fi
        
        # Whitelist ou allowlist de IP's que são excessões configuradas
        # O IP 127.0.1 é o localhost e o próprio servidor do Redis 
        WHITELIST="127.0.0.1"
        if [[ "$WHITELIST" == *"$ip"* ]]; then
            echo "✅ IP $ip está na lista de permissões: ignorando bloqueio."
            continue
        fi

        # verifica se a regra existe. se sim, o ip já está banido. prossegue
        if iptables -C INPUT -s "$ip" -j DROP 2>/dev/null; then
            echo "⚠️ IP $ip já está bloqueado."
            continue
        fi

        iptables -A INPUT -s "$ip" -j DROP # comando de banimento do iptables; dropa o ip
        echo "🚨 Ameaça detectada. IP $ip bloqueado com sucesso."

        # Notifica ao SIEM que o IP foi banido e registra no log de firewall
        printf'{"timestamp":"%s","fonte":"guardpost-firewall","tipo":"IP_BANIDO","ip":"%s"}\n' \
            "$(date -u +%Y-%m-%dT%H:%M:%S.000Z)" "$ip" >> logs/firewall.log
    fi
done