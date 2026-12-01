/* Carrosséis da seção Projetos (Projetos principais e Outros projetos).
   - Um índice por carrossel; cada um funciona de forma independente.
   - Itens fora de vista ficam `inert` (fora do Tab e do leitor de tela).
   - A altura da janela acompanha os itens visíveis, sem espaço vazio herdado do item mais alto.
   - Sem loop e sem autoplay: as setas ficam com aria-disabled nas pontas (continuam focáveis,
     para o foco não cair no <body> quando a última posição é alcançada).
   - Deslize por toque com eventos passivos; ignorado dentro de faixas roláveis (miniaturas). */
(function () {
  function iniciar(raiz) {
    const janela = raiz.querySelector('.carrossel-janela');
    const trilho = raiz.querySelector('.carrossel-trilho');
    const itens = Array.from(trilho.children);
    const btnAnterior = raiz.querySelector('[data-carrossel-anterior]');
    const btnProximo = raiz.querySelector('[data-carrossel-proximo]');
    const posicao = raiz.querySelector('.carrossel-posicao');
    const anuncio = raiz.querySelector('.carrossel-anuncio');
    if (!janela || !trilho || itens.length === 0 || !btnAnterior || !btnProximo) return;

    let indice = 0;

    const porVez = () => {
      const valor = parseInt(getComputedStyle(raiz).getPropertyValue('--por-vez'), 10);
      return Math.min(itens.length, Math.max(1, Number.isNaN(valor) ? 1 : valor));
    };
    const maximo = () => Math.max(0, itens.length - porVez());

    function textoPosicao(n) {
      const total = itens.length;
      if (n === 1) return `${indice + 1} / ${total}`;
      return `${indice + 1}–${indice + n} / ${total}`;
    }

    function textoAnuncio(n) {
      const visiveis = itens.slice(indice, indice + n).map((el) => el.dataset.carrosselNome || '');
      const total = itens.length;
      if (n === 1) return `${visiveis[0]}, ${indice + 1} de ${total}`;
      return `${visiveis.join(' e ')}, ${indice + 1} a ${indice + n} de ${total}`;
    }

    function ajustarAltura() {
      const n = porVez();
      const visiveis = itens.slice(indice, indice + n);
      itens.forEach((el) => { el.style.minHeight = ''; });
      const maior = Math.max(...visiveis.map((el) => el.offsetHeight));
      if (n > 1) visiveis.forEach((el) => { el.style.minHeight = `${maior}px`; });
      const estilo = getComputedStyle(janela);
      const extra = parseFloat(estilo.paddingTop) + parseFloat(estilo.paddingBottom);
      janela.style.height = `${maior + extra}px`;
    }

    function atualizar(anunciar) {
      const n = porVez();
      indice = Math.min(Math.max(indice, 0), maximo());
      const fim = indice + n;

      // Se o foco estiver num item que vai sair de vista, ele passa para o primeiro item visível
      const ativo = document.activeElement;
      const itemComFoco = itens.find((el) => el.contains(ativo));
      const focoVaiSumir = itemComFoco && (itens.indexOf(itemComFoco) < indice || itens.indexOf(itemComFoco) >= fim);

      itens.forEach((el, i) => {
        const visivel = i >= indice && i < fim;
        el.inert = !visivel;
        if (visivel) el.removeAttribute('aria-hidden');
        else el.setAttribute('aria-hidden', 'true');
        el.classList.toggle('carrossel-item--visivel', visivel);
      });

      trilho.style.transform = `translateX(${-itens[indice].offsetLeft}px)`;
      ajustarAltura();

      const noInicio = indice === 0;
      const noFim = indice >= maximo();
      btnAnterior.setAttribute('aria-disabled', String(noInicio));
      btnProximo.setAttribute('aria-disabled', String(noFim));
      if (posicao) posicao.textContent = textoPosicao(n);
      if (anuncio && anunciar) anuncio.textContent = textoAnuncio(n);

      if (focoVaiSumir) {
        const destino = itens[indice];
        destino.setAttribute('tabindex', '-1');
        destino.focus({ preventScroll: true });
      }
    }

    function ir(passo) {
      const novo = Math.min(Math.max(indice + passo, 0), maximo());
      if (novo === indice) return;
      indice = novo;
      atualizar(true);
    }

    btnAnterior.addEventListener('click', () => ir(-1));
    btnProximo.addEventListener('click', () => ir(1));

    // Setas do teclado quando o foco está nos próprios controles do carrossel
    raiz.querySelector('.carrossel-controles').addEventListener('keydown', (evento) => {
      if (evento.key === 'ArrowLeft') { evento.preventDefault(); ir(-1); }
      else if (evento.key === 'ArrowRight') { evento.preventDefault(); ir(1); }
    });

    // Deslize por toque (passivo): horizontal, com distância mínima e predominante sobre o vertical
    let toqueX = null;
    let toqueY = null;
    janela.addEventListener('touchstart', (evento) => {
      if (evento.touches.length !== 1 || evento.target.closest('[data-carrossel-ignorar]')) { toqueX = null; return; }
      toqueX = evento.touches[0].clientX;
      toqueY = evento.touches[0].clientY;
    }, { passive: true });
    janela.addEventListener('touchend', (evento) => {
      if (toqueX === null) return;
      const dx = evento.changedTouches[0].clientX - toqueX;
      const dy = evento.changedTouches[0].clientY - toqueY;
      toqueX = null;
      if (Math.abs(dx) >= 50 && Math.abs(dx) > Math.abs(dy) * 1.5) ir(dx < 0 ? 1 : -1);
    }, { passive: true });

    // Recalcula ao mudar o tamanho da janela ou do conteúdo (imagens, fontes, quebra de linha)
    let agendado = false;
    const recalcular = () => {
      if (agendado) return;
      agendado = true;
      requestAnimationFrame(() => {
        agendado = false;
        raiz.classList.add('sem-transicao');
        atualizar(false);
        requestAnimationFrame(() => raiz.classList.remove('sem-transicao'));
      });
    };
    if ('ResizeObserver' in window) {
      const observador = new ResizeObserver(recalcular);
      observador.observe(janela);
      itens.forEach((el) => observador.observe(el));
    } else {
      window.addEventListener('resize', recalcular);
    }

    raiz.classList.add('carrossel--ativo');
    raiz.classList.add('sem-transicao');
    atualizar(false);
    requestAnimationFrame(() => raiz.classList.remove('sem-transicao'));
  }

  document.querySelectorAll('[data-carrossel]').forEach(iniciar);
})();
