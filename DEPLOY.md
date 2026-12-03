# Concat Studio Cloud — 0.2.0

Adaptação independente do Concat original (https://github.com/jub0t/Concat, AGPL-3.0). Usa o binário oficial Linux x86_64 v0.2.13, com checksum SHA-256 publicado pelo projeto, e Supergateway 4.4.0 (MIT). Não redistribui o binário neste ZIP. O build baixa as dependências. Não há serviço provisionado nem promessa de hospedagem gratuita.

## Deploy recomendado: Railway (ou VPS Linux amd64)
1. Crie um serviço persistente a partir dos arquivos deste diretório (Dockerfile no diretório raiz; GitHub privado ou Railway CLI `railway up`). Consulte os preços e configure limites de gastos antes de iniciar.
2. Anexe um volume persistente em `/data`, mantenha uma única réplica e não ative suspensão automática durante edição/render. Comece com 4 vCPU, 8 GB RAM e 20 GB de disco como estimativa de dimensionamento, não requisito confirmado. Ajuste após benchmark.
3. Configure `MCP_API_KEY` nas variáveis secretas do serviço com uma chave aleatória de pelo menos 32 caracteres (`openssl rand -hex 32`). Não compartilhe a chave no chat, Git ou ZIP.
4. Faça deploy e gere um domínio HTTPS público da plataforma. Em VPS use `docker compose up -d --build` e um proxy TLS externo para 127.0.0.1:8080. Nunca exponha a porta HTTP sem TLS.
5. `GET /health` verifica apenas o serviço HTTP. Verifique também a autenticação, `initialize`, `tools/list`, `concat_version` (modo headless) e um projeto de teste com exportação real. Não use com material de produção antes desse teste. O binário e Vulkan/Mesa podem exigir ajustes no ambiente.
6. Depois de confirmar o endpoint real `https://SEU-DOMINIO/mcp`, gere o `mcp.json` remoto com `python3 make_remote_config.py https://SEU-DOMINIO/mcp`. Configure a chave Bearer no fluxo de conexão do cliente. Atualize o plugin existente pelo Plugin Creator, preservando seu ID. O endpoint deve ser verificado antes de vinculá-lo; se o cliente não aceitar autenticação por API key, será preciso configurar um fluxo OAuth compatível, não retirar a autenticação.

## Mídia e exportação
`PUT /media/nome.mp4` com `Authorization: Bearer ...` e corpo binário importa mídia em `/data/media/nome.mp4` (até 500 MiB na aplicação; o proxy/plataforma pode limitar mais). Use nomes ASCII simples. Não sobrescreve arquivos. `GET /media/nome.mp4` baixa o arquivo original; `GET /exports/final.mp4` baixa exportação com a mesma autenticação. Processe projetos em `/data/projects` e exporte em `/data/exports`. Transferência autenticada via cliente HTTP ou terminal autorizado; não alegar upload automático pelo ChatGPT. Não coloque tokens em URLs. Faça backup do volume.

## MCP
O Supergateway converte o MCP stdio do Concat em Streamable HTTP stateful. A sessão mantém o processo headless durante edição; Concat bloqueia projetos abertos simultaneamente. Salve e feche o projeto após a tarefa. Descubra os schemas do servidor antes de chamar ferramentas. `concat_version` deve mostrar `headless`. Nunca confunda status HTTP com renderização validada.

## Limitações
Este pacote foi preparado para deploy, não executado no Docker nem em nuvem nesta sessão. Não foi possível baixar o binário no ambiente atual. Caddy fornece roteamento interno HTTP; HTTPS deve ser encerrado no proxy público da hospedagem. O endpoint /health não valida o motor. Concat é editor: geração de cenas por IA requer outro motor, eventualmente GPU e modelos. Vozes/modelos locais podem exigir downloads e recursos adicionais. Não configura ComfyUI, nem garante exportação 4K ou custo zero. Uma conexão MCP remota depende também do suporte do cliente/conta ao transporte e autenticação configurados.
