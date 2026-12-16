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

    /* Ano */
    document.querySelectorAll('[data-ano]').forEach((el) => { el.textContent = new Date().getFullYear(); });
});
