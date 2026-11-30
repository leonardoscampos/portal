document.addEventListener('DOMContentLoaded', function () {
  const fills = document.querySelectorAll('.am-skill-fill');
  if (!fills.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        setTimeout(() => { el.style.width = el.dataset.progress + '%'; }, 120);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.4 });

  fills.forEach(el => observer.observe(el));
});

/**
 * Anos de experiencia: calculado a partir de data-since, para o numero nunca
 * envelhecer no HTML. O valor cravado no markup serve de fallback (sem JS,
 * crawler, impressao) e deve ser mantido correto ao editar.
 */
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.am-stat-number[data-since]').forEach(function (el) {
    const since = new Date(el.dataset.since + 'T00:00:00');
    if (isNaN(since)) return;
    const hoje = new Date();
    let anos = hoje.getFullYear() - since.getFullYear();
    const m = hoje.getMonth() - since.getMonth();
    if (m < 0 || (m === 0 && hoje.getDate() < since.getDate())) anos--;
    if (anos > 0) el.textContent = anos + '+';
  });
});
