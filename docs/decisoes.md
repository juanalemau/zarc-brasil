# Decisões

Formato: data — decisão — motivo — alternativa descartada.

- **2026-12-01** — Projeto público, API gratuita, código MIT. — Dar acesso aberto ao ZARC e regras estaduais para devs e pessoas do agro. — Produto pago/fechado.
- **2026-12-01** — Usar a fonte oficial do MAPA (dados abertos) em vez de depender da Agritec/Embrapa. — Dados já são abertos (CC-BY); Agritec é paga — grátis só um teste único de 1 mês ou 1.000 req., depois R$ 250/mês (PDF oficial AgroAPI). — Revender/espelhar a Agritec.
- **2026-12-01** — Concorrentes estudados só por fontes públicas e uso legítimo. — Segurança jurídica de um projeto público. — Descompilar apps ou burlar autenticação.
- **2026-12-02** — O MVP inclui, além da API HTTP: **servidor MCP** (para assistentes de IA), **exemplos copiáveis** (curl, JavaScript, Python) e **arquivos prontos para baixar** (JSON e Parquet por safra). — Os usuários aproveitam os dados de várias formas; o único MCP do agro hoje depende da Agritec paga. — MVP só com a API HTTP.
- **2026-12-02** — Nome definitivo: **zarc-brasil**. — Escolha do Juan; nome descritivo e fácil de achar. — zarc-api, agrocalendario.
- **2026-12-02** — Não usar o REA (morluto/rea) para estudar concorrentes. — A Agritec roda nos servidores da Embrapa (o REA não enxerga), os endpoints já estão na documentação pública, há risco jurídico em descompilar app de órgão público e o setup mexe na configuração global. A pesquisa por fontes públicas já mostrou as lacunas. — Engenharia reversa do app Plantio Certo.
- **2026-12-02** — Stack do MVP aprovada: GitHub Actions + Python/DuckDB (coleta) → GitHub Releases (arquivos) + Cloudflare R2 (fatias) → Cloudflare Worker TypeScript/Hono (API, MCP, docs Scalar), sem banco. — Custo R$ 0, uma pessoa mantém. — Supabase (pausa por inatividade), D1 (limites diários), Fly.io (sem plano grátis).
- **2026-12-02** — Começar no endereço grátis `workers.dev`; domínio próprio antes do lançamento público. — Sem custo agora. — Domínio já.
- **2026-12-02** — Acesso aberto sem chave (limite por IP generoso, 300/min) + **chave grátis opcional já no MVP** (login GitHub, sem e-mail, cota própria independente do IP). — Atender todo o público sem prejudicar empresas atrás de VPN/NAT que saem pelo mesmo IP. — Só limite por IP (60/min); chave obrigatória.
- **2026-12-02** — Regras estaduais **automáticas com IA**: IA transcreve com trecho literal, segunda IA revisa, validações automáticas; tudo ok publica sozinho, qualquer falha vira PR para o Juan. — Juan quer atualização automática com boa transcrição. — Revisão humana obrigatória em toda regra.
- **2026-12-02** — Padrões aceitos pelo Juan: soja e milho na API, todas as culturas nos arquivos; agrobr só como referência e teste de conferência (sem dependência, com crédito); dados derivados em CC BY 4.0; espelho no Hugging Face só depois do lançamento. — Recomendações do arquiteto, sem objeção. — —
