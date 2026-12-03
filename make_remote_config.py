import json,sys
from urllib.parse import urlsplit
if len(sys.argv)!=2: raise SystemExit('Uso: python3 make_remote_config.py https://host/mcp')
u=urlsplit(sys.argv[1])
if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or u.path!='/mcp' or u.hostname in {'localhost','127.0.0.1','SEU-DOMINIO'.lower()}: raise SystemExit('Informe um endpoint HTTPS real /mcp, sem credenciais.')
print(json.dumps({'$schema':'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json','mcpServers':{'concat':{'type':'streamable-http','url':sys.argv[1],'extensions':{'com.openai':{'auth':{'type':'api_key','headerScheme':'bearer'}}}}}},indent=2))
