// Importações das bibliotecas necessárias 
const express = require('express'); // servidor web via node 
const {createClient} = require('redis'); // servidor de cache e banco de dados
const { rateLimit } = require('express-rate-limit'); // biblioteca 
const { RedisStore } = require('rate-limit-redis');
const fs = require('fs');

const app = express();
app.use(express.json());

// Configuração do rate limiter e do log de bloqueios
const logStream = fs.createWriteStream('logs/access.log', { flags: 'a' }); // cria um arquivo de texto para armazenar os logs
const redisClient = createClient(); // cliente redis
redisClient.connect().catch(console.error);

const limiter = rateLimit({
    windowMs: 6000, // 'janela' de tempo em milisegundos
    max: 5, // número máximo de requisições permitidas
    store: new RedisStore({ 
        sendCommand: (...args) => redisClient.sendCommand(args),
    }),
    
    // Em caso do limite de requisições ser atingido, um handler vai ser chamado 
    handler: (req, res, next, options) => {
        const ip = req.ip || req.socket.remoteAddress; // pega o endereço ip do cliente
        
        // aplicando o mesmo padrão de log para o script ler perfeitamente
        const logMsg = `BLOCK_IP ${ip}\n`; 
        
        logStream.write(logMsg); // escreve o log no arquivo de texto
        
        res.status(429).send("Excesso de requisições. Tente novamente mais tarde."); // envia a mensagem de alerta pro cliente
    }
});

// Aplica a regra pra todas as requisições do servidor
app.use(limiter); 

// Rota de teste
app.get('/', (req, res) => {
    res.send('Aprovado pelo GuardPost! Bem-vindo ao servidor.');
});

app.listen(3000, '0.0.0.0', () => {
    console.log('GuardPost rodando na porta 3000');
});