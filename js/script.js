/* Café Pipoca & Chocolate — scripts */
document.addEventListener('DOMContentLoaded', () => {
    const calmo = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const normalizar = (t) => (t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').trim();

    /* Menu no celular */
    const topo = document.querySelector('.topo');
    const menuBtn = document.querySelector('.menu-btn');
    if (topo && menuBtn) {
        menuBtn.addEventListener('click', () => {
            const aberto = topo.classList.toggle('aberto');
            menuBtn.setAttribute('aria-expanded', aberto);
            menuBtn.textContent = aberto ? '✕' : '☰';
        });
    }

    /* Trilho do acervo */
    document.querySelectorAll('[data-trilho]').forEach((wrap) => {
        const trilho = wrap.querySelector('.trilho');
        const passo = () => (trilho.querySelector('.capa-card')?.offsetWidth || 190) * 2 + 48;
        wrap.querySelector('[data-dir="prox"]')?.addEventListener('click', () => {
            const fim = trilho.scrollLeft + trilho.clientWidth >= trilho.scrollWidth - 5;
            trilho.scrollTo({ left: fim ? 0 : trilho.scrollLeft + passo() });
        });
        wrap.querySelector('[data-dir="ant"]')?.addEventListener('click', () => {
            trilho.scrollTo({ left: trilho.scrollLeft <= 5 ? trilho.scrollWidth : trilho.scrollLeft - passo() });
        });
    });

    /* Filtros da página de resenhas */
    const lista = document.getElementById('lista-resenhas');
    if (lista) {
        const cards = [...lista.querySelectorAll('.ingresso')];
        const busca = document.getElementById('busca');
        const chips = [...document.querySelectorAll('[data-cat]')];
        const contador = document.getElementById('contador');
        const vazio = document.getElementById('vazio');
        const tagBox = document.getElementById('filtro-tag');
        const params = new URLSearchParams(location.search);
        let cat = params.get('cat') || 'todas';
        let tag = params.get('tag') || '';

        const aplicar = () => {
            const termo = normalizar(busca.value);
            let n = 0;
            cards.forEach((c) => {
                const okCat = cat === 'todas' || (c.dataset.cats || '').split('|').includes(cat);
                const okTag = !tag || (c.dataset.tags || '').split('|').includes(tag);
                const okBusca = !termo || normalizar(c.textContent + ' ' + c.dataset.tags).includes(termo);
                const mostra = okCat && okTag && okBusca;
                c.hidden = !mostra;
                if (mostra) n++;
            });
            chips.forEach((ch) => ch.setAttribute('aria-pressed', ch.dataset.cat === cat));
            contador.textContent = `${n} ${n === 1 ? 'história' : 'histórias'} em cartaz`;
            vazio.hidden = n !== 0;
            if (tag) {
                const nome = document.querySelector(`[data-tag-nome="${tag}"]`)?.dataset.tagLabel || tag;
                tagBox.querySelector('span').textContent = `Para quem gosta de: ${nome}`;
                tagBox.classList.add('ativo');
            } else {
                tagBox.classList.remove('ativo');
            }
        };

        chips.forEach((ch) => ch.addEventListener('click', () => { cat = ch.dataset.cat; aplicar(); }));
        busca.addEventListener('input', aplicar);
        tagBox.querySelector('button').addEventListener('click', () => {
            tag = '';
            history.replaceState(null, '', location.pathname);
            aplicar();
        });
        aplicar();
    }

    /* Formulário de contato (EmailJS) */
    const form = document.getElementById('contact-form');
    if (form) {
        if (typeof emailjs !== 'undefined') emailjs.init('blI8cJkOP5gKIbZZC'); // chave pública do EmailJS
        const status = document.getElementById('status');
        const botao = form.querySelector('button[type="submit"]');
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            if (typeof emailjs === 'undefined') {
                status.textContent = 'Não consegui carregar o envio agora. Me chama no Instagram, tá? 🖤';
                status.className = 'status erro';
                return;
            }
            botao.disabled = true;
            botao.textContent = 'Enviando...';
            emailjs.sendForm('service_3d0j0yn', 'template_ofoyvju', form)
                .then(() => {
                    status.textContent = 'Mensagem enviada! Obrigada pelo carinho ☕🍿🍫';
                    status.className = 'status ok';
                    form.reset();
                }, () => {
                    status.textContent = 'Ops, não foi dessa vez. Tenta de novo ou me chama no Instagram 🖤';
                    status.className = 'status erro';
                })
                .finally(() => {
                    botao.disabled = false;
                    botao.textContent = 'Enviar mensagem ✉️';
                });
        });
    }

    /* Revelar ao rolar */
    const revelar = document.querySelectorAll('.revelar');
    if ('IntersectionObserver' in window && !calmo) {
        const obs = new IntersectionObserver((entradas) => {
            entradas.forEach((en) => {
                if (en.isIntersecting) { en.target.classList.add('visivel'); obs.unobserve(en.target); }
            });
        }, { threshold: 0.1 });
        revelar.forEach((el) => obs.observe(el));
    } else {
        revelar.forEach((el) => el.classList.add('visivel'));
    }

    /* Voltar ao topo */
    const topoBtn = document.querySelector('.topo-btn');
    if (topoBtn) {
        addEventListener('scroll', () => topoBtn.classList.toggle('visivel', scrollY > 600), { passive: true });
        topoBtn.addEventListener('click', () => scrollTo({ top: 0 }));
    }

    /* Modo "sessão da meia-noite" */
    const temaBtn = document.querySelector('.tema-btn');
    const corTema = document.querySelector('meta[name="theme-color"]');
    const aplicarTema = (noite) => {
        document.documentElement.toggleAttribute('data-tema', false);
        if (noite) document.documentElement.setAttribute('data-tema', 'noite');
        if (temaBtn) {
            temaBtn.textContent = noite ? '☀️' : '🌙';
            temaBtn.setAttribute('aria-pressed', noite);
            temaBtn.title = noite ? 'Voltar para a sessão da tarde' : 'Sessão da meia-noite';
        }
        if (corTema) corTema.content = noite ? '#341f1f' : '#ffde9e';
    };
    aplicarTema(document.documentElement.getAttribute('data-tema') === 'noite');
    temaBtn?.addEventListener('click', () => {
        const noite = document.documentElement.getAttribute('data-tema') !== 'noite';
        aplicarTema(noite);
        try { localStorage.setItem('cpc-tema', noite ? 'noite' : 'dia'); } catch (e) { /* sem armazenamento */ }
    });

    /* Barra de pipoca: enche conforme a leitura da resenha */
    const barra = document.querySelector('.pipoca-barra');
    const papel = document.querySelector('.papel');
    if (barra && papel) {
        let agendado = false;
        const atualizar = () => {
            agendado = false;
            const inicio = papel.offsetTop - innerHeight * 0.3;
            const fim = papel.offsetTop + papel.offsetHeight - innerHeight * 0.8;
            const p = Math.min(1, Math.max(0, (scrollY - inicio) / Math.max(1, fim - inicio)));
            barra.style.width = `${(p * 100).toFixed(1)}%`;
            barra.classList.toggle('cheia', p >= 1);
        };
        addEventListener('scroll', () => {
            if (!agendado) { agendado = true; requestAnimationFrame(atualizar); }
        }, { passive: true });
        addEventListener('resize', atualizar);
        atualizar();
    }

    /* Pipoca estourando ao clicar em filtros e em "Ler resenha" */
    const estourar = (x, y) => {
        if (calmo) return;
        for (let i = 0; i < 10; i++) {
            const p = document.createElement('span');
            p.className = 'pipoca-voa';
            p.textContent = '🍿';
            p.setAttribute('aria-hidden', 'true');
            p.style.left = `${x}px`;
            p.style.top = `${y}px`;
            p.style.setProperty('--dx', `${Math.round(Math.random() * 180 - 90)}px`);
            p.style.setProperty('--dy', `${Math.round(-60 - Math.random() * 110)}px`);
            p.style.setProperty('--giro', `${Math.round(Math.random() * 540 - 270)}deg`);
            p.style.animationDelay = `${Math.round(Math.random() * 60)}ms`;
            document.body.appendChild(p);
            setTimeout(() => p.remove(), 1100);
        }
    };

    document.addEventListener('click', (e) => {
        const alvo = e.target.closest('.chip, .ingresso, .capa-card');
        if (!alvo || e.button !== 0) return;
        const caixa = alvo.getBoundingClientRect();
        const x = e.clientX || caixa.left + caixa.width / 2;
        const y = e.clientY || caixa.top + caixa.height / 2;
        estourar(x, y);

        // em links, espera a pipoca estourar antes de trocar de página
        const link = alvo.closest('a[href]');
        if (link && !calmo && !link.target && !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)) {
            e.preventDefault();
            setTimeout(() => { location.href = link.href; }, 380);
        }
    });

    const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* sem armazenamento */ } };
    const lerGuardado = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
    const api = async (caminho, corpo) => {
        const r = await fetch(caminho, corpo ? {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo),
        } : {});
        if (!r.ok) throw r;
        return r.json();
    };

    /* Reações ☕🍿🍫 nas resenhas (só aparecem se a API estiver ligada) */
    const blocoReacoes = document.querySelector('.reacoes');
    if (blocoReacoes) {
        const slug = blocoReacoes.dataset.slug;
        const botoes = [...blocoReacoes.querySelectorAll('[data-reacao]')];
        const minha = () => lerGuardado(`cpc-reacao-${slug}`);
        const mostrar = (cont) => {
            botoes.forEach((b) => {
                b.querySelector('b').textContent = cont[b.dataset.reacao] ?? 0;
                b.setAttribute('aria-pressed', b.dataset.reacao === minha());
                b.disabled = !!minha();
            });
        };
        api(`/api/reacoes?slug=${encodeURIComponent(slug)}`).then((cont) => {
            blocoReacoes.hidden = false;
            mostrar(cont);
            botoes.forEach((b) => b.addEventListener('click', async () => {
                const box = b.getBoundingClientRect();
                estourar(box.left + box.width / 2, box.top);
                guardar(`cpc-reacao-${slug}`, b.dataset.reacao);
                try { mostrar(await api('/api/reacoes', { slug, reacao: b.dataset.reacao })); } catch (e) { mostrar(cont); }
            }));
        }).catch(() => { /* API desligada: a seção continua escondida */ });
    }

    /* Enquete */
    const enquete = document.querySelector('.enquete');
    if (enquete) {
        const secao = enquete.closest('.enquete-secao');
        const id = enquete.dataset.enquete;
        const info = secao.querySelector('.enquete-info');
        const opcoes = [...enquete.querySelectorAll('.opcao')];
        let jaVotou = false;
        const resultado = (votos) => {
            const total = votos.reduce((a, b) => a + b, 0) || 1;
            opcoes.forEach((o, i) => {
                const pct = Math.round((votos[i] || 0) * 100 / total);
                o.querySelector('.opcao-barra').style.width = `${pct}%`;
                o.querySelector('.opcao-pct').textContent = `${pct}%`;
                o.disabled = true;
                o.classList.toggle('escolhida', lerGuardado(`cpc-voto-${id}`) === String(i));
            });
            enquete.classList.add('votada');
            const n = votos.reduce((a, b) => a + b, 0);
            info.textContent = `${n} ${n === 1 ? 'voto' : 'votos'} até agora. ${jaVotou ? 'Seu voto já estava contado, ' : ''}Obrigada por votar! 🖤`;
        };
        api('/api/enquete').then((d) => {
            if (d.id !== id) return;
            secao.hidden = false;
            if (lerGuardado(`cpc-voto-${id}`) !== null) { resultado(d.votos); return; }
            opcoes.forEach((o) => o.addEventListener('click', async () => {
                guardar(`cpc-voto-${id}`, o.dataset.opcao);
                try { resultado((await api('/api/enquete', { id, opcao: Number(o.dataset.opcao) })).votos); } catch (e) { jaVotou = e && e.status === 429; resultado(d.votos); }
            }));
        }).catch(() => { /* API desligada: enquete escondida */ });
    }

    /* Copiar chave Pix */
    document.querySelectorAll('.copiar-pix').forEach((b) => b.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(b.dataset.pix);
            b.textContent = '✅ Chave Pix copiada!';
        } catch (e) {
            b.textContent = `Pix: ${b.dataset.pix}`;
        }
    }));

    /* Contato: já escolhe o assunto vindo do link (?assunto=...) */
    const assunto = document.getElementById('assunto');
    const pedido = new URLSearchParams(location.search).get('assunto');
    if (assunto && pedido) {
        const op = [...assunto.options].find((o) => o.text === pedido);
        if (op) assunto.value = op.value;
    }

    /* Chuva (pipoca no easter egg, neve de pipoca no Natal, morcegos no Halloween) */
    const chover = (icones, quantidade, { continuo = false, classe = '' } = {}) => {
        const camada = document.createElement('div');
        camada.className = `chuva ${classe}`;
        camada.setAttribute('aria-hidden', 'true');
        for (let i = 0; i < quantidade; i++) {
            const g = document.createElement('span');
            g.textContent = icones[i % icones.length];
            g.style.left = `${Math.random() * 100}%`;
            g.style.fontSize = `${14 + Math.random() * 16}px`;
            g.style.animationDuration = `${continuo ? 9 + Math.random() * 9 : 1.6 + Math.random() * 1.6}s`;
            g.style.animationDelay = `${continuo ? -Math.random() * 18 : Math.random() * 0.8}s`;
            g.style.setProperty('--balanco', `${Math.round(Math.random() * 60 - 30)}px`);
            if (continuo) g.style.animationIterationCount = 'infinite';
            camada.appendChild(g);
        }
        document.body.appendChild(camada);
        if (!continuo) setTimeout(() => camada.remove(), 4000);
        return camada;
    };

    /* Easter egg: digite "pipoca" em qualquer lugar do site */
    let digitado = '';
    document.addEventListener('keydown', (e) => {
        if (e.target.closest('input, textarea, select, [contenteditable]') || e.key.length !== 1) return;
        digitado = (digitado + e.key.toLowerCase()).slice(-6);
        if (digitado === 'pipoca' && !calmo) { chover(['🍿'], 70); digitado = ''; }
    });

    /* Temas da estação */
    const hoje = new Date();
    const md = (hoje.getMonth() + 1) * 100 + hoje.getDate();
    const pedidoEstacao = new URLSearchParams(location.search).get('estacao');
    const porData = (md >= 1201 || md <= 106) ? 'natal' : (md >= 1024 && md <= 1102) ? 'halloween' : '';
    const estacao = pedidoEstacao === null ? porData : (['natal', 'halloween'].includes(pedidoEstacao) ? pedidoEstacao : '');
    if (estacao && !calmo) {
        const chave = `cpc-estacao-off-${hoje.getFullYear()}-${estacao}`;
        const icones = estacao === 'natal' ? ['🍿', '❄️', '🍿', '⭐'] : ['🦇', '🎃', '🦇', '🕸️'];
        document.documentElement.dataset.estacao = estacao;
        let camada = lerGuardado(chave) ? null : chover(icones, 22, { continuo: true, classe: 'chuva-estacao' });
        const botao = document.createElement('button');
        botao.type = 'button';
        botao.className = 'estacao-btn';
        const rotulo = () => {
            const ligado = !!camada;
            botao.textContent = estacao === 'natal' ? (ligado ? '❄️ Desligar neve' : '❄️ Ligar neve') : (ligado ? '🦇 Desligar morcegos' : '🦇 Ligar morcegos');
            botao.setAttribute('aria-pressed', ligado);
        };
        botao.addEventListener('click', () => {
            if (camada) { camada.remove(); camada = null; guardar(chave, '1'); } else {
                camada = chover(icones, 22, { continuo: true, classe: 'chuva-estacao' });
                try { localStorage.removeItem(chave); } catch (e) { /* ok */ }
            }
            rotulo();
        });
        rotulo();
        document.body.appendChild(botao);
    }

    /* "App" no celular: guarda as páginas para abrir sem internet */
    if ('serviceWorker' in navigator && location.protocol === 'https:') {
        navigator.serviceWorker.register('/sw.js').catch(() => { /* sem app, tudo bem */ });
    }

    /* Ano */
    document.querySelectorAll('[data-ano]').forEach((el) => { el.textContent = new Date().getFullYear(); });
});
