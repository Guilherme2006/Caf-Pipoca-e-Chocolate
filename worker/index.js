/**
 * Café Pipoca & Chocolate — API das reações (☕🍿🍫) e da enquete.
 *
 * Só atende /api/*; o resto do site são arquivos estáticos.
 * Precisa do armazenamento KV "CPC_KV" (veja CLOUDFLARE.md). Sem ele, responde 503
 * e o site simplesmente esconde as reações e a enquete.
 *
 * Proteções:
 *  - só aceita POST vindo do próprio site (cabeçalho Origin);
 *  - corpo pequeno e em JSON, com campos validados por lista fixa / expressão regular;
 *  - resenha e enquete precisam existir no site;
 *  - 1 reação por visitante por resenha por dia e 1 voto por visitante por enquete
 *    (o visitante é identificado por um resumo criptográfico do IP, nunca pelo IP em si).
 */

const REACOES = ['cafe', 'pipoca', 'chocolate'];
const RE_SLUG = /^[a-z0-9-]{3,80}$/;
const RE_ENQUETE = /^[a-z0-9-]{3,40}$/;
const UM_DIA = 60 * 60 * 24;

const resposta = (dados, status = 200) =>
    new Response(JSON.stringify(dados), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'Cache-Control': 'no-store',
            'X-Content-Type-Options': 'nosniff',
        },
    });

async function visitante(req, env) {
    const ip = req.headers.get('CF-Connecting-IP') || 'desconhecido';
    const sal = env.SAL || 'cafe-pipoca-chocolate';
    const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${sal}:${ip}`));
    return [...new Uint8Array(bytes)].slice(0, 12).map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function lerCorpo(req) {
    if (!(req.headers.get('Content-Type') || '').startsWith('application/json')) return null;
    const texto = await req.text();
    if (texto.length > 300) return null;
    try {
        const dados = JSON.parse(texto);
        return dados && typeof dados === 'object' ? dados : null;
    } catch {
        return null;
    }
}

async function existeNoSite(env, origem, caminho) {
    const r = await env.ASSETS.fetch(new Request(origem + caminho));
    return r.status === 200;
}

async function lerContagem(env, chave, tamanho) {
    const salvo = await env.CPC_KV.get(chave, 'json');
    const lista = Array.isArray(salvo) ? salvo : [];
    return Array.from({ length: tamanho }, (_, i) => Number.isInteger(lista[i]) ? lista[i] : 0);
}

async function reacoes(req, env, url) {
    if (req.method === 'GET') {
        const slug = url.searchParams.get('slug') || '';
        if (!RE_SLUG.test(slug)) return resposta({ erro: 'resenha inválida' }, 400);
        const c = await lerContagem(env, `reacoes:${slug}`, REACOES.length);
        return resposta(Object.fromEntries(REACOES.map((r, i) => [r, c[i]])));
    }

    const dados = await lerCorpo(req);
    const slug = dados && dados.slug;
    const indice = dados ? REACOES.indexOf(dados.reacao) : -1;
    if (typeof slug !== 'string' || !RE_SLUG.test(slug) || indice < 0) return resposta({ erro: 'pedido inválido' }, 400);
    if (!(await existeNoSite(env, url.origin, `/resenha-${slug}`))) return resposta({ erro: 'resenha não encontrada' }, 404);

    const limite = `limite:r:${await visitante(req, env)}:${slug}`;
    if (await env.CPC_KV.get(limite)) return resposta({ erro: 'você já reagiu hoje' }, 429);
    await env.CPC_KV.put(limite, '1', { expirationTtl: UM_DIA });

    const c = await lerContagem(env, `reacoes:${slug}`, REACOES.length);
    c[indice] += 1;
    await env.CPC_KV.put(`reacoes:${slug}`, JSON.stringify(c));
    return resposta(Object.fromEntries(REACOES.map((r, i) => [r, c[i]])));
}

async function enquete(req, env, url) {
    const config = await (await env.ASSETS.fetch(new Request(url.origin + '/enquete.json'))).json().catch(() => ({}));
    if (!config.ativa || !RE_ENQUETE.test(config.id || '') || !Number.isInteger(config.total)) {
        return resposta({ erro: 'nenhuma enquete ativa' }, 404);
    }
    const chave = `enquete:${config.id}`;

    if (req.method === 'GET') {
        return resposta({ id: config.id, votos: await lerContagem(env, chave, config.total) });
    }

    const dados = await lerCorpo(req);
    const opcao = dados && dados.opcao;
    if (!dados || dados.id !== config.id || !Number.isInteger(opcao) || opcao < 0 || opcao >= config.total) {
        return resposta({ erro: 'voto inválido' }, 400);
    }

    const limite = `limite:e:${config.id}:${await visitante(req, env)}`;
    if (await env.CPC_KV.get(limite)) return resposta({ erro: 'você já votou' }, 429);
    await env.CPC_KV.put(limite, '1', { expirationTtl: UM_DIA * 60 });

    const votos = await lerContagem(env, chave, config.total);
    votos[opcao] += 1;
    await env.CPC_KV.put(chave, JSON.stringify(votos));
    return resposta({ id: config.id, votos });
}

export default {
    async fetch(req, env) {
        const url = new URL(req.url);
        if (!url.pathname.startsWith('/api/')) return env.ASSETS.fetch(req);
        if (!env.CPC_KV) return resposta({ erro: 'indisponível' }, 503);

        if (!['GET', 'POST'].includes(req.method)) return resposta({ erro: 'método não permitido' }, 405);
        if (req.method === 'POST' && req.headers.get('Origin') !== url.origin) {
            return resposta({ erro: 'origem não permitida' }, 403);
        }

        try {
            if (url.pathname === '/api/reacoes') return await reacoes(req, env, url);
            if (url.pathname === '/api/enquete') return await enquete(req, env, url);
            return resposta({ erro: 'não encontrado' }, 404);
        } catch (e) {
            console.error(e);
            return resposta({ erro: 'erro interno' }, 500);
        }
    },
};
