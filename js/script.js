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

    /* Ano */
    document.querySelectorAll('[data-ano]').forEach((el) => { el.textContent = new Date().getFullYear(); });
});
