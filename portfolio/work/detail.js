(() => {
  /* Phone menu */
  const menu = document.querySelector('.menu'), links = document.querySelector('.links');
  const setMenu = (open) => {
    links.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', open);
    menu.textContent = open ? 'Close' : 'Menu';
  };
  menu.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  links.addEventListener('click', () => setMenu(false));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && links.classList.contains('open')) { setMenu(false); menu.focus(); }
  });
  document.addEventListener('click', (e) => { if (!e.target.closest('.nav')) setMenu(false); });
})();
