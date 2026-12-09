(function () {
  'use strict';

  function iniciarVideo(projeto) {
    const abrir = document.getElementById(projeto + '-video-abrir');
    const dialogo = document.getElementById(projeto + '-video-dialog');
    const fechar = document.getElementById(projeto + '-video-fechar');
    const video = document.getElementById(projeto + '-video-player');

    if (!abrir || !dialogo || !fechar || !video) return;

    if (typeof dialogo.showModal !== 'function') {
      const source = video.querySelector('source');
      abrir.addEventListener('click', function () {
        if (source) window.open(source.src, '_blank', 'noopener');
      });
      return;
    }

    abrir.addEventListener('click', function () {
      dialogo.showModal();
      fechar.focus();
    });

    fechar.addEventListener('click', function () {
      dialogo.close();
    });

    dialogo.addEventListener('click', function (event) {
      if (event.target !== dialogo) return;

      const rect = dialogo.getBoundingClientRect();
      const dentro = event.clientX >= rect.left && event.clientX <= rect.right &&
                     event.clientY >= rect.top && event.clientY <= rect.bottom;
      if (!dentro) dialogo.close();
    });

    dialogo.addEventListener('close', function () {
      if (dialogo.open) return;

      video.pause();
      if (video.currentTime > 0) video.currentTime = 0;
      abrir.focus();
    });
  }

  iniciarVideo('campin');
  iniciarVideo('waca');
})();
