# 🛡️ GuardPost: Sistema de Defesa Ativa e Rate Limiting

---

O GuardPost é um projeto de segurança focado em proteger APIs contra abusos de requisições (como ataques DDoS de pequena escala ou Brute Force). Ele atua em duas camadas: no nível da aplicação, aplicando rate limiting, e no nível do sistema operacional, bloqueando permanentemente IPs maliciosos via firewall.

## 🚀 Como funciona

1. **Camada de Aplicação (Node.js):** Utiliza o `express-rate-limit` apoiado pelo **Redis** para monitorar o número de requisições por IP. Se o limite for excedido, a requisição é negada (Status 429) e um evento de `BLOCK_IP` é registrado no arquivo de log.
2. **Camada de Infraestrutura (Bash + iptables):** Um script de monitoramento contínuo (`tail -F`) lê o arquivo de log em tempo real. Ao detectar a tag de bloqueio, ele invoca o firewall do Linux (`iptables`) para dropar qualquer pacote futuro vindo daquele IP de origem.

---

## 🛠️ Tecnologias Utilizadas

* **Node.js & Express:** Roteamento e servidor web.
* **Redis:** Armazenamento em memória super rápido para o controle de limites do rate limiter.
* **Bash/Shell Script:** Automação de monitoramento de logs.
* **Linux iptables:** Firewall do sistema operacional para bloqueio a nível de rede (Camada 3/4).

---

## 📋 Pré-requisitos

Para rodar este projeto, você precisará de um ambiente **Linux** (ou WSL no Windows) devido ao uso do `iptables`.

* Node.js v16+
* Servidor Redis rodando localmente
* Privilégios de root (`sudo`) para manipulação do firewall

---

## ⚙️ Instalação e Uso

1. Clone o repositório e instale as dependências:
   ```
   npm install express redis express-rate-limit rate-limit-redis
*Garanta que o servidor Redis está em execução na sua máquina.
Inicie o sistema de monitoramento (Em um terminal):
# Dê permissão de execução ao script
1. chmod +x guardpost.sh
# Execute com sudo para permitir o uso do iptables
2. sudo ./guardpost.sh
# Inicie o servidor da API (Em um segundo terminal):
3. node server-guard.js

---

# 🧪 Como Testar (Simulando um ataque)
Para verificar o bloqueio dinâmico em ação, dispare múltiplas requisições simultâneas para o servidor usando um loop no terminal:

*for i in {1..20}; do curl [http://127.0.0.1:3000](http://127.0.0.1:3000); echo ""; done*

O que se espera que aconteça:
- As primeiras requisições retornarão a mensagem de sucesso.
- As subsequentes retornarão erro 429 - Excesso de requisições.
- Imediatamente após, o tráfego será bloqueado no sistema operacional (Failed to connect), confirmando o banimento do IP no firewall.
