// Importações das bibliotecas necessárias 
const express = require('express'); // servidor web via node 
const {createClient} = require('redis'); // servidor de cache e banco de dados
const { rateLimit } = require('express-rate-limit'); // biblioteca 
const { RedisStore } = require('rate-limit-redis');
const fs = require('fs');

const app = express();
app.use(express.json()); // usado no login/

fs.mkdirSync('logs', { recursive: true }); // cria a pasta de logs caso não exista
// *soluciona o erro de servidor ao clonar o repositório e executar o script

// Logs e eventos: e do log de bloqueios
// access.log: lido pelo guardpost/firewall pelas linhas "BLOCK_IP <ip>" e "UNBLOCK_IP <ip>" 
// eventos.log: lido pelo mini-siem, um evento em json por linha
const logStream = fs.createWriteStream('logs/access.log', { flags: 'a' }); // cria um arquivo de texto para armazenar os logs
const eventosStream = fs.createWriteStream('logs/eventos.log', { flags: 'a' }); // cria um arquivo de texto para armazenar os eventos

// Função para registrar os eventos em um formato conveniente para o mini-siem; 1 evento = 1 linha em JSON
function registrarEvento(tipo, req, extra = {}) {
    const evento = {
        timestamp: new Date().toISOString(), // quando ocorreu? em formato UTC ou ISO 8601
        fonte: 'guardpost-api', // de onde veio o evento?
        tipo,                   // tipo do evento? ex: request, login, block...                  
        ip: req.ip,             // qual o ip do cliente?
        metodo: req.method,     // qual método http foi usado? ex: GET, POST....
        rota: req.originalUrl,  // qual rota de endereço foi acessada? ex: /login, /api/data...
        userAgent: req.headers['user-agent'], // qual programa ou navegador fez a requisição? ex: Mozilla/5.0, curl/7.68.0...
        ...extra                // se houver campos a mais
    };
    eventosStream.write(JSON.stringify(evento) + '\n');
}

// Registra *qualquer* requisição finalizada com status code da resposta
app.use((req, res, next) => {
    res.on('finish', () => {
        registrarEvento('request', req, { statusCode: res.statusCode }); // registra o evento de requisição
    });
});

// Redis: Configuração do cliente Redis e conexão
const redisClient = createClient(); // cliente redis
redisClient.connect().catch(console.error);

// Configuração do rate limiter: define a quantidade de requisições permitidas por IP em um determinado período de tempo
const limiter = rateLimit({
    windowMs: 6000, // 'janela' de tempo em milisegundos
    max: 5, // número máximo de requisições permitidas
    store: new RedisStore({ 
        sendCommand: (...args) => redisClient.sendCommand(args),
    }),
    
    // Em caso do limite de requisições ser atingido, um handler vai ser chamado 
    handler: (req, res, next, options) => {
        const ip = req.ip || req.socket.remoteAddress; // pega o endereço ip do cliente
        
        logStream.write(`BLOCK_IP ${ip}\n`); // escreve o log de bloqueio no arquivo de texto

        registrarEvento('RATE_LIMIT', req); // registra o evento de bloqueio no arquivo de eventos
        
        res.status(429).send("Excesso de requisições. Tente novamente mais tarde."); // envia a mensagem de alerta pro cliente
    }
});

// Aplica a regra pra todas as requisições do servidor
app.use(limiter); 

// Rota de teste
app.get('/', (req, res) => {
    res.send('Aprovado pelo GuardPost! Bem-vindo ao servidor.');
});

// Rota de login para *demonstração* de como o rate limiter faz seu serviço de bloqueio
app.post('/login', (req, res) => {
    const { usuario, senha } = req.body || {}; // pega o user e senha do corpo da requisição
    const correto = usuario === 'admin' && senha === 'guardpost'; // verifica usuário e senha

    registrarEvento(correto ? 'LOGIN_OK' : 'LOGIN_FAIL', req, { usuario }); // registra o evento de login (ok ou fail)

    if (correto) return res.send('Login bem-sucedido!'); // envia a mensagem de sucesso pro cliente
    res.status(401).send('Usuário ou senha incorretos.'); // envia a mensagem de erro pro cliente
}
);

// Inicia o servidor na porta 3000
const PORT = 3000;
app.listen(PORT, () => {
    console.log(`GuardPost rodando na porta ${PORT}`);
});

