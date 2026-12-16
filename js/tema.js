/* Aplica o modo "sessão da meia-noite" antes da página aparecer (evita piscar). */
(function () {
    try {
        if (localStorage.getItem('cpc-tema') === 'noite') {
            document.documentElement.setAttribute('data-tema', 'noite');
        }
    } catch (e) { /* navegador sem armazenamento: fica no modo claro */ }
})();
